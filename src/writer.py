"""企业微信智能表格写入模块。

使用「工作表 Webhook」方式写入，无需 access_token。
官方文档：https://developer.work.weixin.qq.com/document/path/101240

请求体格式：
{
  "add_records": [
    {"values": {"<FIELD_ID>": [{"type": "text", "text": "..."}], ...}}
  ]
}
"""
from __future__ import annotations

import time
from datetime import date, datetime

import requests

from .config import config
from .models import Lead


def _text_value(s: str) -> list[dict]:
    """文本字段值（完整模式）。"""
    return [{"type": "text", "text": str(s) if s else ""}]


def _url_value(link: str, text: str = "") -> list[dict]:
    """链接字段值。"""
    return [{"type": "url", "text": text or link, "link": link}]


def _date_value() -> str:
    """日期字段：毫秒级 unix 时间戳字符串（取当天零点）。"""
    dt = datetime.combine(date.today(), datetime.min.time())
    return str(int(dt.timestamp() * 1000))


def lead_to_record(lead: Lead) -> dict:
    """把一条线索映射成智能表格的一行记录（按字段 ID）。"""
    f = config.field_ids
    values: dict = {}

    # 文本类
    values[f["company"]] = _text_value(lead.company)
    values[f["type"]] = _text_value(lead.lead_type)
    values[f["reason"]] = _text_value(lead.reason_text)
    values[f["industry"]] = _text_value(lead.industry or "未识别")
    values[f["finance_info"]] = _text_value(lead.finance_info or lead.source_title)
    # 数字类（智能表格数字字段接收 double）
    values[f["score"]] = lead.score
    # 链接类
    if lead.source_url:
        values[f["source"]] = _url_value(lead.source_url, lead.source_title[:40])
    else:
        values[f["source"]] = _text_value("—")
    # 日期类
    values[f["date"]] = _date_value()

    return {"values": values}


class SmartSheetWriter:
    def __init__(self, webhook_url: str = "", timeout: int = 15):
        self.webhook_url = webhook_url or config.webhook_url
        self.timeout = timeout

    def write(self, leads: list[Lead], batch_size: int = 100) -> int:
        """批量写入，返回成功写入的记录数。单次建议 ≤ 500 行。"""
        if not leads:
            print("  无可写入的线索")
            return 0

        records = [lead_to_record(l) for l in leads]
        written = 0
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            written += self._post_batch(batch)
            time.sleep(0.5)
        return written

    def _post_batch(self, batch: list[dict]) -> int:
        payload = {"add_records": batch}
        try:
            resp = requests.post(self.webhook_url, json=payload, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as e:
            print(f"  [error] 写入请求失败: {e}")
            return 0
        except ValueError:
            print(f"  [error] 响应非 JSON: {resp.text[:200]}")
            return 0

        if data.get("errcode") == 0:
            count = len(data.get("add_records", batch))
            print(f"  写入成功 {count} 条")
            return count
        print(f"  [error] 写入失败 errcode={data.get('errcode')} "
              f"errmsg={data.get('errmsg')}")
        return 0


def preview_record(lead: Lead) -> dict:
    """调试用：不依赖字段 ID，返回可读的预览结构。"""
    return {
        "公司名称": lead.company,
        "类型": lead.lead_type,
        "上云适配分": lead.score,
        "推荐理由": lead.reason_text,
        "行业": lead.industry or "未识别",
        "融资/上市信息": (lead.finance_info or lead.source_title)[:60],
        "信息来源": lead.source_url,
    }
