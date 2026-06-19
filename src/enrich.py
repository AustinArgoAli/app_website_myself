"""商机维度补全模块：基于已采集的线索文本，启发式推断销售视角的扩展字段。

补全的维度（用于「商机查询」表格展示）：
  - region        公司地域（从文本中的城市/省份关键词识别，识别不到给「待确认」）
  - products      推荐售卖产品（按行业映射腾讯云典型产品组合）
  - monthly_spend 预估商机月消（按融资阶段/规模档位给区间，标注「预估」）
  - business      公司业务（取原文标题/摘要做精简描述）
  - website       公司官网（无法可靠获取，给出「待补充」占位，避免编造错误域名）

说明：
  - 这些字段是销售辅助参考，均为启发式推断，标注来源，不伪造精确数据。
  - 「跟进记录」「下一步动作」属于销售人工维护字段，不在此推断，由前端提供可编辑输入框。
"""
from __future__ import annotations

import re

from .models import Lead

# 国内主要城市/区域识别（命中即作为地域）
_REGION_KEYWORDS = [
    "北京", "上海", "深圳", "广州", "杭州", "成都", "南京", "苏州", "武汉",
    "西安", "重庆", "天津", "合肥", "厦门", "珠海", "东莞", "无锡", "宁波",
    "长沙", "青岛", "济南", "郑州", "福州", "香港", "新加坡", "硅谷", "美国",
    "粤港澳", "长三角", "珠三角",
]

# 行业 -> 推荐售卖的腾讯云产品组合
_INDUSTRY_PRODUCTS: dict[str, str] = {
    "AI": "GPU算力/HAI高性能、向量数据库、TI平台、大模型知识引擎",
    "游戏": "游戏服务器GSE、CLB负载均衡、云数据库、对象存储COS、CDN加速",
    "电商/跨境": "国际站CVM、CDN全球加速、云数据库、消息队列、风控",
    "SaaS": "云原生TKE容器、云数据库、API网关、企业微信集成",
    "文娱": "音视频MPS、直播LVB、CDN、对象存储COS",
    "金融科技": "金融级云数据库、安全合规、私有化TCE、风控反欺诈",
}
_DEFAULT_PRODUCTS = "CVM云服务器、云数据库MySQL、对象存储COS、CDN、安全防护"

# 融资阶段/规模 -> 预估商机月消区间（人民币，标注「预估」）
_SPEND_BY_SIGNAL = [
    (["独角兽", "Pre-IPO", "上市", "IPO", "C轮", "D轮", "战略融资", "亿美元"], "30万 - 100万+ /月（预估）"),
    (["B轮", "亿元", "数亿"], "10万 - 30万 /月（预估）"),
    (["A轮", "Pre-A", "千万"], "3万 - 10万 /月（预估）"),
    (["天使轮", "种子"], "1万 - 3万 /月（预估）"),
]
_DEFAULT_SPEND = "2万 - 8万 /月（预估）"


def _guess_region(text: str) -> str:
    for kw in _REGION_KEYWORDS:
        if kw in text:
            return kw
    return "待确认"


def _guess_products(industry: str) -> str:
    for key, products in _INDUSTRY_PRODUCTS.items():
        if key in industry or industry in key:
            return products
    return _DEFAULT_PRODUCTS


def _guess_spend(text: str) -> str:
    for signals, level in _SPEND_BY_SIGNAL:
        if any(s in text for s in signals):
            return level
    return _DEFAULT_SPEND


def _clean_business(title: str, max_len: int = 60) -> str:
    """用原文标题/摘要做一句话业务描述。"""
    t = re.sub(r"\s+", " ", (title or "").strip())
    return t[:max_len] + ("…" if len(t) > max_len else "")


def enrich(lead: Lead) -> dict:
    """把一条 Lead 补全为商机查询所需的完整字段字典。"""
    text = f"{lead.source_title} {lead.raw_text} {lead.finance_info}"
    return {
        "company": lead.company,
        "industry": lead.industry or "待识别",
        "region": _guess_region(text),
        "products": _guess_products(lead.industry or ""),
        "monthly_spend": _guess_spend(text),
        "business": _clean_business(lead.source_title or lead.finance_info),
        "website": "待补充",          # 不编造域名，留待人工/后续企查查补全
        "type": lead.lead_type,
        "score": lead.score,
        "reason": lead.reason_text,
        "source_url": lead.source_url,
        # 销售人工维护字段，前端可编辑，默认空
        "follow_up": "",            # 跟进记录
        "next_action": "",          # 下一步动作
    }
