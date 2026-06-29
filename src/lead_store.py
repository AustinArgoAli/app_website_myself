"""商机库：把沉淀下来的商机持久化到本地 JSON 文件。

需求背景：
  - 搜索结果是「临时候选」，销售把有价值的条目「加入商机库」后才长期保留。
  - 商机库支持更新跟进进度（跟进记录 / 下一步动作 / 阶段状态）。
  - 「同步到企业微信」从商机库发起（而非搜索结果表）。

存储：
  - 文件 data/leads.json，结构为 {lead_id: lead_dict}。
  - 进程内加锁，避免并发写损坏文件。
  - 数据目录不存在时自动创建。
"""
from __future__ import annotations

import json
import threading
import time
import uuid
from pathlib import Path
from typing import Optional

_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
_STORE_FILE = _DATA_DIR / "leads.json"
_LOCK = threading.Lock()

# 商机阶段（前端下拉可选）
STAGES = ["待跟进", "已联系", "商机确认", "方案报价", "已成交", "已搁置"]


def _ensure_dir() -> None:
    _DATA_DIR.mkdir(parents=True, exist_ok=True)


def _load() -> dict:
    if not _STORE_FILE.exists():
        return {}
    try:
        return json.loads(_STORE_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _save(store: dict) -> None:
    _ensure_dir()
    tmp = _STORE_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(store, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(_STORE_FILE)


def list_leads() -> list[dict]:
    """返回商机库全部条目，按加入时间倒序。"""
    with _LOCK:
        store = _load()
    items = list(store.values())
    items.sort(key=lambda x: x.get("added_at", 0), reverse=True)
    return items


def add_leads(leads: list[dict]) -> int:
    """批量加入商机库（已存在的按 id 跳过，不覆盖人工进度）。返回新增条数。"""
    if not leads:
        return 0
    added = 0
    with _LOCK:
        store = _load()
        now = int(time.time())
        for lead in leads:
            lid = lead.get("id")
            if not lid or lid in store:
                continue
            item = dict(lead)
            item.setdefault("stage", "待跟进")
            item.setdefault("follow_up", lead.get("follow_up", ""))
            item.setdefault("next_action", lead.get("next_action", ""))
            item["added_at"] = now
            item["synced"] = False
            store[lid] = item
            added += 1
        if added:
            _save(store)
    return added


def add_blank() -> dict:
    """手动新增一条空白商机，字段可在前端表格中直接填写。返回新条目。"""
    with _LOCK:
        store = _load()
        lid = uuid.uuid4().hex[:12]
        item = {
            "id": lid, "company": "", "industry": "", "region": "",
            "products": "", "monthly_spend": "", "business": "",
            "website": "待补充", "type": "潜在客户", "score": 0,
            "reason": "", "source_url": "",
            "stage": "待跟进", "follow_up": "", "next_action": "",
            "added_at": int(time.time()), "synced": False,
        }
        store[lid] = item
        _save(store)
        return item


def update_lead(lead_id: str, fields: dict) -> Optional[dict]:
    """更新单条商机的可维护字段（公司/行业/地域/月消/跟进/下一步/阶段/网页）。返回更新后的条目或 None。"""
    allowed = {"company", "industry", "region", "monthly_spend",
               "follow_up", "next_action", "stage", "source_url"}
    with _LOCK:
        store = _load()
        item = store.get(lead_id)
        if not item:
            return None
        for k, v in fields.items():
            if k in allowed:
                item[k] = v
        store[lead_id] = item
        _save(store)
        return item


def mark_synced(ids: list[str]) -> None:
    """把指定商机标记为已同步企业微信。"""
    with _LOCK:
        store = _load()
        changed = False
        for lid in ids:
            if lid in store:
                store[lid]["synced"] = True
                changed = True
        if changed:
            _save(store)


def get_leads(ids: list[str]) -> list[dict]:
    """按 id 取商机库条目。"""
    with _LOCK:
        store = _load()
    return [store[i] for i in ids if i in store]


def remove_leads(ids: list[str]) -> int:
    """从商机库移除指定条目，返回移除条数。"""
    removed = 0
    with _LOCK:
        store = _load()
        for lid in ids:
            if lid in store:
                del store[lid]
                removed += 1
        if removed:
            _save(store)
    return removed
