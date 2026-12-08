"""导出：JSON 清单 / CSV / 正文 md / HTML 索引 / 汇总。"""
import csv
import html
import json
import os

import config


def _money(value):
    """元转成显示串：300000 -> ￥300,000。"""
    try:
        n = float(value or 0)
    except (TypeError, ValueError):
        return str(value or "")
    return "￥%s" % format(int(n), ",") if n else ""


def enrich(items, details=None):
    """补中文字段、链接、正文字数，并按 id 去重。下游统一用本函数结果。"""
    details = details or {}
    enriched = []
    seen = set()
    for item in items:
        cid = str(item.get("id") or "")
        if not cid or cid in seen:
            continue
        seen.add(cid)
        row = dict(item)
        state = str(item.get("state") or "")
        row["state_cn"] = config.STATE_CN.get(state, state)
        row["url"] = item.get("url") or (config.BASE_URL + "/competitions/" + cid)
        detail = details.get(cid)
        desc = (detail or {}).get("cmptDescription") or ""
        data_desc = (detail or {}).get("cmptDataDescription") or ""
        row["description_len"] = len(desc)
        row["data_description_len"] = len(data_desc)
        row["article_file"] = "赛事正文/%s.md" % cid
        # 主办方名单
        orgs = item.get("organizers") or []
        row["organizer"] = "、".join(
            str(o.get("name", "")).strip() for o in orgs if isinstance(o, dict))
        # 标签
        tags = item.get("tags") or []
        row["tags_cn"] = "、".join(
            str(t.get("nameCn", "")).strip() for t in tags if isinstance(t, dict))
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
        ("id", "编号"), ("title", "比赛名称"), ("state_cn", "状态"),
        ("typeLabel", "类别"), ("reward", "奖金(元)"), ("teams", "队伍数"),
        ("users", "人数"), ("startTime", "开始时间"), ("endTime", "结束时间"),
        ("organizer", "主办方"), ("tags_cn", "标签"),
        ("description_len", "赛题说明字数"), ("data_description_len", "数据说明字数"),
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
        lines = [
            "# %s" % (detail.get("title") or row.get("title") or cid),
            "",
            "- 编号: %s" % cid,
            "- 链接: %s" % row.get("url", ""),
            "- 状态: %s" % row.get("state_cn", ""),
            "- 类别: %s" % row.get("typeLabel", ""),
            "- 奖金: %s" % _money(detail.get("reward") or row.get("reward")),
            "- 队伍数: %s" % row.get("teams", ""),
            "",
            "## 赛题说明",
            "",
            detail.get("cmptDescription") or "（无）",
            "",
            "## 数据说明",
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
        name = html.escape(str(row.get("title") or cid))
        url = html.escape(str(row.get("url") or ""))
        article = "赛事正文/%s.md" % cid
        name_cell = '<a href="%s" target="_blank">%s</a>' % (url, name) if url else name
        article_cell = ('<a href="%s">看正文</a>' % article
                        if os.path.exists(os.path.join(config.DATA_DIR, article))
                        else "—")
        rows.append(
            "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>"
            % (html.escape(cid), name_cell,
               html.escape(str(row.get("state_cn") or "")),
               html.escape(str(row.get("typeLabel") or "")),
               html.escape(_money(row.get("reward"))), article_cell)
        )
    doc = (
        "<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
        "<title>DataFountain 赛事索引</title>"
        "<style>body{font-family:sans-serif;margin:24px;}"
        "table{border-collapse:collapse;width:100%%;font-size:14px}"
        "th,td{border:1px solid #ddd;padding:6px 10px;text-align:left}"
        "th{background:#f5f5f5}a{color:#1677ff;text-decoration:none}</style>"
        "</head><body><h1>DataFountain 赛事索引</h1>"
        "<p>比赛名点开是官网，看正文点开是本地 Markdown 文件。</p>"
        "<table><thead><tr><th>编号</th><th>比赛名称</th><th>状态</th>"
        "<th>类别</th><th>奖金</th><th>正文</th></tr></thead><tbody>\n"
        + "\n".join(rows)
        + "\n</tbody></table></body></html>"
    )
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(doc)
    print("已导出赛事索引: %s" % path)


def export_summary(enriched, details, path=None):
    path = path or config.SUMMARY_JSON
    os.makedirs(os.path.dirname(path), exist_ok=True)
    by_state = {}
    for row in enriched:
        key = row.get("state_cn") or "未知"
        by_state[key] = by_state.get(key, 0) + 1
    # 奖金字段不全是纯数字（如 "15.5万港元"），只累加能解析的，避免汇总崩掉
    total_bonus = 0.0
    for row in enriched:
        try:
            total_bonus += float(row.get("reward") or 0)
        except (TypeError, ValueError):
            pass
    data = {
        "total": len(enriched),
        "details_fetched": len(details),
        "by_state": by_state,
        "total_bonus": total_bonus,
    }
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
    print("已导出汇总: %s" % path)
