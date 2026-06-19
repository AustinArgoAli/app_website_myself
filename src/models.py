"""数据模型与关键词词库。"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Lead:
    """一条销售线索。"""
    company: str                      # 公司名称
    lead_type: str = "潜在客户"        # 即将上市 / 新融资 / 潜在客户
    industry: str = ""                # 行业
    finance_info: str = ""            # 融资/上市信息摘要
    source_url: str = ""              # 原文链接
    source_title: str = ""            # 原文标题
    raw_text: str = ""                # 用于打分的原始文本
    score: int = 0                    # 上云适配分
    reasons: list[str] = field(default_factory=list)  # 命中信号

    @property
    def reason_text(self) -> str:
        return "；".join(self.reasons) if self.reasons else "—"


# ==== 关键词词库（可按需扩充）====

# 搜索用关键词：用于驱动采集（适配 Google News 搜索语法）
SEARCH_QUERIES = [
    "完成融资 亿元",
    "公司 获投 A轮 融资",
    "企业 B轮 融资",
    "Pre-IPO 上市辅导",
    "出海 企业 融资",
    "AI 大模型 公司 融资",
    "跨境电商 融资",
    "游戏公司 融资",
]

# 打分维度词库：维度键 -> (权重, [关键词])
SCORING_RULES: dict[str, tuple[int, list[str]]] = {
    "finance": (30, [
        "完成融资", "获投", "融资", "领投", "跟投", "亿元", "千万",
        "A轮", "B轮", "C轮", "天使轮", "Pre-A", "战略融资",
    ]),
    "tech_need": (30, [
        "出海", "海外", "全球", "数据", "AI", "人工智能", "大模型",
        "音视频", "直播", "游戏服务器", "高并发", "云", "算力", "存储",
    ]),
    "industry": (25, [
        "游戏", "电商", "跨境", "SaaS", "文娱", "金融科技", "AI", "教育",
    ]),
    "scale": (15, [
        "即将上市", "上市辅导", "Pre-IPO", "独角兽", "估值", "IPO",
    ]),
}

# 线索类型识别
TYPE_SIGNALS: dict[str, list[str]] = {
    "即将上市": ["上市", "IPO", "上市辅导", "Pre-IPO", "招股"],
    "新融资": ["融资", "获投", "领投", "轮"],
}

# 行业识别
INDUSTRY_SIGNALS: dict[str, list[str]] = {
    "游戏": ["游戏", "手游", "电竞"],
    "电商/跨境": ["电商", "跨境", "零售"],
    "AI": ["AI", "人工智能", "大模型", "智能"],
    "SaaS": ["SaaS", "企业服务", "办公"],
    "文娱": ["文娱", "直播", "短视频", "音视频"],
    "金融科技": ["金融", "支付", "保险"],
}
