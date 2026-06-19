"""信息采集模块：从公开渠道搜索融资/上市相关资讯。

设计为可插拔：默认使用公开新闻搜索（Google News RSS，无需鉴权）。
后续可新增 Collector 子类接入付费数据源（IT桔子/企查查等）。

合规说明：仅请求公开可访问的资讯 RSS 源，不做登录态爬取、不绕过反爬。
"""
from __future__ import annotations

import re
import time
import urllib.parse
import xml.etree.ElementTree as ET
from html import unescape

import requests

from .models import Lead, SEARCH_QUERIES

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)

# Google News RSS：公开、无需鉴权、返回标准 XML，对中文支持好
# 备注：必应 news?format=rss 已失效（返回 HTML 反爬页），故改用 Google News。
GOOGLE_NEWS_RSS = (
    "https://news.google.com/rss/search?q={q}&hl=zh-CN&gl=CN&ceid=CN:zh-Hans"
)

# 从标题中粗略提取公司名（去掉常见后缀噪声）
_NOISE_SUFFIX = re.compile(r"[，,。.!！?？:：\-—|｜].*$")

# Google News 标题常带「 - 媒体名」后缀，去掉
_SOURCE_SUFFIX = re.compile(r"\s+-\s+[^\-]+$")


def _clean_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text or "")
    return unescape(text).strip()


def _strip_source(title: str) -> str:
    """去掉 Google News 标题尾部的「 - 媒体名」。"""
    return _SOURCE_SUFFIX.sub("", title).strip()


def _guess_company(title: str) -> str:
    """从标题里粗略猜测公司主体（启发式，仅供参考）。"""
    t = _strip_source(_clean_html(title))
    # 去掉常见前缀噪声（如「融资丨」「快讯丨」等栏目标签）
    t = re.sub(r"^[^\u4e00-\u9fa5A-Za-z0-9]*(融资|快讯|独家|首发|猛兽财经)[丨|｜:：\s]+", "", t)
    t = re.sub(r"^[【\[][^】\]]*[】\]]\s*", "", t)
    # 取「完成/获/宣布/融资」等动词之前的部分作为主体候选
    for verb in ["宣布", "完成", "获得", "获投", "完成了", "拿下", "斩获", "近"]:
        if verb in t:
            cand = _NOISE_SUFFIX.sub("", t.split(verb)[0]).strip()
            if cand:
                return cand[:30]
    return _NOISE_SUFFIX.sub("", t).strip()[:30]


class NewsCollector:
    """基于 Google News RSS 的公开采集器。"""

    def __init__(self, max_results_per_query: int = 10, timeout: int = 15):
        self.max_results = max_results_per_query
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})

    def _fetch_rss(self, query: str) -> list[dict]:
        url = GOOGLE_NEWS_RSS.format(q=urllib.parse.quote(query))
        try:
            resp = self.session.get(url, timeout=self.timeout)
            resp.raise_for_status()
        except requests.RequestException as e:
            print(f"  [warn] 采集失败({query}): {e}")
            return []

        # 容错：若返回的不是 XML（如被反爬重定向到 HTML 页），直接跳过
        head = resp.content[:64].lstrip()
        if not head.startswith(b"<?xml") and not head.startswith(b"<rss"):
            print(f"  [warn] 非 RSS 响应，跳过({query})")
            return []

        items: list[dict] = []
        try:
            root = ET.fromstring(resp.content)
            for item in root.iter("item"):
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                desc = _clean_html(item.findtext("description") or "")
                if title:
                    items.append({"title": title, "link": link, "desc": desc})
                if len(items) >= self.max_results:
                    break
        except ET.ParseError as e:
            print(f"  [warn] RSS 解析失败({query}): {e}")
        return items

    def collect(self, queries: list[str] | None = None) -> list[Lead]:
        queries = queries or SEARCH_QUERIES
        leads: list[Lead] = []
        for q in queries:
            print(f"  采集关键词: {q}")
            for it in self._fetch_rss(q):
                company = _guess_company(it["title"])
                if not company:
                    continue
                leads.append(Lead(
                    company=company,
                    source_title=it["title"],
                    source_url=it["link"],
                    raw_text=f"{it['title']} {it['desc']}",
                    finance_info=it["desc"][:120],
                ))
            time.sleep(1)  # 友好限速，避免给对方服务器压力
        print(f"  原始采集 {len(leads)} 条")
        return leads
