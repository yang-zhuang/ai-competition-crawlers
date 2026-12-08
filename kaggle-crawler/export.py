"""Kaggle 导出：JSON / CSV / Markdown 正文 / 可点击 HTML 索引 / 汇总。"""

import csv
import html
import json
import os

import config
import crawler


def enrich(items, details=None):
    """把列表补上中文类别、链接、正文文件路径、字数统计，并按 slug 去重。"""
    details = details or {}
    result = []
    seen = set()
    for item in items:
        slug = str(item.get("slug") or crawler.slug_from_ref(item.get("ref") or item.get("url")))
        if not slug or slug in seen:
            continue
        seen.add(slug)
        row = dict(item)
        row["slug"] = slug
        row["category_cn"] = config.CATEGORY_CN.get(item.get("category"), item.get("category") or "其他")
        row["url"] = item.get("url") or item.get("ref") or ("https://www.kaggle.com/competitions/" + slug)
        detail = details.get(slug)
        desc = (detail or {}).get("description") or item.get("description") or ""
        row["description"] = desc
        row["description_len"] = len(desc)
        row["article_file"] = "赛事正文/%s.md" % slug
        result.append(row)
    return result


def export_list(rows, path=None):
    path = path or config.LIST_JSON
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(rows, handle, ensure_ascii=False, indent=2)
    print("已导出列表 JSON: %s (%d 条)" % (path, len(rows)))


CSV_FIELDS = ["编号", "比赛名称", "类别", "奖金", "队伍数", "截止时间", "链接", "简介字数", "正文文件"]


def export_csv(rows, path=None):
    path = path or config.CSV_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(CSV_FIELDS)
        for row in rows:
            writer.writerow([
                row.get("id", ""), row.get("title", ""), row.get("category_cn", ""),
                row.get("reward", ""), row.get("teamCount", ""), row.get("deadline", ""),
                row.get("url", ""), row.get("description_len", 0), row.get("article_file", ""),
            ])
    print("已导出摘要 CSV: %s" % path)


def export_articles(rows, details, path_dir=None):
    """每场导出一个 Markdown 正文文件（Kaggle API 只给简介，如实标注）。"""
    path_dir = path_dir or config.ARTICLE_DIR
    os.makedirs(path_dir, exist_ok=True)
    count = 0
    for row in rows:
        slug = row.get("slug")
        detail = details.get(slug, {})
        lines = [
            "# %s" % detail.get("title", row.get("title", "")),
            "",
            "- 链接：%s" % row.get("url", ""),
            "- 类别：%s" % row.get("category_cn", ""),
            "- 奖金：%s" % (detail.get("reward") or row.get("reward") or "—"),
            "- 队伍数：%s" % (detail.get("teamCount") if detail.get("teamCount") is not None else row.get("teamCount", "—")),
            "- 截止时间：%s" % (detail.get("deadline") or row.get("deadline") or "—"),
            "- 评测指标：%s" % (detail.get("evaluationMetric") or "—"),
            "- 标签：%s" % ("、".join(t.get("name", "") for t in (detail.get("tags") or [])) or "—"),
            "",
            "## 赛题简介",
            "",
            detail.get("description") or row.get("description") or "（该比赛简介为空）",
            "",
            "> 说明：以上来自 Kaggle 官方 API。Kaggle 的完整赛题说明长文只在网页上，"
            "API 不提供，本文件未抓取网页长文。",
            "",
        ]
        with open(os.path.join(path_dir, "%s.md" % slug), "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
        count += 1
    print("已导出赛事正文: %d 个文件 -> %s" % (count, path_dir))


def export_html_index(rows, path=None):
    """生成可点击索引：比赛名链 Kaggle，正文链本地 md。"""
    path = path or config.HTML_INDEX
    os.makedirs(os.path.dirname(path), exist_ok=True)
    body = []
    for row in rows:
        name = html.escape(str(row.get("title", "")))
        url = html.escape(str(row.get("url", "")))
        name_cell = '<a href="%s" target="_blank">%s</a>' % (url, name)
        article = "赛事正文/%s.md" % row.get("slug")
        article_cell = '<a href="%s">看正文</a>' % article if os.path.exists(os.path.join(config.DATA_DIR, article)) else "—"
        body.append(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (html.escape(str(row.get("id", ""))), name_cell,
               html.escape(str(row.get("category_cn", ""))),
               html.escape(str(row.get("reward", ""))), article_cell)
        )
    doc = (
        '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n'
        '<title>Kaggle 赛事索引</title>\n'
        '<style>\nbody{font-family:sans-serif;margin:24px}\n'
        'table{border-collapse:collapse;width:100%%;font-size:14px}\n'
        'th,td{border:1px solid #ddd;padding:8px;text-align:left}\n'
        'th{background:#f5f5f5}\n</style>\n</head>\n<body>\n'
        '<h1>Kaggle 赛事索引</h1>\n'
        '<p>比赛名点开是 Kaggle 官网，正文点开是本地 Markdown 文件。</p>\n'
        '<table><thead><tr><th>编号</th><th>比赛名称</th><th>类别</th>'
        '<th>奖金</th><th>正文</th></tr></thead>\n<tbody>\n'
        + "\n".join(body) + "\n</tbody></table>\n</body>\n</html>\n"
    )
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(doc)
    print("已导出可点击索引: %s" % path)


def export_summary(rows, details, path=None):
    path = path or config.SUMMARY_JSON
    by_category = {}
    for row in rows:
        key = row.get("category_cn", "其他")
        by_category[key] = by_category.get(key, 0) + 1
    summary = {
        "total": len(rows),
        "details_fetched": len(details),
        "by_category": by_category,
    }
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
    print("已导出汇总 JSON: %s" % path)


def load_list_json():
    if not os.path.exists(config.LIST_JSON):
        return []
    try:
        with open(config.LIST_JSON, encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return []
