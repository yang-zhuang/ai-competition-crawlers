# 讯飞 AI 开发者大赛爬虫

抓讯飞 AI 开发者大赛（challenge.xfyun.cn）赛事列表和赛题正文，纯标准库零依赖，系统有 `python` 就能跑。

跟天池（`D:/Code/tianchi-crawler`）、Kaggle（`D:/Code/kaggle-crawler`）、DataFountain（`D:/Code/datafountain-crawler`）是**四个独立项目**，互不影响。

## 数据从哪来

讯飞的列表和详情都是 JSON 接口，无需登录、无需代理：

- 列表：`https://challenge.xfyun.cn/2020/ai-contest/api/contests/contests-list`
  - **一次返回全部约 672 场**，不需要翻页（这点跟天池/Kaggle/DataFountain 都不一样）
- 详情：`https://challenge.xfyun.cn/2020/ai-contest/api/page-data/<赛事标识>`
  - 返回 `data.blocks[]`，正文在 `detail_intro_problem`，常见问题在 `faq_faq_problem`

接口是从网页加载的 JS 包里挖出来的（列表在 `index.js`，详情在 `info.js`）。这是网站私有接口，改版后可能失效——届时改 `config.py` 里两个地址即可。

## 你想做的事 → 跑这个

| 想做的事 | 命令 |
|---|---|
| 先抓前 20 场试水 | `sh scripts/先试20场.sh` |
| **抓全站约 672 场 + 赛题正文** | `sh scripts/抓全部比赛.sh` |
| 只要清单，不要正文，最快 | `sh scripts/抓列表.sh` |

三个脚本都不需要装包、不需要登录、不需要代理。中断了直接重跑，抓过的自动跳过。

## 抓下来的是什么

文件都在 `data/`：

| 文件 | 内容 |
|---|---|
| `data/competitions.csv` | 比赛清单，Excel 双击打开：标识、名称、状态、类别、行业、奖金、队伍数、主办方、时间、正文字数、链接 |
| `data/competitions.json` | 同样的清单，带接口原始字段 |
| `data/赛事正文/<标识>.md` | 每场一个可读文件：赛题详情全文 + 常见问题 |
| `data/details/<标识>.json` | 接口原始详情解析结果，程序用的 |
| `data/赛事索引.html` | 可点击索引：比赛名链官网，正文链本地 md |
| `data/progress.json` / `data/summary.json` | 抓取进度 / 汇总统计 |

## 断点续传与去重

- **以文件为准**：已抓过的判断依据是 `data/details/` 里的实际文件，即使 `progress.json` 删了也能续
- **原子写入**：详情先写 `.tmp` 再替换，中途 Ctrl+C 不会留半截坏文件
- **去重三处**：列表按 `contest_flag`、详情入队按 `contest_flag`、导出时再兜底
- **随机抖动**：间隔不是死板 0.5 秒，而是在 0.3~0.7 秒间随机（改 `config.py` 的 `JITTER_*`）
- **429 退避**：遇限流按 30/60/120 秒递增等待（改 `config.py` 的 `RATE_LIMIT_BACKOFF`）

想强制全部重抓：`python main.py --mode detail --force`。

## 中文对照

- 状态（`status`）：1=进行中、2=已结束、0=未开始/其他
- 类别（`type_basic_problem`）：algorithem=AI算法赛、application=AI应用赛、train=培训课程、public=公开赛、school=校园赛、children=青少年赛、xinghuo=星火杯

对照表在 `config.py`，网站新增取值时补进去即可。

## 实测

2026-12-07 全量实测：列表一次拿到 672 场，详情 672/672、正文 md 672/672、HTML 672 个链接全有效，0 失败、0 重复、0 残留 tmp、断点续传重跑 0 重复请求。正文字数 0~16567（平均 2734），类别分布：AI算法赛 387 / AI应用赛 252 / 培训课程 20 / 公开赛 5 / 校园赛 4 / 青少年赛 3 / 星火杯 1；状态：进行中 651 / 已结束 20 / 未开始其他 1。详见 `data/summary.json`。

两个已知数据坑（已处理，不是 bug）：
- **9 个赛事标识带斜杠**（如 `detail/alzheimer`），直接当文件名会生成子目录导致导出崩溃。代码用 `safe_name()` 把 `/` 等换成 `_`，正文文件如 `detail_alzheimer.md`。
- **4 场详情接口返回"参数不正确"**（nbu-agent-2026 等，赛事详情页未配置），用列表里的赛题摘要兜底正文；其中 `edu-2025` 连摘要也是空，是源站本身没内容。

注意：奖金字段是接口的原始值（多为等级/数字，如 `1`、`10`），不是标准金额，CSV 里原样保留，汇总不做金额相加。
