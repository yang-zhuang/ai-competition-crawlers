"""导出：JSON 清单 / CSV / 正文 md / HTML 索引 / 汇总。"""
import csv
import html
import json
import os

import config
from crawler import safe_name


def _money(value):
    """奖金字段（如 '1' '10'）转成显示串；讯飞奖金多为等级/万，保留原值。"""
    if value is None or value == "":
        return ""
    return str(value)


def enrich(items, details=None):
    """补中文字段、链接、正文字数，并按 flag 去重。下游统一用本函数结果。"""
    details = details or {}
    enriched = []
    seen = set()
    for item in items:
        flag = str(item.get("flag") or "")
        if not flag or flag in seen:
            continue
        seen.add(flag)
        row = dict(item)
        status = str(item.get("status") or "")
        ctype = str(item.get("type_basic_problem") or "")
        row["status_cn"] = config.STATUS_CN.get(status, status)
        row["type_cn"] = config.TYPE_CN.get(ctype, ctype)
        row["name"] = item.get("name_basic_problem") or flag
        row["url"] = item.get("url") or (config.DETAIL_PAGE + flag)
        detail = details.get(flag)
        intro = (detail or {}).get("intro") or ""
        faq = (detail or {}).get("faq") or ""
        row["intro_len"] = len(intro)
        row["faq_len"] = len(faq)
        row["article_file"] = "赛事正文/%s.md" % safe_name(flag)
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
        ("flag", "标识"), ("name", "比赛名称"), ("status_cn", "状态"),
        ("type_cn", "类别"), ("industry", "行业"),
        ("bonus_basic_problem", "奖金"), ("team_count", "队伍数"),
        ("sponsorName_basic_problem", "主办方"),
        ("registerBegin_basic_problem", "报名开始"),
        ("registerEnd_basic_problem", "报名结束"),
        ("publish_time", "发布时间"),
        ("intro_len", "赛题正文字数"), ("faq_len", "FAQ字数"),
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
        flag = str(row.get("flag") or "")
        detail = details.get(flag)
        if not detail:
            continue
        lines = [
            "# %s" % (row.get("name") or flag),
            "",
            "- 标识: %s" % flag,
            "- 链接: %s" % row.get("url", ""),
            "- 状态: %s" % row.get("status_cn", ""),
            "- 类别: %s" % row.get("type_cn", ""),
            "- 行业: %s" % row.get("industry", ""),
            "- 奖金: %s" % _money(row.get("bonus_basic_problem")),
            "- 队伍数: %s" % row.get("team_count", ""),
            "- 主办方: %s" % row.get("sponsorName_basic_problem", ""),
            "",
            "## 赛题详情",
            "",
            detail.get("intro") or "（无）",
            "",
            "## 常见问题",
            "",
            detail.get("faq") or "（无）",
            "",
        ]
        path = os.path.join(out_dir, "%s.md" % safe_name(flag))
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
        count += 1
    print("已导出赛事正文: %s 个文件 -> %s" % (count, out_dir))


def export_html_index(enriched, path=None):
    path = path or config.HTML_INDEX
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rows = []
    for row in enriched:
        flag = str(row.get("flag") or "")
        name = html.escape(str(row.get("name") or flag))
        url = html.escape(str(row.get("url") or ""))
        article = "赛事正文/%s.md" % safe_name(flag)
        name_cell = '<a href="%s" target="_blank">%s</a>' % (url, name) if url else name
        article_cell = ('<a href="%s">看正文</a>' % article
                        if os.path.exists(os.path.join(config.DATA_DIR, article))
                        else "—")
        rows.append(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (html.escape(flag), name_cell,
               html.escape(str(row.get("status_cn") or "")),
               html.escape(str(row.get("type_cn") or "")),
               html.escape(str(row.get("industry") or "")), article_cell)
        )
    doc = (
        "<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
        "<title>讯飞 AI 开发者大赛赛事索引</title>"
        "<style>body{font-family:sans-serif;margin:24px;}"
        "table{border-collapse:collapse;width:100%%;font-size:14px}"
        "th,td{border:1px solid #ddd;padding:6px 10px;text-align:left}"
        "th{background:#f5f5f5}a{color:#1677ff;text-decoration:none}</style>"
        "</head><body><h1>讯飞 AI 开发者大赛赛事索引</h1>"
        "<p>比赛名点开是官网，看正文点开是本地 Markdown 文件。</p>"
        "<table><thead><tr><th>标识</th><th>比赛名称</th><th>状态</th>"
        "<th>类别</th><th>行业</th><th>正文</th></tr></thead><tbody>\n"
        + "\n".join(rows)
        + "\n</tbody></table></body></html>"
    )
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(doc)
    print("已导出赛事索引: %s" % path)


def export_summary(enriched, details, path=None):
    path = path or config.SUMMARY_JSON
    os.makedirs(os.path.dirname(path), exist_ok=True)
    by_status = {}
    by_type = {}
    for row in enriched:
        s = row.get("status_cn") or "未知"
        t = row.get("type_cn") or "未知"
        by_status[s] = by_status.get(s, 0) + 1
        by_type[t] = by_type.get(t, 0) + 1
    total_intro = sum(len((d or {}).get("intro") or "") for d in details.values())
    data = {
        "total": len(enriched),
        "details_fetched": len(details),
        "by_status": by_status,
        "by_type": by_type,
        "total_intro_chars": total_intro,
    }
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
    print("已导出汇总: %s" % path)
