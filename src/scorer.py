"""筛选打分模块：计算每条线索的「上云适配度」并去重。"""
from __future__ import annotations

from .models import (
    Lead,
    SCORING_RULES,
    TYPE_SIGNALS,
    INDUSTRY_SIGNALS,
)


def _hit_keywords(text: str, keywords: list[str]) -> list[str]:
    return [kw for kw in keywords if kw in text]


def score_lead(lead: Lead) -> Lead:
    """按加权规则给线索打分，并记录命中理由、类型、行业。"""
    text = lead.raw_text or lead.source_title
    total = 0
    reasons: list[str] = []

    for dim, (weight, keywords) in SCORING_RULES.items():
        hits = _hit_keywords(text, keywords)
        if not hits:
            continue
        # 命中数越多得分越高，但不超过该维度权重
        ratio = min(len(hits) / 3.0, 1.0)
        dim_score = int(weight * ratio)
        total += dim_score
        reasons.append(f"{_dim_label(dim)}({'/'.join(hits[:3])})")

    lead.score = min(total, 100)
    lead.reasons = reasons

    # 识别线索类型
    for t, signals in TYPE_SIGNALS.items():
        if _hit_keywords(text, signals):
            lead.lead_type = t
            break

    # 识别行业
    for ind, signals in INDUSTRY_SIGNALS.items():
        if _hit_keywords(text, signals):
            lead.industry = ind
            break

    return lead


def _dim_label(dim: str) -> str:
    return {
        "finance": "刚融资",
        "tech_need": "技术需求",
        "industry": "目标行业",
        "scale": "规模阶段",
    }.get(dim, dim)


def dedupe(leads: list[Lead]) -> list[Lead]:
    """按公司名去重，保留分数最高的一条。"""
    best: dict[str, Lead] = {}
    for lead in leads:
        key = lead.company.strip()
        if not key:
            continue
        if key not in best or lead.score > best[key].score:
            best[key] = lead
    return list(best.values())


def filter_and_rank(leads: list[Lead], threshold: int) -> list[Lead]:
    """打分 -> 去重 -> 阈值过滤 -> 按分数降序。"""
    scored = [score_lead(l) for l in leads]
    unique = dedupe(scored)
    passed = [l for l in unique if l.score >= threshold]
    passed.sort(key=lambda x: x.score, reverse=True)
    return passed
