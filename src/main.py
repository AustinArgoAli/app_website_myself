"""主流程入口。

用法：
  python -m src.main              # 正常运行：采集->打分->写表
  python -m src.main --dry-run    # 演练：只采集打分并打印，不写表
"""
from __future__ import annotations

import argparse
import json
import sys

from .config import config
from .collector import NewsCollector
from .scorer import filter_and_rank
from .writer import SmartSheetWriter, preview_record
from .history import filter_new, mark_seen


def run(dry_run: bool = False) -> int:
    print("=" * 50)
    print("腾讯云销售线索采集 Agent")
    print("=" * 50)

    # 1) 采集
    print("\n[1/4] 采集公开资讯...")
    collector = NewsCollector(max_results_per_query=config.max_results_per_query)
    raw_leads = collector.collect()

    if not raw_leads:
        print("未采集到任何资讯，结束。")
        return 0

    # 2) 打分 + 去重 + 阈值过滤
    print(f"\n[2/4] 打分筛选（阈值 {config.score_threshold} 分）...")
    ranked = filter_and_rank(raw_leads, config.score_threshold)
    print(f"  通过筛选 {len(ranked)} 条")

    # 3) 历史去重
    print("\n[3/4] 过滤历史已推送...")
    new_companies = filter_new([l.company for l in ranked])
    fresh = [l for l in ranked if l.company in new_companies]
    print(f"  本次新增 {len(fresh)} 条")

    if not fresh:
        print("没有新线索，结束。")
        return 0

    # 预览
    print("\n  本次线索预览：")
    for l in fresh[:10]:
        print("   - " + json.dumps(preview_record(l), ensure_ascii=False))

    # 4) 写入
    if dry_run:
        print("\n[4/4] 演练模式：跳过写表。")
        return 0

    missing = config.validate_for_write()
    if missing:
        print("\n[4/4] [跳过写表] 以下配置缺失，请填入 .env：")
        for m in missing:
            print(f"   - {m}")
        print("  （可先用 --dry-run 验证采集与打分效果）")
        return 0

    print("\n[4/4] 写入企业微信智能表格...")
    writer = SmartSheetWriter()
    written = writer.write(fresh)
    if written > 0:
        mark_seen([l.company for l in fresh])
        print(f"\n完成！本次写入 {written} 条线索。")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="腾讯云销售线索采集 Agent")
    parser.add_argument("--dry-run", action="store_true", help="只采集打分并打印，不写表")
    args = parser.parse_args()
    try:
        run(dry_run=args.dry_run)
        return 0
    except KeyboardInterrupt:
        print("\n已中断。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
