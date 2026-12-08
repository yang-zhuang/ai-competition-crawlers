"""天池大赛爬虫命令行入口。

用法见 README.md。三种模式：
  list    只抓竞赛列表
  detail  只抓详情（读取已导出的 competitions.json 里的 raceId）
  all     先抓列表再抓详情（默认）
"""

import argparse
import os
import sys

# Windows 控制台中文输出防乱码
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import config
import crawler
import export


def parse_args():
    parser = argparse.ArgumentParser(
        description="抓取阿里云天池大赛的竞赛列表与赛题详情（公开接口，无需登录）")
    parser.add_argument("--mode", choices=["list", "detail", "all"], default="all",
                        help="抓取模式：list=列表, detail=详情, all=两者都抓（默认 all）")
    parser.add_argument("--max-items", type=int, default=0,
                        help="最多抓多少场竞赛，0 表示不限（默认 0）")
    parser.add_argument("--max-pages", type=int, default=0,
                        help="最多抓多少页列表，每页约 10 场，0 表示不限（默认 0）")
    parser.add_argument("--delay", type=float, default=config.DEFAULT_DELAY,
                        help="每次请求后的等待秒数（默认 0.5）")
    parser.add_argument("--active", choices=["", "1", "0"], default="",
                        help="按状态过滤：空=全部, 1=进行中, 0=已结束（默认空）")
    parser.add_argument("--tab", default="",
                        help="类别 visualTab：空=全部, 1=AI大模型赛, 2=数据算法赛, "
                             "3=工程开发赛, 4=日常学习赛, 0=其他（默认空）")
    parser.add_argument("--force", action="store_true",
                        help="强制重抓详情，忽略已抓过的缓存（默认不强制）")
    parser.add_argument("--with-forum", action="store_true",
                        help="同时抓论坛帖子正文（公开接口，无需登录；默认不抓）")
    parser.add_argument("--max-forum-pages", type=int, default=1,
                        help="每场比赛论坛帖子列表最多翻几页，每页12条，默认1页。"
                             "设0表示不限（热门比赛帖子上千条，会非常慢，不建议）")
    return parser.parse_args()


def run_list(args):
    """抓列表并立即导出，返回列表数据。"""
    items = crawler.fetch_list(
        visual_tab=args.tab, is_active=args.active,
        max_items=args.max_items, max_pages=args.max_pages, delay=args.delay)
    enriched = export.enrich(items)
    export.export_list(enriched)
    export.export_csv(enriched)
    export.export_html_index(enriched)
    return items


def run_detail(items, args):
    """抓详情并重新导出正文、带字数统计的列表、HTML 索引与汇总。"""
    # isSeries=1 是系列赛容器（如"2026CCL系列赛"），本身没有独立赛题正文，
    # getDetail 会报系统错误，直接跳过，避免污染失败记录。
    skipped = [item for item in items if str(item.get("isSeries")) == "1"]
    if skipped:
        print("跳过 %s 个系列赛容器（无独立赛题正文）：" % len(skipped))
        for item in skipped:
            print("  - %s" % item.get("name"))

    race_ids = [item.get("raceId") for item in items
                if item.get("raceId") and str(item.get("isSeries")) != "1"]
    if not race_ids:
        print("没有可抓取的 raceId，跳过详情。")
        return {}
    details = crawler.fetch_details(race_ids, force=args.force, delay=args.delay)
    enriched = export.enrich(items, details)

    forum_results = {}
    if args.with_forum:
        race_names = {str(x.get("raceId")): x.get("name") for x in items}
        forum_results = crawler.fetch_forums(
            race_ids, max_pages=args.max_forum_pages,
            force=args.force, delay=args.delay)
        export.export_forum_articles(forum_results, race_names)

    export.export_list(enriched)
    export.export_csv(enriched)
    export.export_articles(enriched, details)
    export.export_html_index(enriched, forum_results=forum_results)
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
