# DataFountain 竞赛爬虫

抓 DataFountain（datafountain.cn）竞赛列表和赛题正文，纯标准库零依赖，系统有 `python` 就能跑。

跟天池（`D:/Code/tianchi-crawler`）、Kaggle（`D:/Code/kaggle-crawler`）是**三个独立项目**，互不影响。

## 数据从哪来

DataFountain 的列表和详情都是 JSON 接口，无需登录：

- 列表：`https://www.datafountain.cn/api/competitions?page=N`（每页 10 条，共约 37 页）
- 详情：`https://www.datafountain.cn/api/competitions/<比赛id>`
  - `cmptDescription` = 赛题说明（Markdown，长的几万字）
  - `cmptDataDescription` = 数据说明
  - `cmptFaq` = 常见问题

接口是从网页加载的 JS 包里挖出来的。这是网站私有接口，改版后可能失效——届时改 `config.py` 里两个地址即可。

## 你想做的事 → 跑这个

| 想做的事 | 命令 |
|---|---|
| 先抓前 2 页 20 场试水 | `sh scripts/先试20场.sh` |
| **抓全站约 370 场 + 赛题正文** | `sh scripts/抓全部比赛.sh` |
| 只要清单，不要正文，最快 | `sh scripts/抓列表.sh` |

三个脚本都不需要装包、不需要登录、不需要代理。中断了直接重跑，抓过的自动跳过。

## 抓下来的是什么

文件都在 `data/`：

| 文件 | 内容 |
|---|---|
| `data/competitions.csv` | 比赛清单，Excel 双击打开：编号、名称、状态、类别、奖金、队伍数、时间、主办方、标签、正文字数、链接 |
| `data/competitions.json` | 同样的清单，带接口原始字段 |
| `data/赛事正文/<编号>.md` | 每场一个可读文件：赛题说明 + 数据说明 + 常见问题全文 |
| `data/details/<编号>.json` | 接口原始详情，程序用的，普通查看不用管 |
| `data/赛事索引.html` | 可点击索引：比赛名链官网，正文链本地 md |
| `data/progress.json` / `data/summary.json` | 抓取进度 / 汇总统计 |

## 断点续传与去重

- **以文件为准**：已抓过的判断依据是 `data/details/` 里的实际文件，即使 `progress.json` 删了也能续
- **原子写入**：详情先写 `.tmp` 再替换，中途 Ctrl+C 不会留半截坏文件
- **去重三处**：列表翻页按 id、详情入队按 id、导出时再兜底
- **随机抖动**：间隔不是死板 0.5 秒，而是在 0.3~0.7 秒间随机（改 `config.py` 的 `JITTER_*`）
- **429 退避**：遇限流按 30/60/120 秒递增等待（改 `config.py` 的 `RATE_LIMIT_BACKOFF`）

想强制全部重抓：`python main.py --mode detail --force`。

## 实测

2026-12-07：全站列表 370 场（37 页），详情 370 场全部成功、失败 0；370 个正文 md 与详情一一对应，HTML 370 个本地链接全部有效，无残留临时文件，断点续传重跑 0 重复请求。CSV 状态/类别为中文（进行中 72、已下线 298）。

注意：奖金字段不全是纯数字（有"15.5万港元"这类），汇总统计只累加能解析的数值；CSV 里保留原始字符串。
