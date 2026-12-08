# AI比赛

六个竞赛平台爬虫的汇总入口。每个平台一个独立子项目，各自能单独抓取；本目录的 `aggregate.py` 把六个平台的结果合并成一张总表和一个可点击的总索引页。

## 目录结构

```
AI比赛/
├── README.md                 本说明
├── aggregate.py              汇总脚本：读取 competition-crawlers/ 的 data/，生成 aggregated-data/
├── competition-crawlers/     数据源：六个平台爬虫（输入）
│   ├── tianchi-crawler/      天池大赛
│   ├── kaggle-crawler/       Kaggle
│   ├── datafountain-crawler/ DataFountain
│   ├── xfyun-crawler/        讯飞 AI 开发者大赛
│   ├── xir-crawler/          中科息壤（CCF BDCI）
│   └── aistudio-crawler/     百度 AI Studio
└── aggregated-data/          汇总产物（输出）
    ├── 全部比赛.csv          统一字段总表（六平台合一）
    ├── 比赛总索引.html       可点击索引（官网外链 + 本地正文）
    └── 汇总.json             各平台场次数
```

根目录是总控，两个子目录分别是输入（爬虫）和输出（汇总结果）。六个子项目是从 `D:\Code\` 顶层**复制**进来的副本，原件仍在原处。子项目内部不依赖绝对路径，副本可独立运行。

## 六个平台一览

| 平台 | 子项目 | 场次数 | 列表/详情接口要点 |
|---|---|---|---|
| 天池 | `tianchi-crawler` | 100（前10页） | 天池公开 JSON 接口；`isSeries=1` 系列赛跳过；正文在详情接口 |
| Kaggle | `kaggle-crawler` | 180 | 网页版翻页拿全站列表，API 补详情；登录态存 `state.json` |
| DataFountain | `datafountain-crawler` | 370 | 公开 JSON 接口，一次分页到底；奖金含非数字字符串需容错 |
| 讯飞 | `xfyun-crawler` | 672 | `contests-list` 一次返回全部；正文在 `page-data/<flag>` |
| 中科息壤 | `xir-crawler` | 42 | CCF BDCI 官方新平台（旧 bdci.cc 已废弃）；必须绕代理直连 |
| 百度 AI Studio | `aistudio-crawler` | 640 | 浏览器监听挖出的接口；须带 `x-requested-with` 头且直连 |

合计 **2004 场**（天池按前10页计）。

> 总表 2004 行，但总索引页只有 1983 个本地正文链接——差的 21 场全是天池的系列赛容器（`isSeries=1`，源站本身没有独立正文），属数据本身如此，不是汇总漏抓。这 21 行在总表里仍在，只是"正文文件"列为空。

## 怎么用

### 1. 重新抓取单个平台

进到对应子项目目录，看各自的 README。每个项目都有 `scripts/` 目录，里面是可以直接双击/执行的 `.sh` 脚本。例：

```
D:\Code\AI比赛\xfyun-crawler\scripts\抓全部比赛.sh
```

各项目通用命令形式（在项目根目录执行）：

```
python main.py --mode all
```

### 2. 重新汇总（抓完数据后）

在 `AI比赛\` 根目录执行：

```
python aggregate.py
```

会读 competition-crawlers/ 下六个子项目的 data/competitions.csv，覆盖生成 aggregated-data/ 下三个文件。零依赖，只用标准库。

也可以用脚本：

```
sh scripts/汇总全部平台.sh
```

## 汇总总表字段

`aggregated-data/全部比赛.csv` 统一为 12 列：

| 列 | 说明 |
|---|---|
| 平台 | 天池 / Kaggle / DataFountain / 讯飞 / 中科息壤 / 百度AI Studio |
| 比赛名称 | 原标题 |
| 状态 | 原平台状态，各平台口径不同，没有的留空 |
| 类别 | 原平台类别/类型 |
| 奖金 | 原样保留（各平台格式不同，不做金额相加） |
| 队伍数 | 报名队伍/报名人数，取各平台最接近的字段 |
| 开始时间 / 结束时间 | 各平台对应时间字段 |
| 主办方 | 有则填，没有留空 |
| 正文字数 | 各平台抓取正文的字数 |
| 链接 | 赛事官网 URL |
| 正文文件 | 指向本目录内副本的本地 Markdown 路径 |

## 抓取实现共用约定

六个子项目都遵循同一套做法：纯标准库零依赖、随机抖动 + 429 长退避、原子写入、以文件为准的断点续传、列表/详情/导出三层去重。各项目 README 有接口细节和踩坑记录。

注意：国内四个平台（讯飞、DataFountain、中科息壤、AI Studio）必须**绕过本机给 Kaggle 用的代理**直连，否则会被挡；Kaggle 反过来需要走代理。
