"""导出：JSON 清单 / CSV / 正文 md / HTML 索引 / 汇总。"""
import csv
import html
import json
import os

import config


def _organizer(row, detail=None):
    """主办方：从列表或详情的 organizers 数组取名字。"""
    orgs = (detail or {}).get("organizers") or row.get("organizers") or []
    return "、".join(str(o.get("name", "")).strip()
                    for o in orgs if isinstance(o, dict) and o.get("name"))


def _money(value):
    if value is None or value == "":
        return ""
    return str(value)


def enrich(items, details=None):
    """补链接、字数、主办方，并按 cmptId 去重。下游统一用本函数结果。"""
    details = details or {}
    enriched = []
    seen = set()
    for item in items:
        cid = str(item.get("cmptId") or item.get("id") or "")
        if not cid or cid in seen:
            continue
        seen.add(cid)
        row = dict(item)
        row["id"] = cid
        row["name"] = item.get("title") or cid
        row["url"] = config.DETAIL_PAGE + "/" + cid
        detail = details.get(cid)
        row["organizer"] = _organizer(row, detail)
        desc = (detail or {}).get("cmptDescription") or ""
        data_desc = (detail or {}).get("cmptDataDescription") or ""
        faq = (detail or {}).get("cmptFaq") or ""
        row["description_len"] = len(desc)
        row["data_description_len"] = len(data_desc)
        row["faq_len"] = len(faq)
        row["article_file"] = "赛事正文/%s.md" % cid
        enriched.append(row)
    return enriched


def export_list(enriched, path=None):
    path = path or config.LIST_JSON
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(enriched, handle, ensure_ascii=False, indent=2)
    print("已导出列表 JSON: %s (%s 条)" % (path, len(enriched)))


def export_csv(enriched, path=None):
    path = path or config.CSV_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fields = [
        ("id", "编号"), ("name", "比赛名称"), ("itemType", "类型"),
        ("rewardBonus", "奖金"), ("signup", "报名数"), ("submit", "提交数"),
        ("startTime", "开始时间"), ("endTime", "结束时间"),
        ("organizer", "主办方"),
        ("description_len", "赛题说明字数"), ("data_description_len", "数据说明字数"),
        ("faq_len", "FAQ字数"),
        ("url", "链接"), ("article_file", "正文文件"),
    ]
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([cn for _, cn in fields])
        for row in enriched:
            writer.writerow([row.get(key, "") for key, _ in fields])
    print("已导出清单 CSV: %s" % path)


def export_articles(enriched, details, out_dir=None):
    out_dir = out_dir or config.ARTICLE_DIR
    os.makedirs(out_dir, exist_ok=True)
    count = 0
    for row in enriched:
        cid = str(row.get("id") or "")
        detail = details.get(cid)
        if not detail:
            continue
        race = detail.get("race") or {}
        lines = [
            "# %s" % (row.get("name") or cid),
            "",
            "- 编号: %s" % cid,
            "- 大赛: %s" % (race.get("title") or "CCF BDCI"),
            "- 链接: %s" % row.get("url", ""),
            "- 奖金: %s" % _money(detail.get("reward") or row.get("rewardBonus")),
            "- 报名数: %s" % row.get("signup", ""),
            "- 提交数: %s" % row.get("submit", ""),
            "- 主办方: %s" % row.get("organizer", ""),
            "- 开始: %s" % row.get("startTime", ""),
            "- 结束: %s" % row.get("endTime", ""),
            "",
            "## 赛题说明",
            "",
            detail.get("cmptDescription") or "（无）",
            "",
            "## 数据/结果说明",
            "",
            detail.get("cmptDataDescription") or "（无）",
            "",
            "## 常见问题",
            "",
            detail.get("cmptFaq") or "（无）",
            "",
        ]
        path = os.path.join(out_dir, "%s.md" % cid)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
        count += 1
    print("已导出赛事正文: %s 个文件 -> %s" % (count, out_dir))


def export_html_index(enriched, path=None):
    path = path or config.HTML_INDEX
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rows = []
    for row in enriched:
        cid = str(row.get("id") or "")
        name = html.escape(str(row.get("name") or cid))
        url = html.escape(str(row.get("url") or ""))
        article = "赛事正文/%s.md" % cid
        name_cell = '<a href="%s" target="_blank">%s</a>' % (url, name) if url else name
        article_cell = ('<a href="%s">看正文</a>' % article
                        if os.path.exists(os.path.join(config.DATA_DIR, article))
                        else "—")
        rows.append(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (html.escape(cid), name_cell,
               html.escape(str(row.get("organizer") or "")),
               html.escape(str(row.get("signup") or "")),
               html.escape(str(row.get("submit") or "")), article_cell)
        )
    doc = (
        "<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
        "<title>中科息壤 CCF-BDCI 赛事索引</title>"
        "<style>body{font-family:sans-serif;margin:24px;}"
        "table{border-collapse:collapse;width:100%%;font-size:14px}"
        "th,td{border:1px solid #ddd;padding:6px 10px;text-align:left}"
        "th{background:#f5f5f5}a{color:#1677ff;text-decoration:none}</style>"
        "</head><body><h1>中科息壤 CCF-BDCI 赛事索引</h1>"
        "<p>比赛名点开是官网，看正文点开是本地 Markdown 文件。</p>"
        "<table><thead><tr><th>编号</th><th>比赛名称</th><th>主办方</th>"
        "<th>报名数</th><th>提交数</th><th>正文</th></tr></thead><tbody>\n"
        + "\n".join(rows)
        + "\n</tbody></table></body></html>"
    )
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(doc)
    print("已导出赛事索引: %s" % path)


def export_summary(enriched, details, path=None):
    path = path or config.SUMMARY_JSON
    os.makedirs(os.path.dirname(path), exist_ok=True)
    total_desc = sum(len((d or {}).get("cmptDescription") or "") for d in details.values())
    data = {
        "total": len(enriched),
        "details_fetched": len(details),
        "total_description_chars": total_desc,
    }
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
    print("已导出汇总: %s" % path)
