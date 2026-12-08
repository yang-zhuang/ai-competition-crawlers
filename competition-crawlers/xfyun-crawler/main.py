"""讯飞 AI 开发者大赛爬虫命令行入口。"""
import argparse
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import config
import crawler
import export


def parse_args():
    parser = argparse.ArgumentParser(description="抓取讯飞 AI 开发者大赛列表与赛题正文")
    parser.add_argument("--mode", choices=["list", "detail", "all"], default="all",
                        help="list=只要清单, detail=只抓详情并导出, all=都要（默认 all）")
    parser.add_argument("--max-items", type=int, default=0,
                        help="最多抓多少场，0=不限（默认 0）")
    parser.add_argument("--delay", type=float, default=config.DEFAULT_DELAY,
                        help="请求间隔基准秒数，实际带随机抖动（默认 0.5）")
    parser.add_argument("--force", action="store_true",
                        help="强制重抓详情，忽略已抓缓存（默认不强制）")
    return parser.parse_args()


def run_list(args):
    items = crawler.fetch_list(delay=args.delay)
    if args.max_items and len(items) > args.max_items:
        items = items[:args.max_items]
        print("已达到 --max-items=%s，截取前 %s 场" % (args.max_items, len(items)))
    enriched = export.enrich(items)
    export.export_list(enriched)
    export.export_csv(enriched)
    export.export_html_index(enriched)
    return items


def run_detail(items, args):
    flags = [item.get("flag") for item in items if item.get("flag")]
    if not flags:
        print("没有可抓取的比赛标识，跳过详情。")
        return {}
    details = crawler.fetch_details(items, force=args.force, delay=args.delay)
    enriched = export.enrich(items, details)
    export.export_list(enriched)
    export.export_csv(enriched)
    export.export_articles(enriched, details)
    export.export_html_index(enriched)
    export.export_summary(enriched, details)
    return details


def main():
    args = parse_args()
    crawler.ensure_dirs()
    if args.mode == "detail":
        path = config.LIST_JSON
        if not os.path.exists(path):
            print("找不到 %s，请先跑 --mode list" % path)
            return
        with open(path, encoding="utf-8") as handle:
            items = json.load(handle)
        run_detail(items, args)
        return
    items = run_list(args)
    if args.mode == "all":
        run_detail(items, args)


if __name__ == "__main__":
    main()
