# 百度 AI Studio（飞桨星河社区）爬虫配置：改接口/路径只动这里
import os

BASE_URL = "https://aistudio.baidu.com"
# 列表（GET）：/studio/match/search?p=&pageSize=&matchType=0&matchStatus=0&orderBy=0
LIST_API = BASE_URL + "/studio/match/search"
# 详情（POST）：body matchId=<id>&signupCode=0，正文在 result.matchContent[].md
DETAIL_API = BASE_URL + "/studio/match/detail"
# 官网详情页：后面拼 matchId
DETAIL_PAGE = BASE_URL + "/aistudio/competition/detail/"

PAGE_SIZE = 50   # 实测 pageSize 可大于10
# matchStatus: 0=全部(640场) 1=进行中(35场) 2=已结束(接口返回空)
MATCH_STATUS = 0

# 完整浏览器 UA + 必需的请求头
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
              "AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/120.0 Safari/537.36")
# 关键：缺 x-requested-with 服务器会把请求挂起到超时
EXTRA_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Referer": BASE_URL + "/aistudio/competition",
    "x-requested-with": "XMLHttpRequest",
    "x-studio-token": "",
    "ai-studio-lc": "zh_CN",
    "lang": "zh",
}

# 请求间隔与重试
DEFAULT_DELAY = 0.5
DEFAULT_TIMEOUT = 25
DEFAULT_RETRIES = 3

# 反爬：随机抖动（实际间隔 = delay * uniform(0.6, 1.4)）
JITTER_MIN_RATIO = 0.6
JITTER_MAX_RATIO = 1.4
RATE_LIMIT_BACKOFF = [30, 60, 120]

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
LIST_JSON = os.path.join(DATA_DIR, "competitions.json")
CSV_PATH = os.path.join(DATA_DIR, "competitions.csv")
SUMMARY_JSON = os.path.join(DATA_DIR, "summary.json")
PROGRESS_JSON = os.path.join(DATA_DIR, "progress.json")
DETAIL_DIR = os.path.join(DATA_DIR, "details")
ARTICLE_DIR = os.path.join(DATA_DIR, "赛事正文")
HTML_INDEX = os.path.join(DATA_DIR, "赛事索引.html")
