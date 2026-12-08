# 百度 AI Studio（飞桨星河社区）赛事爬虫

抓 `aistudio.baidu.com` 上的 AI 竞赛列表和赛题正文，纯标准库零依赖。

跟天池、Kaggle、DataFountain、讯飞、中科息壤是**六个独立项目**，互不影响。

## 数据从哪来

接口是网页自己的 XHR，用 Playwright 监听页面网络挖出来的，无需登录（公开赛事）：

- 列表（GET）：`https://aistudio.baidu.com/studio/match/search`
  - 参数 `p=&pageSize=50&matchType=0&matchStatus=0&orderBy=0`
  - `matchStatus=0` = 全部约 640 场（分 13 页）；`matchStatus=1` = 进行中 35 场
  - 数据在 `result.data[]`，分页在 `result.totalCount/totalPage`
- 详情（POST）：`https://aistudio.baidu.com/studio/match/detail`
  - body `matchId=<id>&signupCode=0`
  - 正文在 `result.matchContent[]`，每个板块含 `tabName`（如"比赛介绍"）和 `md`（完整 Markdown）

接口改动后改 `config.py` 里的地址即可。

## 两个必须注意的坑（实测）

1. **必须带 `x-requested-with: XMLHttpRequest` 请求头**，否则服务器把请求挂起到超时。已在 `config.py` 的 `EXTRA_HEADERS` 里写死。
2. **必须直连，不走代理**：本机 `HTTP_PROXY=127.0.0.1:55748`（给 Kaggle 用的），POST 详情走它会超时。`crawler.py` 用 `ProxyHandler({})` 构造空代理 opener 强制直连，别改回默认 opener。GET 搜索代理/直连都行，但统一走直连最简单。

## 你想做的事 → 跑这个

| 想做的事 | 命令 |
|---|---|
| 先抓前 20 场试水 | `sh scripts/先试20场.sh` |
| **抓全站约 640 场 + 赛题正文** | `sh scripts/抓全部比赛.sh` |
| 只要清单，不要正文，最快 | `sh scripts/抓列表.sh` |

三个脚本都不需要装包、不需要登录。中断了直接重跑，抓过的自动跳过。

## 抓下来的是什么

文件都在 `data/`：

| 文件 | 内容 |
|---|---|
| `data/competitions.csv` | 比赛清单：编号、名称、状态、类型码、标签、奖池、报名人数、时间、字数、链接 |
| `data/competitions.json` | 同样清单，带接口原始字段 |
| `data/赛事正文/<编号>.md` | 每场一个可读文件：赛题介绍等各板块完整 Markdown |
| `data/details/<编号>.json` | 接口原始详情，程序用的 |
| `data/赛事索引.html` | 可点击索引：比赛名链官网，正文链本地 md |
| `data/progress.json` / `data/summary.json` | 抓取进度 / 汇总统计 |

## 断点续传与去重

- **以文件为准**：已抓过的判断依据是 `data/details/` 里的实际文件，即使 `progress.json` 删了也能续
- **原子写入**：详情先写 `.tmp` 再替换，中途 Ctrl+C 不会留半截坏文件
- **去重三处**：列表按 id、详情入队按 id、导出再兜底
- **随机抖动**：间隔在 0.3~0.7 秒间随机（改 `config.py` 的 `JITTER_*`）
- **429 退避**：遇限流按 30/60/120 秒递增等待

想强制全部重抓：`python main.py --mode detail --force`。

## 实测

2026-12-07 全量实测：列表 640 场（13 页），详情 640/640、正文 md 640/640、HTML 640 个链接全有效，0 失败、0 重复、0 残留 tmp。正文 1~138766 字（平均 8273），0 空正文。状态分布：已结束 605 / 报名中 34 / 报名截止 1。详见 `data/summary.json`。

注：全量跑时有 2 场（id 62、161）因偶发网络超时失败，单独重抓即成功——接口本身正常，是网络抖动。重跑脚本会自动补抓这类失败场次。

注：赛事页包含飞桨大赛、飞桨学习赛、新人练习赛、千言数据集评测、文心智能体大赛等分类，正文按原网页板块（比赛介绍/数据说明/评测规则等）分别导出。
