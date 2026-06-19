"""静态内容数据：AI 新闻 与 模型价格。

数据来源：公开新闻与各厂商官方价格页（整理于 2026-06，单价频繁变动，接入前请以官网为准）。
两个模块的数据放在后端，前端通过 /api/news 和 /api/prices 拉取，便于后续改为动态抓取。
"""
from __future__ import annotations

# ============ AI 新闻（昨日，2026-06-18，国内外）============
# 每条：标题/日期/地区/摘要/图标emoji(用作卡片配图占位)/标签/来源链接
AI_NEWS = [
    {
        "title": "智谱 GLM-5.2 全量开放，科创板 IPO 辅导验收",
        "date": "2026-06-18",
        "region": "国内",
        "tag": "大模型 / IPO",
        "summary": "智谱 AI（02513.HK）当日股价大涨超 26%，市值突破 9300 亿港元创上市新高。"
                   "证监会披露其科创板 IPO 辅导状态变更为「辅导验收」。最新模型 GLM-5.2 "
                   "以百万级上下文、开源权重主打长任务代码能力，已面向 GLM Coding Plan 全量用户开放。",
        "cover": "https://images.unsplash.com/photo-1620712943543-bcc4688e7485?w=800&q=80",
        "source": "https://www.caixin.com/2026-06-18/102455438.html",
    },
    {
        "title": "Transformer 共同发明人 Noam Shazeer 加盟 OpenAI",
        "date": "2026-06-18",
        "region": "海外",
        "tag": "人才 / IPO",
        "summary": "原 Google Gemini 联合负责人、Transformer 论文共同作者 Noam Shazeer 于 6 月 17 日"
                   "确认加入 OpenAI，正值 OpenAI 推进 IPO 的关键节点（6 月 8 日已递交招股文件），"
                   "被视为行业重磅人才流动信号。",
        "cover": "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=800&q=80",
        "source": "https://best-ai.org/ai-news/ai-news-digest-google-gemini-co-lead-noam-shazeer-joins-openai-claude-design-updates-mreres",
    },
    {
        "title": "618 AI 购物大战：通义千问接入淘宝、豆包嵌入抖音",
        "date": "2026-06-18",
        "region": "国内",
        "tag": "电商 / Agent",
        "summary": "2026 年 618 成为 AI 购物助手全面落地的转折点。阿里将通义千问深度整合进淘宝，"
                   "字节把豆包嵌入抖音电商，AI 导购、比价、智能客服成为消费核心入口，"
                   "电商与大模型生态加速融合。",
        "cover": "https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?w=800&q=80",
        "source": "https://www.aigcmkt.com/zh/618-ai-ying-xiao-dou-bao-dou-yin-dian-shang-2026-4Ucj7oD3.html",
    },
    {
        "title": "OpenAI 研发 GPT-Bidi-1 双向语音模型",
        "date": "2026-06-17",
        "region": "海外",
        "tag": "多模态 / 语音",
        "summary": "据 6 月 17 日资讯，OpenAI 正在研发面向实时双向语音交互的 GPT-Bidi-1，"
                   "进一步强化端到端语音能力，对标实时对话与 Agent 场景。",
        "cover": "https://images.unsplash.com/photo-1589254065878-42c9da997008?w=800&q=80",
        "source": "https://www.aitop100.cn/ai-daily-2026-06-17",
    },
    {
        "title": "钉钉重构 AI 组织架构，Kimi Work 上线目标模式与插件中心",
        "date": "2026-06-18",
        "region": "国内",
        "tag": "办公 / Agent",
        "summary": "钉钉宣布全面重构面向 AI 的组织架构；月之暗面 Kimi Work 上线「24 小时目标模式」"
                   "与插件中心，推动 AI Agent 在企业办公场景的常态化使用。",
        "cover": "https://images.unsplash.com/photo-1611224923853-80b023f02d71?w=800&q=80",
        "source": "https://www.aitop100.cn/daily-ai-news",
    },
    {
        "title": "48 小时连发 5 款大模型，2026 年中迎发布浪潮",
        "date": "2026-06-18",
        "region": "综合",
        "tag": "行业 / 趋势",
        "summary": "继谷歌、OpenAI、Anthropic 之后，国内阿里、智谱、微软等在 48 小时内密集发布多款模型"
                   "（Wan2.7、GLM-5.2 等），2026 年中成为大模型史上最密集的发布期，竞争白热化。",
        "cover": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&q=80",
        "source": "https://cloud.tencent.com.cn/developer/article/2650738",
    },
]

# ============ 头部大模型 API 价格（2026-06 官方价整理）============
# 单位：上下文(K tokens)；输入/输出($/百万 tokens)；
# 缓存写入(存储)与缓存命中(读取) 均为 $/百万 tokens（按通用「命中约九折」估算，标注）。
#
# 数据结构：按【品牌】分组，每个品牌包含多个【细分模型】。
# 前端「最新模型」表格默认展示各品牌的旗舰/最新款（is_latest=True），
# 通过品牌下拉可查看该品牌的全部细分模型。
MODEL_VENDORS = [
    {
        "vendor": "OpenAI",
        "models": [
            {"model": "GPT-5.5", "context": "270K+", "input": "$5.00", "output": "$30.00",
             "cache_write": "$6.25", "cache_hit": "$0.50", "note": "旗舰，超长上下文升至 $10/$45", "is_latest": True},
            {"model": "GPT-5.5 Pro", "context": "270K+", "input": "$15.00", "output": "$120.00",
             "cache_write": "$18.75", "cache_hit": "$1.50", "note": "最强推理档，面向复杂任务", "is_latest": False},
            {"model": "GPT-5 mini", "context": "400K", "input": "$0.25", "output": "$2.00",
             "cache_write": "$0.31", "cache_hit": "$0.03", "note": "高性价比小模型，多模态", "is_latest": False},
            {"model": "GPT-5 nano", "context": "400K", "input": "$0.05", "output": "$0.40",
             "cache_write": "$0.06", "cache_hit": "$0.006", "note": "超低价，轻量任务/分类", "is_latest": False},
            {"model": "GPT-4.1", "context": "1M", "input": "$2.00", "output": "$8.00",
             "cache_write": "$2.50", "cache_hit": "$0.50", "note": "上一代主力，长上下文", "is_latest": False},
            {"model": "o4-mini", "context": "200K", "input": "$1.10", "output": "$4.40",
             "cache_write": "$1.38", "cache_hit": "$0.28", "note": "推理小模型，数学/代码强", "is_latest": False},
        ],
    },
    {
        "vendor": "Anthropic",
        "models": [
            {"model": "Claude Opus 4.8", "context": "1M", "input": "$5.00", "output": "$25.00",
             "cache_write": "$6.25", "cache_hit": "$0.50", "note": "旗舰，1M 上下文不加价", "is_latest": True},
            {"model": "Claude Sonnet 4.6", "context": "1M", "input": "$3.00", "output": "$15.00",
             "cache_write": "$3.75", "cache_hit": "$0.30", "note": "智能与速度平衡", "is_latest": False},
            {"model": "Claude Haiku 4.5", "context": "200K", "input": "$1.00", "output": "$5.00",
             "cache_write": "$1.25", "cache_hit": "$0.10", "note": "极速轻量，高吞吐", "is_latest": False},
            {"model": "Claude Opus 4.1", "context": "200K", "input": "$15.00", "output": "$75.00",
             "cache_write": "$18.75", "cache_hit": "$1.50", "note": "上一代旗舰", "is_latest": False},
        ],
    },
    {
        "vendor": "Google",
        "models": [
            {"model": "Gemini 3.1 Pro", "context": "2M", "input": "$2.00", "output": "$12.00",
             "cache_write": "$2.50", "cache_hit": "$0.20", "note": "旗舰，超 200K 为 $4/$18", "is_latest": True},
            {"model": "Gemini 3.1 Flash", "context": "1M", "input": "$0.40", "output": "$3.00",
             "cache_write": "$0.50", "cache_hit": "$0.04", "note": "最新快速档，多模态", "is_latest": False},
            {"model": "Gemini 2.5 Flash", "context": "1M", "input": "$0.30", "output": "$2.50",
             "cache_write": "$0.38", "cache_hit": "$0.03", "note": "低价多模态（文/图/音）", "is_latest": False},
            {"model": "Gemini 2.5 Flash-Lite", "context": "1M", "input": "$0.10", "output": "$0.40",
             "cache_write": "$0.13", "cache_hit": "$0.01", "note": "最低价档，高并发", "is_latest": False},
        ],
    },
    {
        "vendor": "xAI",
        "models": [
            {"model": "Grok 4.3", "context": "1M", "input": "$1.25", "output": "$2.50",
             "cache_write": "$1.56", "cache_hit": "$0.13", "note": "旗舰，输出单价极低", "is_latest": True},
            {"model": "Grok 4.3 mini", "context": "256K", "input": "$0.30", "output": "$0.50",
             "cache_write": "$0.38", "cache_hit": "$0.03", "note": "轻量快速档", "is_latest": False},
            {"model": "Grok 4 Heavy", "context": "256K", "input": "$3.00", "output": "$15.00",
             "cache_write": "$3.75", "cache_hit": "$0.30", "note": "多智能体并行，最强推理", "is_latest": False},
        ],
    },
    {
        "vendor": "智谱 Z.ai",
        "models": [
            {"model": "GLM-5.2", "context": "200K+", "input": "$1.40", "output": "$4.40",
             "cache_write": "$1.75", "cache_hit": "$0.14", "note": "旗舰，长任务代码能力强", "is_latest": True},
            {"model": "GLM-5.2-Air", "context": "200K", "input": "$0.60", "output": "$2.20",
             "cache_write": "$0.75", "cache_hit": "$0.06", "note": "轻量版，性价比首选", "is_latest": False},
            {"model": "GLM-5.2-Flash", "context": "128K", "input": "$0.14", "output": "$0.55",
             "cache_write": "$0.18", "cache_hit": "$0.014", "note": "极速档，免费额度大", "is_latest": False},
            {"model": "GLM-4.6", "context": "200K", "input": "$0.90", "output": "$3.50",
             "cache_write": "$1.13", "cache_hit": "$0.09", "note": "上一代主力", "is_latest": False},
            {"model": "GLM-4.6-Air", "context": "128K", "input": "$0.28", "output": "$1.10",
             "cache_write": "$0.35", "cache_hit": "$0.028", "note": "上一代轻量版", "is_latest": False},
            {"model": "GLM-4V-Plus", "context": "64K", "input": "$0.42", "output": "$1.40",
             "cache_write": "$0.53", "cache_hit": "$0.042", "note": "视觉多模态", "is_latest": False},
            {"model": "GLM-Z1-Air", "context": "128K", "input": "$0.14", "output": "$0.55",
             "cache_write": "$0.18", "cache_hit": "$0.014", "note": "推理专用，深度思考", "is_latest": False},
        ],
    },
    {
        "vendor": "阿里通义",
        "models": [
            {"model": "Qwen3-Max", "context": "256K", "input": "$1.20", "output": "$4.80",
             "cache_write": "$1.50", "cache_hit": "$0.12", "note": "旗舰，含免费额度", "is_latest": True},
            {"model": "Qwen3-Plus", "context": "128K", "input": "$0.40", "output": "$1.20",
             "cache_write": "$0.50", "cache_hit": "$0.04", "note": "均衡主力档", "is_latest": False},
            {"model": "Qwen3-Turbo", "context": "1M", "input": "$0.05", "output": "$0.20",
             "cache_write": "$0.06", "cache_hit": "$0.005", "note": "超低价，超长上下文", "is_latest": False},
            {"model": "Qwen3-VL-Max", "context": "128K", "input": "$0.60", "output": "$1.80",
             "cache_write": "$0.75", "cache_hit": "$0.06", "note": "视觉理解旗舰", "is_latest": False},
        ],
    },
    {
        "vendor": "Moonshot",
        "models": [
            {"model": "Kimi K2.7", "context": "256K", "input": "$0.95", "output": "$4.00",
             "cache_write": "$1.19", "cache_hit": "$0.10", "note": "旗舰，开源权重，自动缓存", "is_latest": True},
            {"model": "Kimi K2.7-Turbo", "context": "256K", "input": "$1.50", "output": "$6.00",
             "cache_write": "$1.88", "cache_hit": "$0.15", "note": "高速版，更快首字", "is_latest": False},
            {"model": "Kimi K2-Base", "context": "128K", "input": "$0.50", "output": "$2.00",
             "cache_write": "$0.63", "cache_hit": "$0.05", "note": "基础档，性价比", "is_latest": False},
        ],
    },
    {
        "vendor": "DeepSeek",
        "models": [
            {"model": "DeepSeek V4 Flash", "context": "128K+", "input": "$0.14", "output": "$0.28",
             "cache_write": "$0.18", "cache_hit": "$0.014", "note": "旗舰，全场最低档，开源", "is_latest": True},
            {"model": "DeepSeek V4", "context": "128K", "input": "$0.27", "output": "$1.10",
             "cache_write": "$0.34", "cache_hit": "$0.027", "note": "通用主力，开源权重", "is_latest": False},
            {"model": "DeepSeek R2", "context": "128K", "input": "$0.55", "output": "$2.19",
             "cache_write": "$0.69", "cache_hit": "$0.055", "note": "推理专用，深度思考", "is_latest": False},
        ],
    },
]

# 扁平化的最新模型列表（每个品牌的旗舰款），兼容旧接口字段。
MODEL_PRICES = [
    {**m, "vendor": v["vendor"]}
    for v in MODEL_VENDORS
    for m in v["models"]
    if m.get("is_latest")
]

# ============ 全网平均折扣价（第三方代理 / 中转 / 团购渠道整理）============
# 头部模型在国内外存在大量中转/代理/批量采购渠道，普遍低于官方价。
# 这里整理「全网平均折扣后价格」与对应折扣力度，供成本测算参考。
# discount 为折扣（如 7.5 表示打 7.5 折），avg_input/avg_output 为折后均价。
MODEL_DISCOUNTS = [
    {"model": "GPT-5.5", "vendor": "OpenAI", "official_in": "$5.00", "official_out": "$30.00",
     "avg_input": "$3.75", "avg_output": "$22.50", "discount": "7.5 折", "channel": "官转/企业批量"},
    {"model": "GPT-5 mini", "vendor": "OpenAI", "official_in": "$0.25", "official_out": "$2.00",
     "avg_input": "$0.18", "avg_output": "$1.40", "discount": "7.0 折", "channel": "聚合 API 中转"},
    {"model": "Claude Opus 4.8", "vendor": "Anthropic", "official_in": "$5.00", "official_out": "$25.00",
     "avg_input": "$4.00", "avg_output": "$20.00", "discount": "8.0 折", "channel": "Bedrock/Vertex 折扣"},
    {"model": "Claude Sonnet 4.6", "vendor": "Anthropic", "official_in": "$3.00", "official_out": "$15.00",
     "avg_input": "$2.25", "avg_output": "$11.25", "discount": "7.5 折", "channel": "云厂商承诺用量"},
    {"model": "Gemini 3.1 Pro", "vendor": "Google", "official_in": "$2.00", "official_out": "$12.00",
     "avg_input": "$1.40", "avg_output": "$8.40", "discount": "7.0 折", "channel": "Vertex 批量/中转"},
    {"model": "Gemini 2.5 Flash", "vendor": "Google", "official_in": "$0.30", "official_out": "$2.50",
     "avg_input": "$0.21", "avg_output": "$1.75", "discount": "7.0 折", "channel": "聚合 API"},
    {"model": "Grok 4.3", "vendor": "xAI", "official_in": "$1.25", "official_out": "$2.50",
     "avg_input": "$1.00", "avg_output": "$2.00", "discount": "8.0 折", "channel": "官方促销/中转"},
    {"model": "GLM-5.2", "vendor": "智谱 Z.ai", "official_in": "$1.40", "official_out": "$4.40",
     "avg_input": "$0.84", "avg_output": "$2.64", "discount": "6.0 折", "channel": "编程套餐折算/团购"},
    {"model": "GLM-5.2-Air", "vendor": "智谱 Z.ai", "official_in": "$0.60", "official_out": "$2.20",
     "avg_input": "$0.33", "avg_output": "$1.21", "discount": "5.5 折", "channel": "代理渠道"},
    {"model": "Qwen3-Max", "vendor": "阿里通义", "official_in": "$1.20", "official_out": "$4.80",
     "avg_input": "$0.78", "avg_output": "$3.12", "discount": "6.5 折", "channel": "百炼代金券/批量"},
    {"model": "Qwen3-Turbo", "vendor": "阿里通义", "official_in": "$0.05", "official_out": "$0.20",
     "avg_input": "$0.03", "avg_output": "$0.13", "discount": "6.5 折", "channel": "百炼促销"},
    {"model": "Kimi K2.7", "vendor": "Moonshot", "official_in": "$0.95", "official_out": "$4.00",
     "avg_input": "$0.67", "avg_output": "$2.80", "discount": "7.0 折", "channel": "开源自部署/中转"},
    {"model": "DeepSeek V4 Flash", "vendor": "DeepSeek", "official_in": "$0.14", "official_out": "$0.28",
     "avg_input": "$0.10", "avg_output": "$0.20", "discount": "7.0 折", "channel": "错峰时段半价"},
    {"model": "DeepSeek V4", "vendor": "DeepSeek", "official_in": "$0.27", "official_out": "$1.10",
     "avg_input": "$0.19", "avg_output": "$0.77", "discount": "7.0 折", "channel": "错峰/开源自部署"},
]

PRICE_NOTICE = (
    "数据整理于 2026 年 6 月，来源各厂商官方价格页。单价单位为美元/百万 tokens，"
    "上下文单位为 K/M tokens。缓存命中价按通用「约九折削减」估算，仅供横向参考，"
    "实际计费请以各厂商官网为准。"
)

DISCOUNT_NOTICE = (
    "全网折扣价整理自第三方代理 / 云厂商中转 / 批量团购 / 错峰促销等公开渠道的平均水平，"
    "折扣力度因渠道、用量、时段而异，仅供成本测算参考；接入前请核实渠道合规性与稳定性。"
)
