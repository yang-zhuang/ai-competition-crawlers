# 讯飞 AI 开发者大赛爬虫配置：改接口/路径只动这里
import os

BASE_URL = "https://challenge.xfyun.cn"
# 列表：一次返回全部赛事（约672场），无需分页、无需登录
LIST_API = BASE_URL + "/2020/ai-contest/api/contests/contests-list"
# 详情：后面拼 contest_flag，返回 blocks，正文在 detail_intro_problem / faq_faq_problem
DETAIL_API = BASE_URL + "/2020/ai-contest/api/page-data/"
# 详情页官网地址：后面拼 contest_flag
DETAIL_PAGE = BASE_URL + "/topic/info?type="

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

# 状态中文对照（实测 status 取值：1/2/0）
STATUS_CN = {
    "1": "进行中",
    "2": "已结束",
    "0": "未开始/其他",
}
# 赛事类型中文对照（实测 type_basic_problem 取值）
TYPE_CN = {
    "algorithem": "AI算法赛",
    "application": "AI应用赛",
    "train": "培训课程",
    "public": "公开赛",
    "school": "校园赛",
    "children": "青少年赛",
    "xinghuo": "星火杯",
}
