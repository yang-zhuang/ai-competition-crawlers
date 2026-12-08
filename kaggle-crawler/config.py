# Kaggle 爬虫配置：改接口/代理/路径只动这里
import os

BASE_URL = "https://www.kaggle.com/api/v1"
LIST_API = BASE_URL + "/competitions/list"
DETAIL_API = BASE_URL + "/competitions/get"  # 后面拼短 slug，不是完整 URL

# 凭据与网络：token 从本地凭据文件读，不硬编码在代码里
CREDENTIAL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kaggle.json")
PROXY = "http://127.0.0.1:7897"  # 本机访问 Kaggle 必须走这个代理

# 完整浏览器 UA：Kaggle 对简单 UA 会返回 404/验证码
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
              "AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/120.0 Safari/537.36")

DEFAULT_DELAY = 0.5
DEFAULT_TIMEOUT = 25
DEFAULT_RETRIES = 3
PAGE_SIZE = 20  # Kaggle list 接口每页固定 20 条

# 反爬防护：固定间隔改成随机抖动，避免形成机器指纹
# 实际等待 = delay * uniform(JITTER_MIN_RATIO, JITTER_MAX_RATIO)
JITTER_MIN_RATIO = 0.6
JITTER_MAX_RATIO = 1.4

# 429 限流退避（秒）。Kaggle 响应头不返回 Retry-After，只能固定长退避；
# 列表逐次取 30/60/120，超出重试次数则放弃。
RATE_LIMIT_BACKOFF = [30, 60, 120]

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
LIST_JSON = os.path.join(DATA_DIR, "competitions.json")
CSV_PATH = os.path.join(DATA_DIR, "competitions.csv")
SUMMARY_JSON = os.path.join(DATA_DIR, "summary.json")
PROGRESS_JSON = os.path.join(DATA_DIR, "progress.json")
DETAIL_DIR = os.path.join(DATA_DIR, "details")
ARTICLE_DIR = os.path.join(DATA_DIR, "赛事正文")
HTML_INDEX = os.path.join(DATA_DIR, "赛事索引.html")

# Kaggle 类别中文对照（实测取值）
CATEGORY_CN = {
    "Getting Started": "入门赛",
    "Playground": "练习赛",
    "Featured": "精选赛",
    "Research": "研究赛",
    "Recruitment": "招聘赛",
    "Masters": "大师赛",
    # 网页模式卡片上的细分类别
    "Code Competition": "代码赛",
    "Hackathon": "黑客松",
    "Simulation Competition": "模拟赛",
    "Analytics": "分析赛",
}
