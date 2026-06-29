"""FastAPI 后端：提供搜索与同步接口，并托管前端静态页面。

接口：
  GET  /                 -> 前端页面
  POST /api/search       -> 按关键词搜索，返回打分后的线索列表
  POST /api/sync         -> 把选中的线索同步到企业微信智能表格
  GET  /api/config       -> 返回前端需要的状态（是否已配置 Webhook）

设计说明：
  - 复用现有 expander / collector / scorer / writer 模块。
  - 搜索结果带稳定 id，前端勾选后只回传 id 列表，后端从缓存取完整数据再写表，
    避免前端篡改打分等字段。
"""
from __future__ import annotations

import hashlib
import time
from dataclasses import asdict
from typing import List, Optional

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from pathlib import Path

from .config import config
from .collector import NewsCollector
from .scorer import filter_and_rank
from .expander import expand
from .writer import SmartSheetWriter
from .history import mark_seen
from .models import Lead
from .enrich import enrich
from . import lead_store
from .static_data import (
    AI_NEWS,
    MODEL_PRICES,
    MODEL_VENDORS,
    MODEL_DISCOUNTS,
    PRICE_NOTICE,
    DISCOUNT_NOTICE,
)

app = FastAPI(title="A.AI")

_FRONTEND_DIR = Path(__file__).resolve().parent.parent / "web"

# 内存缓存：本次搜索结果（lead_id -> Lead）。重启即清空，够用。
_CACHE: dict[str, Lead] = {}


def _lead_id(lead: Lead) -> str:
    """用公司名+链接生成稳定 id。"""
    raw = f"{lead.company}|{lead.source_url}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()[:12]


def _lead_to_dict(lead: Lead, lead_id: str) -> dict:
    """补全为商机查询所需的 9 维度字段，并带上 id。"""
    data = enrich(lead)
    data["id"] = lead_id
    return data


# ==== 请求体模型 ====

class SearchReq(BaseModel):
    keyword: str
    threshold: Optional[int] = None


class SyncReq(BaseModel):
    ids: List[str]


class AddLeadsReq(BaseModel):
    ids: List[str]


class UpdateLeadReq(BaseModel):
    id: str
    company: Optional[str] = None
    industry: Optional[str] = None
    region: Optional[str] = None
    monthly_spend: Optional[str] = None
    follow_up: Optional[str] = None
    next_action: Optional[str] = None
    stage: Optional[str] = None
    source_url: Optional[str] = None


class RemoveLeadsReq(BaseModel):
    ids: List[str]


def _dict_to_lead(d: dict) -> Lead:
    """从商机库存储的 dict 重建一个用于写表的 Lead 对象。"""
    return Lead(
        company=d.get("company", ""),
        lead_type=d.get("type", "潜在客户"),
        industry=d.get("industry", ""),
        finance_info=d.get("business", ""),
        source_url=d.get("source_url", ""),
        source_title=d.get("business", ""),
        raw_text=d.get("business", ""),
        score=int(d.get("score", 0) or 0),
        reasons=[d.get("reason")] if d.get("reason") and d.get("reason") != "—" else [],
    )


# ==== 接口 ====

@app.get("/api/config")
def get_config() -> dict:
    """前端用于判断是否已配置好企微 Webhook。"""
    missing = config.validate_for_write()
    return {"webhook_ready": len(missing) == 0, "missing": missing}


@app.post("/api/search")
def search(req: SearchReq) -> dict:
    keyword = (req.keyword or "").strip()
    if not keyword:
        return {"ok": False, "msg": "请输入关键词", "leads": []}

    queries = expand(keyword)
    if not queries:
        return {"ok": False, "msg": "关键词无法解析", "leads": []}

    threshold = req.threshold if req.threshold is not None else config.score_threshold

    collector = NewsCollector(max_results_per_query=config.max_results_per_query)
    raw = collector.collect(queries)
    ranked = filter_and_rank(raw, threshold)

    leads_out = []
    for lead in ranked:
        lid = _lead_id(lead)
        _CACHE[lid] = lead
        leads_out.append(_lead_to_dict(lead, lid))

    return {
        "ok": True,
        "keyword": keyword,
        "queries": queries,
        "raw_count": len(raw),
        "count": len(leads_out),
        "leads": leads_out,
    }


@app.post("/api/leads/add")
def leads_add(req: AddLeadsReq) -> dict:
    """把搜索结果中选中的线索加入「商机库」（持久化）。"""
    if not req.ids:
        return {"ok": False, "msg": "未选择任何线索", "added": 0}
    leads = []
    for i in req.ids:
        if i in _CACHE:
            leads.append(_lead_to_dict(_CACHE[i], i))
    if not leads:
        return {"ok": False, "msg": "选中的线索已失效，请重新搜索", "added": 0}
    added = lead_store.add_leads(leads)
    return {"ok": True, "added": added, "total": len(leads),
            "count": len(lead_store.list_leads())}


@app.get("/api/leads")
def leads_list() -> dict:
    """返回商机库全部条目。"""
    items = lead_store.list_leads()
    return {"ok": True, "count": len(items), "leads": items, "stages": lead_store.STAGES}


@app.post("/api/leads/add-blank")
def leads_add_blank() -> dict:
    """手动新增一条空白商机，前端可直接在表格中填写。"""
    item = lead_store.add_blank()
    return {"ok": True, "lead": item, "count": len(lead_store.list_leads())}


@app.post("/api/leads/update")
def leads_update(req: UpdateLeadReq) -> dict:
    """更新商机库单条的跟进进度。"""
    fields = {k: v for k, v in {
        "company": req.company,
        "industry": req.industry,
        "region": req.region,
        "monthly_spend": req.monthly_spend,
        "follow_up": req.follow_up,
        "next_action": req.next_action,
        "stage": req.stage,
        "source_url": req.source_url,
    }.items() if v is not None}
    item = lead_store.update_lead(req.id, fields)
    if item is None:
        return {"ok": False, "msg": "商机不存在"}
    return {"ok": True, "lead": item}


@app.post("/api/leads/remove")
def leads_remove(req: RemoveLeadsReq) -> dict:
    """从商机库移除选中条目。"""
    removed = lead_store.remove_leads(req.ids)
    return {"ok": True, "removed": removed, "count": len(lead_store.list_leads())}


@app.post("/api/sync")
def sync(req: SyncReq) -> dict:
    """把商机库中选中的条目同步到企业微信智能表格。"""
    if not req.ids:
        return {"ok": False, "msg": "未选择任何商机", "written": 0}

    missing = config.validate_for_write()
    if missing:
        return {
            "ok": False,
            "msg": "企业微信 Webhook / 字段 ID 未配置，请先填写 .env",
            "missing": missing,
            "written": 0,
        }

    items = lead_store.get_leads(req.ids)
    if not items:
        return {"ok": False, "msg": "选中的商机已失效，请刷新商机库", "written": 0}

    leads = [_dict_to_lead(d) for d in items]
    writer = SmartSheetWriter()
    written = writer.write(leads)
    if written > 0:
        mark_seen([l.company for l in leads])
        lead_store.mark_synced(req.ids)

    return {"ok": written > 0, "written": written, "total": len(leads)}


# ==== 模块二：AI 新闻 ====

@app.get("/api/news")
def get_news() -> dict:
    """返回整理好的 AI 新闻（国内外，按日期倒序）。"""
    return {"ok": True, "count": len(AI_NEWS), "news": AI_NEWS}


# ==== 模块三：模型价格 ====

@app.get("/api/prices")
def get_prices() -> dict:
    """返回模型价格：最新旗舰列表 + 按品牌分组的全部细分模型 + 全网折扣价。"""
    return {
        "ok": True,
        "count": len(MODEL_PRICES),
        "prices": MODEL_PRICES,
        "vendors": MODEL_VENDORS,
        "discounts": MODEL_DISCOUNTS,
        "notice": PRICE_NOTICE,
        "discount_notice": DISCOUNT_NOTICE,
    }


# ==== 静态前端（放最后，避免覆盖 /api 路由）====

@app.get("/")
def index() -> FileResponse:
    return FileResponse(str(_FRONTEND_DIR / "index.html"))


app.mount("/static", StaticFiles(directory=str(_FRONTEND_DIR)), name="static")
