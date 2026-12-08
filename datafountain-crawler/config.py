# DataFountain 爬虫配置：改接口/路径只动这里
import os

BASE_URL = "https://www.datafountain.cn"
LIST_API = BASE_URL + "/api/competitions"          # ?page=N
DETAIL_API = BASE_URL + "/api/competitions/"        # 后面拼比赛 id
PAGE_SIZE = 10

# 完整浏览器 UA：简单 UA 会被挡
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
              "AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/120.0 Safari/537.36")

# 请求间隔与重试
DEFAULT_DELAY = 0.5
DEFAULT_TIMEOUT = 25
DEFAULT_RETRIES = 3

# 反爬：随机抖动（实际间隔 = delay * uniform(0.6, 1.4)）
JITTER_MIN_RATIO = 0.6
JITTER_MAX_RATIO = 1.4
# 429 长退避（后端不返回 Retry-After，只能固定递增）
RATE_LIMIT_BACKOFF = [30, 60, 120]

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
LIST_JSON = os.path.join(DATA_DIR, "competitions.json")
CSV_PATH = os.path.join(DATA_DIR, "competitions.csv")
SUMMARY_JSON = os.path.join(DATA_DIR, "summary.json")
PROGRESS_JSON = os.path.join(DATA_DIR, "progress.json")
DETAIL_DIR = os.path.join(DATA_DIR, "details")
ARTICLE_DIR = os.path.join(DATA_DIR, "赛事正文")
HTML_INDEX = os.path.join(DATA_DIR, "赛事索引.html")

# 状态中文对照（实测 state 取值）
STATE_CN = {
    "IN_PROGRESS": "进行中",
    "IN_SERVICE": "进行中",
    "NOT_STARTED": "未开始",
    "FINISHED": "已结束",
    "OUT_SERVICE": "已下线",
    "REJECT": "已拒绝",
}
