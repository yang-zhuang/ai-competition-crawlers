# 中科息壤（CCF-BDCI 官方平台）爬虫配置：改接口/路径只动这里
import os

BASE_URL = "https://www.xir.cn"
# 接口前缀：微应用 qiankun 架构，赛事接口在 /competitionApi/api 下
API = BASE_URL + "/competitionApi/api"
# 列表：一次返回全部赛事（约42场，CCF-BDCI 每年一个大赛下多个赛题），无需分页
LIST_API = API + "/competitions/home-page/ended"
# 进行中列表（当前可能为空）
LIST_ACTIVE_API = API + "/competitions/home-page/in-progress"
# 详情：后面拼 cmptId
DETAIL_API = API + "/competitions/"
# 官网详情页：后面拼 cmptId
DETAIL_PAGE = BASE_URL + "/competition/races/BDCI2026"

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
