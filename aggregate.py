"""汇总六个竞赛爬虫的结果：统一总表 + 可点击总索引页。

零依赖，只用 Python 标准库。读取每个子项目 data/competitions.csv，
按统一字段映射合并，输出到 output/。
"""

import csv
import html
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(BASE, "aggregated-data")

# 每个平台：目录名 / 显示名 / 字段映射（统一列 -> 源 CSV 列）
# 源列为 None 表示该平台没有该字段，留空。
PLATFORMS = [
    {
        "dir": "competition-crawlers/tianchi-crawler",
        "name": "天池",
        "map": {
            "比赛名称": "比赛名称",
            "状态": None,
            "类别": "类别",
            "奖金": "奖金",
            "队伍数": "队伍数",
            "开始时间": "开始时间",
            "结束时间": "比赛结束",
            "主办方": None,
            "正文字数": "赛题说明字数",
            "链接": "链接",
            "正文文件": "正文文件",
        },
        "奖金后缀列": "币种",
    },
    {
        "dir": "competition-crawlers/kaggle-crawler",
        "name": "Kaggle",
        "map": {
            "比赛名称": "比赛名称",
            "状态": None,
            "类别": "类别",
            "奖金": "奖金",
            "队伍数": "队伍数",
            "开始时间": None,
            "结束时间": "截止时间",
            "主办方": None,
            "正文字数": "简介字数",
            "链接": "链接",
            "正文文件": "正文文件",
        },
        "奖金后缀列": None,
    },
    {
        "dir": "competition-crawlers/datafountain-crawler",
        "name": "DataFountain",
        "map": {
            "比赛名称": "比赛名称",
            "状态": "状态",
            "类别": "类别",
            "奖金": "奖金(元)",
            "队伍数": "队伍数",
            "开始时间": "开始时间",
            "结束时间": "结束时间",
            "主办方": "主办方",
            "正文字数": "赛题说明字数",
            "链接": "链接",
            "正文文件": "正文文件",
        },
        "奖金后缀列": None,
    },
    {
        "dir": "competition-crawlers/xfyun-crawler",
        "name": "讯飞",
        "map": {
            "比赛名称": "比赛名称",
            "状态": "状态",
            "类别": "类别",
            "奖金": "奖金",
            "队伍数": "队伍数",
            "开始时间": "报名开始",
            "结束时间": "报名结束",
            "主办方": "主办方",
            "正文字数": "赛题正文字数",
            "链接": "链接",
            "正文文件": "正文文件",
        },
        "奖金后缀列": None,
    },
    {
        "dir": "competition-crawlers/xir-crawler",
        "name": "中科息壤(CCF-BDCI)",
        "map": {
            "比赛名称": "比赛名称",
            "状态": None,
            "类别": "类型",
            "奖金": "奖金",
            "队伍数": "报名数",
            "开始时间": "开始时间",
            "结束时间": "结束时间",
            "主办方": "主办方",
            "正文字数": "赛题说明字数",
            "链接": "链接",
            "正文文件": "正文文件",
        },
        "奖金后缀列": None,
    },
    {
        "dir": "competition-crawlers/aistudio-crawler",
        "name": "百度AI Studio",
        "map": {
            "比赛名称": "比赛名称",
            "状态": "状态",
            "类别": "类型码",
            "奖金": "奖池",
            "队伍数": "报名人数",
            "开始时间": "开始时间",
            "结束时间": "结束时间",
            "主办方": None,
            "正文字数": "正文字数",
            "链接": "链接",
            "正文文件": "正文文件",
        },
        "奖金后缀列": None,
    },
]

UNIFIED_COLUMNS = [
    "平台", "比赛名称", "状态", "类别", "奖金", "队伍数",
    "开始时间", "结束时间", "主办方", "正文字数", "链接", "正文文件",
]


def read_platform(cfg):
    """读单个平台 CSV，返回统一字段的行列表。"""
    path = os.path.join(BASE, cfg["dir"], "data", "competitions.csv")
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as handle:
        for src in csv.DictReader(handle):
            out = {"平台": cfg["name"]}
            for unified, source in cfg["map"].items():
                value = src.get(source, "") if source else ""
                out[unified] = value or ""
            # 天池奖金带币种，拼到奖金后
            suffix_col = cfg.get("奖金后缀列")
            if suffix_col and out["奖金"]:
                suffix = src.get(suffix_col, "")
                if suffix:
                    out["奖金"] = "%s %s" % (out["奖金"], suffix)
            # 正文文件加平台目录前缀，指向复制后的子项目
            article = out["正文文件"]
            if article:
                out["正文文件"] = "%s/data/%s" % (cfg["dir"], article)
            rows.append(out)
    return rows


def write_csv(rows):
    path = os.path.join(OUTPUT, "全部比赛.csv")
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=UNIFIED_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def write_html(rows):
    """总索引页：外链点官网，正文列点复制后的本地 md。"""
    by_platform = {}
    for row in rows:
        by_platform.setdefault(row["平台"], []).append(row)

    parts = [
        "<!DOCTYPE html>",
        "<html lang=\"zh-CN\"><head><meta charset=\"utf-8\">",
        "<title>AI比赛 · 全部赛事总索引</title>",
        "<style>",
        "body{font-family:-apple-system,'Microsoft YaHei',sans-serif;margin:24px;color:#222}",
        "h1{font-size:24px}h2{font-size:18px;margin-top:32px}",
        "table{border-collapse:collapse;width:100%;font-size:13px}",
        "th,td{border:1px solid #ddd;padding:6px 8px;text-align:left}",
        "th{background:#f5f5f5;position:sticky;top:0}",
        "tr:nth-child(even){background:#fafafa}",
        "a{color:#1668dc;text-decoration:none}a:hover{text-decoration:underline}",
        ".meta{color:#666;font-size:13px;margin-bottom:16px}",
        "</style></head><body>",
        "<h1>AI比赛 · 全部赛事总索引</h1>",
        "<div class=\"meta\">共 %d 场，来自 %d 个平台。外链点官网，“正文”点本地抓取的 Markdown。</div>" % (len(rows), len(by_platform)),
    ]
    for platform, items in by_platform.items():
        parts.append("<h2>%s（%d 场）</h2>" % (html.escape(platform), len(items)))
        parts.append("<table><thead><tr>")
        for col in ["比赛名称", "状态", "类别", "奖金", "队伍数", "结束时间", "正文字数", "官网", "正文"]:
            parts.append("<th>%s</th>" % col)
        parts.append("</tr></thead><tbody>")
        for row in items:
            name = html.escape(row["比赛名称"])
            link = html.escape(row["链接"])
            name_cell = '<a href="%s" target="_blank">%s</a>' % (link, name) if link else name
            official = '<a href="%s" target="_blank">打开</a>' % link if link else ""
            article = row["正文文件"]
            article_path = "../" + article.replace("/", "/").replace("\\", "/")
            article_cell = (
                '<a href="%s" target="_blank">正文</a>' % html.escape(article_path)
                if article else ""
            )
            cells = [
                name_cell,
                html.escape(row["状态"]),
                html.escape(row["类别"]),
                html.escape(row["奖金"]),
                html.escape(row["队伍数"]),
                html.escape(row["结束时间"]),
                html.escape(row["正文字数"]),
                official,
                article_cell,
            ]
            parts.append("<tr>" + "".join("<td>%s</td>" % c for c in cells) + "</tr>")
        parts.append("</tbody></table>")
    parts.append("</body></html>")
    path = os.path.join(OUTPUT, "比赛总索引.html")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(parts))
    return path


def write_summary(rows):
    by_platform = {}
    for row in rows:
        by_platform[row["平台"]] = by_platform.get(row["平台"], 0) + 1
    summary = {"total": len(rows), "by_platform": by_platform}
    path = os.path.join(OUTPUT, "汇总.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
    return path


def main():
    os.makedirs(OUTPUT, exist_ok=True)
    all_rows = []
    for cfg in PLATFORMS:
        rows = read_platform(cfg)
        print("读取 %s：%d 场" % (cfg["name"], len(rows)))
        all_rows.extend(rows)
    csv_path = write_csv(all_rows)
    html_path = write_html(all_rows)
    json_path = write_summary(all_rows)
    print("全部 %d 场" % len(all_rows))
    print("生成：%s" % csv_path)
    print("生成：%s" % html_path)
    print("生成：%s" % json_path)


if __name__ == "__main__":
    main()
