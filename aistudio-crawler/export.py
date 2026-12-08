"""导出：JSON 清单 / CSV / 正文 md / HTML 索引 / 汇总。"""
import csv
import html
import json
import os

import config


def enrich(items, details=None):
    """补链接、正文长度，并按 id 去重。下游统一用本函数结果。"""
    details = details or {}
    enriched = []
    seen = set()
    for item in items:
        mid = str(item.get("id") or "")
        if not mid or mid in seen:
            continue
        seen.add(mid)
        row = dict(item)
        row["name"] = item.get("matchName") or mid
        row["url"] = item.get("url") or (config.DETAIL_PAGE + mid)
        detail = details.get(mid) or {}
        content = detail.get("matchContent") or []
        # matchContent 可能两次请求格式不同：list[{tabName,md}] 或 dict
        if isinstance(content, dict):
            content = list(content.values())
        mds = [str(c.get("md") or "") for c in content if isinstance(c, dict)]
        row["content_len"] = sum(len(m) for m in mds)
        row["tab_count"] = len(mds)
        row["article_file"] = "赛事正文/%s.md" % mid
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
        ("id", "编号"), ("name", "比赛名称"), ("processText", "状态"),
        ("matchType", "类型码"), ("tags", "标签"), ("reward", "奖池"),
        ("signupCount", "报名人数"), ("startTime", "开始时间"), ("endTime", "结束时间"),
        ("content_len", "正文字数"), ("tab_count", "正文板块数"),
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
        mid = str(row.get("id") or "")
        detail = details.get(mid)
        if not detail:
            continue
        content = detail.get("matchContent") or []
        if isinstance(content, dict):
            content = list(content.values())
        lines = [
            "# %s" % (row.get("name") or mid),
            "",
            "- 编号: %s" % mid,
            "- 链接: %s" % row.get("url", ""),
            "- 状态: %s" % (detail.get("processText") or row.get("processText") or ""),
            "- 标签: %s" % (detail.get("tags") or row.get("tags") or ""),
            "- 奖池: %s" % (detail.get("reward") or row.get("reward") or ""),
            "- 报名人数: %s" % (detail.get("signupCount") or row.get("signupCount") or ""),
            "- 开始: %s" % (detail.get("startTime") or row.get("startTime") or ""),
            "- 结束: %s" % (detail.get("endTime") or row.get("endTime") or ""),
            "",
        ]
        sections = 0
        for tab in content:
            if not isinstance(tab, dict):
                continue
            title = tab.get("tabName") or "赛题内容"
            md = str(tab.get("md") or "").strip()
            if not md:
                continue
            lines.extend(["## %s" % title, "", md, ""])
            sections += 1
        if sections == 0:
            # 详情页无正文时用列表摘要兜底
            summary = str(detail.get("matchAbs") or row.get("matchAbs") or "").strip()
            lines.extend(["## 赛题简介", "", summary or "（无）", ""])
        path = os.path.join(out_dir, "%s.md" % mid)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
        count += 1
    print("已导出赛事正文: %s 个文件 -> %s" % (count, out_dir))


def export_html_index(enriched, path=None):
    path = path or config.HTML_INDEX
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rows = []
    for row in enriched:
        mid = str(row.get("id") or "")
        name = html.escape(str(row.get("name") or mid))
        url = html.escape(str(row.get("url") or ""))
        article = "赛事正文/%s.md" % mid
        name_cell = '<a href="%s" target="_blank">%s</a>' % (url, name) if url else name
        article_cell = ('<a href="%s">看正文</a>' % article
                        if os.path.exists(os.path.join(config.DATA_DIR, article))
                        else "—")
        rows.append(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (html.escape(mid), name_cell,
               html.escape(str(row.get("processText") or "")),
               html.escape(str(row.get("tags") or "")),
               html.escape(str(row.get("signupCount") or "")), article_cell)
        )
    doc = (
        "<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
        "<title>百度 AI Studio 赛事索引</title>"
        "<style>body{font-family:sans-serif;margin:24px;}"
        "table{border-collapse:collapse;width:100%%;font-size:14px}"
        "th,td{border:1px solid #ddd;padding:6px 10px;text-align:left}"
        "th{background:#f5f5f5}a{color:#1677ff;text-decoration:none}</style>"
        "</head><body><h1>百度 AI Studio（飞桨星河社区）赛事索引</h1>"
        "<p>比赛名点开是官网，看正文点开是本地 Markdown 文件。</p>"
        "<table><thead><tr><th>编号</th><th>比赛名称</th><th>状态</th>"
        "<th>标签</th><th>报名数</th><th>正文</th></tr></thead><tbody>\n"
        + "\n".join(rows)
        + "\n</tbody></table></body></html>"
    )
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(doc)
    print("已导出赛事索引: %s" % path)


def export_summary(enriched, details, path=None):
    path = path or config.SUMMARY_JSON
    os.makedirs(os.path.dirname(path), exist_ok=True)
    total_content = sum(r.get("content_len", 0) for r in enriched)
    by_status = {}
    for row in enriched:
        s = row.get("processText") or "未知"
        by_status[s] = by_status.get(s, 0) + 1
    data = {
        "total": len(enriched),
        "details_fetched": len(details),
        "total_content_chars": total_content,
        "by_status": by_status,
    }
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
    print("已导出汇总: %s" % path)
