"""全局配置：从环境变量与默认值加载。"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


def _get(key: str, default: str = "") -> str:
    return os.getenv(key, default).strip()


@dataclass
class Config:
    # 企微智能表格 Webhook
    webhook_url: str = field(default_factory=lambda: _get("WECOM_SMARTSHEET_WEBHOOK"))

    # 字段 ID 映射：业务键 -> 表格字段 ID
    field_ids: dict[str, str] = field(default_factory=lambda: {
        "company": _get("FIELD_ID_COMPANY"),
        "type": _get("FIELD_ID_TYPE"),
        "score": _get("FIELD_ID_SCORE"),
        "reason": _get("FIELD_ID_REASON"),
        "industry": _get("FIELD_ID_INDUSTRY"),
        "finance_info": _get("FIELD_ID_FINANCE_INFO"),
        "source": _get("FIELD_ID_SOURCE"),
        "date": _get("FIELD_ID_DATE"),
    })

    # 筛选阈值
    score_threshold: int = field(default_factory=lambda: int(_get("SCORE_THRESHOLD", "45")))

    # 每个关键词最大结果数
    max_results_per_query: int = field(
        default_factory=lambda: int(_get("MAX_RESULTS_PER_QUERY", "10"))
    )

    def validate_for_write(self) -> list[str]:
        """写表前校验必填项，返回缺失项列表。"""
        missing: list[str] = []
        if not self.webhook_url:
            missing.append("WECOM_SMARTSHEET_WEBHOOK")
        for key, fid in self.field_ids.items():
            if not fid:
                missing.append(f"FIELD_ID_{key.upper()}")
        return missing


config = Config()
