"""关键词扩展模块：把用户输入的「大类」扩展成多个搜索词。

例如输入「生命科学」，扩展为：
  ["生命科学 融资", "生物医药 公司 融资", "医疗器械 融资", ...]

这样能更全面地覆盖目标领域的公司，提高召回率。
"""
from __future__ import annotations

# 行业大类 -> 同义/相关词（用于扩展搜索覆盖面）
CATEGORY_SYNONYMS: dict[str, list[str]] = {
    "生命科学": ["生命科学", "生物医药", "医疗器械", "创新药", "基因", "诊断"],
    "医疗": ["医疗", "医疗器械", "数字医疗", "互联网医疗", "AI医疗"],
    "游戏": ["游戏公司", "手游", "游戏研发", "游戏出海"],
    "电商": ["电商", "跨境电商", "新零售", "直播电商"],
    "ai": ["AI公司", "人工智能", "大模型", "AIGC", "机器学习"],
    "人工智能": ["人工智能", "大模型", "AIGC", "AI公司", "机器学习"],
    "saas": ["SaaS", "企业服务", "协同办公", "ERP"],
    "金融科技": ["金融科技", "支付", "数字金融", "保险科技"],
    "新能源": ["新能源", "动力电池", "光伏", "储能", "充电"],
    "芯片": ["芯片", "半导体", "集成电路", "EDA"],
    "出海": ["出海企业", "跨境", "全球化", "海外业务"],
    "智能制造": ["智能制造", "工业互联网", "机器人", "自动化"],
}

# 融资/上市相关的「动作词」，与领域词组合
ACTION_TERMS = ["融资", "完成融资", "获投", "A轮", "B轮", "Pre-IPO 上市"]


def expand(keyword: str, max_queries: int = 8) -> list[str]:
    """把用户输入扩展成多个搜索词。

    - 命中预设大类：用同义词 × 动作词 组合
    - 未命中：直接用「关键词 + 融资/获投」等基础组合
    """
    kw = (keyword or "").strip()
    if not kw:
        return []

    # 找匹配的大类（包含即可，支持模糊）
    domain_terms: list[str] = []
    low = kw.lower()
    for cat, syns in CATEGORY_SYNONYMS.items():
        if cat in low or cat in kw:
            domain_terms = syns
            break

    if not domain_terms:
        # 未命中预设：把用户输入本身当作领域词
        domain_terms = [kw]

    queries: list[str] = []
    # 领域词 × 核心动作词，组合出搜索语句
    for term in domain_terms:
        queries.append(f"{term} 融资")
        queries.append(f"{term} 公司 获投")
    # 去重并截断
    seen = set()
    uniq = []
    for q in queries:
        if q not in seen:
            seen.add(q)
            uniq.append(q)
        if len(uniq) >= max_queries:
            break
    return uniq
