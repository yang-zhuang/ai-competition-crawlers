"""Kaggle 爬虫命令行入口。

用法见 README.md。三种模式：
  list    只抓竞赛列表
  detail  只抓详情（读取已导出的 competitions.json）
  all     先抓列表再抓详情（默认）
"""

import argparse
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import config
import crawler
import export


def parse_args():
    parser = argparse.ArgumentParser(
        description="抓取 Kaggle 竞赛列表与详情（官方 API，需 token）")
    parser.add_argument("--mode", choices=["list", "detail", "all"], default="all",
                        help="抓取模式：list=列表, detail=详情, all=两者都抓（默认 all）")
    parser.add_argument("--search", default="",
                        help="搜索关键词，如 titanic；为空抓默认列表（约21场进行中的比赛）")
    parser.add_argument("--max-items", type=int, default=0,
                        help="最多抓多少场，0 表示不限（默认 0）")
    parser.add_argument("--max-pages", type=int, default=0,
                        help="最多翻多少页列表，每页 20 条，0 表示翻到空页为止")
    parser.add_argument("--delay", type=float, default=config.DEFAULT_DELAY,
                        help="每次请求后的等待秒数（默认 0.5）")
    parser.add_argument("--force", action="store_true",
                        help="强制重抓详情，忽略已抓过的缓存（默认不强制）")
    parser.add_argument("--source", choices=["api", "web"], default="api",
                        help="列表来源：api=官方API(默认,约21场), web=浏览器翻页抓全站(需人工过一次验证码)")
    parser.add_argument("--captcha-timeout", type=int, default=180,
                        help="网页模式等人工过验证码的秒数（默认180）")
    return parser.parse_args()


def run_list(args):
    """抓列表并立即导出，返回列表数据。"""
    if args.source == "web":
        import web_crawler
        items = web_crawler.fetch_all_pages(
            max_pages=args.max_pages, delay=args.delay,
            timeout_sec=args.captcha_timeout)
        if args.max_items:
            items = items[:args.max_items]
    else:
        items = crawler.fetch_list(
            search=args.search, max_pages=args.max_pages,
            max_items=args.max_items, delay=args.delay)
    enriched = export.enrich(items)
    export.export_list(enriched)
    export.export_csv(enriched)
    export.export_html_index(enriched)
    return items


def run_detail(items, args):
    """抓详情并重新导出正文、列表、索引与汇总。"""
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

    if args.mode == "list":
        run_list(args)
    elif args.mode == "detail":
        items = export.load_list_json()
        if not items:
            print("找不到 data/competitions.json，请先运行 --mode list。")
            return 1
        if args.max_items:
            items = items[:args.max_items]
        run_detail(items, args)
    else:
        items = run_list(args)
        run_detail(items, args)

    progress = crawler.load_progress()
    print("\n完成。已抓详情 %s 场，失败 %s 场。" %
          (len(progress.get("done", [])), len(progress.get("failed", {}))))
    if progress.get("failed"):
        print("失败明细见 data/progress.json 的 failed 字段。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
