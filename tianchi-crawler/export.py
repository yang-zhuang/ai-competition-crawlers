"""把抓取结果导出成 JSON（完整字段）、CSV（摘要表）、Markdown（赛事正文）和 HTML 索引。"""

import csv
import html
import json
import os

import config

# CSV 摘要列：(表头, 记录字段名)
CSV_COLUMNS = [
    ("编号", "raceId"),
    ("比赛名称", "name"),
    ("类别", "category_cn"),
    ("奖金", "bonus"),
    ("币种", "currency_cn"),
    ("队伍数", "teamCount"),
    ("开始时间", "raceStartTime"),
    ("比赛结束", "raceEndTime"),
    ("报名开始", "signupStartTime"),
    ("报名结束", "signupEndTime"),
    ("标签", "tagsList"),
    ("链接", "url"),
    ("赛题说明字数", "information_chars"),
    ("赛制字数", "introduction_chars"),
    ("正文文件", "article_file"),
]


def load_list_json(path=None):
    path = path or config.LIST_JSON
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def save_json(data, path):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
    return path


def enrich(items, details=None):
    """给列表补字段：中文类别、中文币种、链接、正文字数、正文文件名。

    CSV / JSON / HTML 三处都必须用本函数的返回值，
    否则就会出现"链接列为空"这种漏字段问题。
    """
    details = details or {}
    enriched = []
    seen = set()
    for item in items:
        rid = str(item.get("raceId"))
        if not rid or rid in seen:
            continue
        seen.add(rid)
        row = dict(item)
        row["category_cn"] = config.TAB_NAMES.get(str(item.get("visualTab")), "其他")
        row["currency_cn"] = {0: "人民币", 1: "美元"}.get(item.get("currency"), "")
        row["url"] = item.get("url") or config.DETAIL_PAGE.format(race_id=rid)

        detail = details.get(rid)
        if detail:
            race = detail.get("race") or {}
            information = race.get("information") or ""
            introduction = race.get("introduction") or ""
        else:
            information = introduction = ""
        row["information_chars"] = len(information)
        row["introduction_chars"] = len(introduction)
        row["article_file"] = "赛事正文/%s.md" % rid if (information or introduction) else ""
        enriched.append(row)
    return enriched


def export_list(enriched, path=None):
    """导出列表到 competitions.json。"""
    path = save_json(enriched, path or config.LIST_JSON)
    print("已导出列表 JSON: %s (%s 条)" % (path, len(enriched)))
    return path


def export_csv(enriched, path=None):
    """导出摘要表到 competitions.csv，UTF-8 BOM 便于 Excel 双击打开。"""
    path = path or config.LIST_CSV
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([title for title, _ in CSV_COLUMNS])
        for item in enriched:
            row = []
            for _, key in CSV_COLUMNS:
                value = item.get(key, "")
                if isinstance(value, list):
                    value = "/".join(str(v) for v in value)
                row.append(value)
            writer.writerow(row)
    print("已导出摘要 CSV: %s" % path)
    return path


def export_articles(enriched, details):
    """把每场赛事正文导出成独立 Markdown 文件，放到 data/赛事正文/。"""
    out_dir = os.path.join(config.DATA_DIR, "赛事正文")
    os.makedirs(out_dir, exist_ok=True)
    count = 0
    for row in enriched:
        rid = str(row.get("raceId"))
        detail = details.get(rid)
        if not detail:
            continue
        race = detail.get("race") or {}
        information = race.get("information") or ""
        introduction = race.get("introduction") or ""
        if not information and not introduction:
            continue

        lines = [
            "# %s" % (row.get("name") or "未命名比赛"),
            "",
            "- 编号：%s" % rid,
            "- 类别：%s" % row.get("category_cn"),
            "- 奖金：%s %s" % (row.get("bonus"), row.get("currency_cn")),
            "- 队伍数：%s" % row.get("teamCount"),
            "- 比赛时间：%s ~ %s" % (row.get("raceStartTime"), row.get("raceEndTime")),
            "- 天池链接：%s" % row.get("url"),
            "",
            "## 赛制介绍",
            "",
            introduction or "（无）",
            "",
            "## 赛题说明",
            "",
            information or "（无）",
            "",
        ]
        path = os.path.join(out_dir, "%s.md" % rid)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
        count += 1
    print("已导出赛事正文: %s 个文件 -> %s" % (count, out_dir))
    return out_dir


def export_html_index(enriched, path=None, forum_results=None):
    """生成可点击的 HTML 索引：比赛名链到天池，正文链到本地 md。"""
    path = path or os.path.join(config.DATA_DIR, "赛事索引.html")
    forum_results = forum_results or {}
    rows = []
    for row in enriched:
        name = html.escape(str(row.get("name") or ""))
        url = html.escape(str(row.get("url") or ""))
        article = html.escape(str(row.get("article_file") or ""))
        article_cell = ('<a href="%s">看正文</a>' % article) if article else "—"
        name_cell = '<a href="%s" target="_blank">%s</a>' % (url, name)
        rid = str(row.get("raceId"))
        posts = forum_results.get(rid) or {}
        forum_cell = ('<a href="论坛/%s/">%s 条</a>' % (rid, len(posts))) if posts else "—"
        rows.append(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (html.escape(rid), name_cell,
               html.escape(str(row.get("category_cn"))),
               html.escape(str(row.get("bonus"))), article_cell, forum_cell)
        )
    head = (
        '<!DOCTYPE html>\n<html lang="zh-CN"><head><meta charset="utf-8">\n'
        '<title>天池赛事索引</title>\n'
        '<style>\n'
        'body{font-family:"Microsoft YaHei",sans-serif;margin:24px;color:#222}\n'
        'table{border-collapse:collapse;width:100%%;font-size:14px}\n'
        'th,td{border:1px solid #ddd;padding:7px 10px;text-align:left}\n'
        'th{background:#f2f5f9}a{color:#1366ec;text-decoration:none}\n'
        'tr:nth-child(even){background:#fafbfc}\n'
        '</style></head><body>\n'
        '<h2>天池赛事索引（共 %d 场）</h2>\n'
        '<p>比赛名点开是天池官网，正文和论坛点开是本地文件。</p>\n'
        '<table><thead><tr><th>编号</th><th>比赛名称</th><th>类别</th>'
        '<th>奖金</th><th>正文</th><th>论坛</th></tr></thead>\n<tbody>\n'
    ) % len(enriched)
    doc = head + "\n".join(rows) + "\n</tbody></table></body></html>\n"
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(doc)
    print("已导出可点击索引: %s" % path)
    return path


def export_forum_articles(forum_results, race_names=None):
    """把论坛帖子正文导出成 data/论坛/<raceId>/<postId>.md。"""
    race_names = race_names or {}
    count = 0
    for rid, posts in forum_results.items():
        out_dir = os.path.join(config.FORUM_DIR, str(rid))
        os.makedirs(out_dir, exist_ok=True)
        for pid, detail in posts.items():
            body = detail.get("body") or detail.get("originalBody") or ""
            title = detail.get("title") or detail.get("originalTitle") or "无标题"
            nick = detail.get("nickName") or ""
            published = detail.get("gmtPublish") or ""
            attachments = detail.get("attachmentObjList") or []

            lines = [
                "# %s" % title,
                "",
                "- 帖子编号：%s" % pid,
                "- 比赛：%s" % (race_names.get(str(rid)) or detail.get("raceName") or rid),
                "- 作者：%s" % nick,
                "- 发布时间：%s" % published,
                "- 原帖：%s/forum/issueDetail?postId=%s" % (config.BASE_URL, pid),
                "",
                "## 正文",
                "",
                body or "（无正文）",
            ]
            if attachments:
                lines.extend(["", "## 附件", ""])
                for att in attachments:
                    name = att.get("fileName") or att.get("name") or "附件"
                    url = att.get("fileUrl") or att.get("url") or ""
                    lines.append("- [%s](%s)" % (name, url))
            lines.append("")

            path = os.path.join(out_dir, "%s.md" % pid)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("\n".join(lines))
            count += 1
    print("已导出论坛正文: %s 条 -> %s" % (count, config.FORUM_DIR))
    return count


def export_summary(enriched, details, path=None):
    """导出汇总统计 summary.json。"""
    from datetime import datetime

    by_tab = {}
    for item in enriched:
        key = str(item.get("category_cn", "其他"))
        by_tab[key] = by_tab.get(key, 0) + 1

    summary = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_competitions": len(enriched),
        "details_fetched": len(details),
        "by_category": by_tab,
        "total_bonus": sum(float(item.get("bonus") or 0) for item in enriched),
    }
    if details:
        summary["information_total_chars"] = sum(
            len(((d.get("race") or {}).get("information") or "")) for d in details.values())
    path = save_json(summary, path or config.SUMMARY_JSON)
    print("已导出汇总 JSON: %s" % path)
    return summary
