# 中科息壤（CCF-BDCI）赛事爬虫

抓中科息壤 `xir.cn` 上的 CCF 大数据与计算智能大赛（CCF BDCI）赛事列表和赛题正文，纯标准库零依赖。

跟天池、Kaggle、DataFountain、讯飞是**五个独立项目**，互不影响。

## 背景

CCF BDCI 从 2013 年办起，2026 年（第十四届）起报名平台统一迁到**中科息壤**（`xir.cn`）。旧域名 `bdci.cc` 已废弃。本爬虫抓的就是中科息壤平台上的赛事。

## 数据从哪来

列表和详情都是 JSON 接口，无需登录：

- 列表：`https://www.xir.cn/competitionApi/api/competitions/home-page/ended`（已结束）
  - 另抓 `home-page/in-progress`（进行中），两个端点合并
  - 一次返回全部（约 42 场），无需翻页
- 详情：`https://www.xir.cn/competitionApi/api/competitions/<cmptId>`
  - `cmptDescription` = 赛题说明（Markdown，长的上万字）
  - `cmptDataDescription` = 数据/获奖说明
  - `cmptFaq` = 常见问题

接口是从网页的 qiankun 微应用 JS bundle 里挖出来的（`/competitionApi/assets/index-DeAwandK.js`）。网站改版后可能失效——届时改 `config.py` 里的接口地址即可。

**重要**：本机环境有 `HTTP_PROXY=127.0.0.1:55748`（那是给 Kaggle 用的），国内站走它会被挡。`crawler.py` 用 `ProxyHandler({})` 构造空代理 opener 强制直连，别改成默认 opener。

## 你想做的事 → 跑这个

| 想做的事 | 命令 |
|---|---|
| **抓全站约 42 场 + 赛题正文** | `sh scripts/抓全部比赛.sh` |
| 只要清单，不要正文，最快 | `sh scripts/抓列表.sh` |

两个脚本都不需要装包、不需要登录。中断了直接重跑，抓过的自动跳过。

## 抓下来的是什么

文件都在 `data/`：

| 文件 | 内容 |
|---|---|
| `data/competitions.csv` | 比赛清单：编号、名称、奖金、报名数、提交数、时间、主办方、字数、链接 |
| `data/competitions.json` | 同样清单，带接口原始字段 |
| `data/赛事正文/<编号>.md` | 每场一个可读文件：赛题说明 + 数据说明 + 常见问题全文 |
| `data/details/<编号>.json` | 接口原始详情，程序用的 |
| `data/赛事索引.html` | 可点击索引：比赛名链官网，正文链本地 md |
| `data/progress.json` / `data/summary.json` | 抓取进度 / 汇总统计 |

## 断点续传与去重

- **以文件为准**：已抓过的判断依据是 `data/details/` 里的实际文件，即使 `progress.json` 删了也能续
- **原子写入**：详情先写 `.tmp` 再替换，中途 Ctrl+C 不会留半截坏文件
- **去重**：列表按 `cmptId`、详情按 `cmptId`、导出再兜底
- **随机抖动**：间隔在 0.3~0.7 秒间随机（改 `config.py` 的 `JITTER_*`）
- **429 退避**：遇限流按 30/60/120 秒递增等待

想强制全部重抓：`python main.py --mode detail --force`。

## 实测

2026-12-07 全量：列表 42 场（已结束 42 + 进行中 0），详情 42/42、正文 md 42/42、HTML 42 个链接全有效，0 失败、0 重复、0 残留 tmp。赛题说明 1584~13390 字（平均 4264），0 空说明。

抓到的包括华为 openJiuwen 三道 Agent 赛题（职场生存、科研论文生成、金融分析报告）、百度 DuMate Skills 优化大赛等 2026 年主打赛题。
