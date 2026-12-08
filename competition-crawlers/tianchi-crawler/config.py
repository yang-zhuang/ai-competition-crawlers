"""天池爬虫配置：接口地址、输出路径、请求参数集中在这里。

改接口或改输出位置时只动这个文件，其他模块不写死路径。
"""

import os

# 本文件所在目录 = 项目根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------- 输出路径 ----------
DATA_DIR = os.path.join(BASE_DIR, "data")
DETAIL_DIR = os.path.join(DATA_DIR, "details")
FORUM_DIR = os.path.join(DATA_DIR, "论坛")
LIST_JSON = os.path.join(DATA_DIR, "competitions.json")
LIST_CSV = os.path.join(DATA_DIR, "competitions.csv")
SUMMARY_JSON = os.path.join(DATA_DIR, "summary.json")
PROGRESS_FILE = os.path.join(DATA_DIR, "progress.json")

# ---------- 天池公开接口 ----------
# 列表接口：分页返回竞赛元数据，无需登录
BASE_URL = "https://tianchi.aliyun.com"
LIST_API = BASE_URL + "/v3/proxy/competition/api/race/page"
# 详情接口：按 raceId 返回赛题说明(information)与赛制(introduction)正文，无需登录
DETAIL_API = BASE_URL + "/v3/proxy/competition/api/race/getDetail"
# 论坛：列表和详情都是公开接口，无需登录
FORUM_LIST_API = BASE_URL + "/v3/proxy/forum/api/forum/post/list"
# 注意这个接口没有 /v3/proxy 前缀，实测只有这个路径返回正文
FORUM_POST_API = BASE_URL + "/forum/api/forum/post/details"
# 详情页网址：仅用于生成结果里的 url 字段，不请求它
# 天池列表页 JS 里实际用的就是这个地址（系列赛 container 用 referUrl）
DETAIL_PAGE = BASE_URL + "/competition/entrance/{race_id}"

# visualTab 中文对照，取自天池列表页 JS 的 switch 分支
TAB_NAMES = {
    "1": "AI大模型赛",
    "2": "数据算法赛",
    "3": "工程开发赛",
    "4": "日常学习赛",
    "0": "其他",
}

# ---------- 请求头 ----------
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Referer": BASE_URL + "/competition/index.html",
}

# ---------- 默认请求参数 ----------
DEFAULT_DELAY = 0.5   # 两次请求之间的间隔秒数，别调太小
DEFAULT_TIMEOUT = 20  # 单次请求超时秒数
DEFAULT_RETRIES = 3   # 失败重试次数
