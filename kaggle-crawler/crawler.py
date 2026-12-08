"""Kaggle 抓取核心：列表 + 详情，零依赖（仅标准库）。

设计要点：
  - Bearer token 从 kaggle.json 读，不写死在代码里
  - 走 config.PROXY 代理 + 完整浏览器 UA（Kaggle 对简单 UA 会挡）
  - 列表按 ref 去重、详情按 slug 去重
  - 详情原子写入（先写 .tmp 再替换），断点续传以实际文件为准
"""

import json
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request

import config


def sleep_jitter(delay):
    """带随机抖动的等待，避免固定间隔形成机器指纹。"""
    if delay <= 0:
        return
    actual = delay * random.uniform(config.JITTER_MIN_RATIO, config.JITTER_MAX_RATIO)
    time.sleep(actual)


def _load_token():
    """从本地凭据文件读 Bearer token。"""
    if not os.path.exists(config.CREDENTIAL_FILE):
        raise FileNotFoundError(
            "找不到凭据文件 %s，请按 README 放置 kaggle.json" % config.CREDENTIAL_FILE)
    with open(config.CREDENTIAL_FILE, encoding="utf-8") as handle:
        data = json.load(handle)
    token = data.get("key") or data.get("token") or ""
    if not token:
        raise ValueError("凭据文件里没有 key/token 字段")
    return token


def _opener():
    """构造走代理的 opener。"""
    handler = urllib.request.ProxyHandler({
        "http": config.PROXY, "https": config.PROXY})
    return urllib.request.build_opener(handler)


def fetch_json(url, params=None, timeout=config.DEFAULT_TIMEOUT,
               retries=config.DEFAULT_RETRIES):
    """带重试的 GET JSON。成功返回解析结果，失败返回 None。"""
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    token = _load_token()
    headers = {
        "User-Agent": config.USER_AGENT,
        "Accept": "application/json",
        "Authorization": "Bearer " + token,
    }
    opener = _opener()
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with opener.open(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", "replace")
            return json.loads(raw)
        except urllib.error.HTTPError as exc:
            last_error = exc
            # 401/403 是凭据问题，重试无意义
            if exc.code in (401, 403):
                print("  [失败] 认证失败 HTTP %s，请检查 kaggle.json 里的 key" % exc.code)
                return None
            # 429 限流：Kaggle 不返回 Retry-After，用递增长退避
            if exc.code == 429:
                wait = config.RATE_LIMIT_BACKOFF[
                    min(attempt - 1, len(config.RATE_LIMIT_BACKOFF) - 1)]
                print("  [限流] HTTP 429，第 %s 次重试，退避 %s 秒" % (attempt, wait))
                if attempt < retries:
                    time.sleep(wait + random.uniform(0, 2))  # 抖动，避免整齐重试
                    continue
        except (urllib.error.URLError, json.JSONDecodeError,
                TimeoutError, OSError) as exc:
            last_error = exc
        if attempt < retries:
            time.sleep(1.5 * attempt + random.uniform(0, 1))
    print("  [失败] %s -> %s" % (url, last_error))
    return None


def slug_from_ref(ref):
    """从完整 URL 或 slug 提取短 slug（详情接口只认这个）。"""
    if not ref:
        return ""
    return str(ref).rstrip("/").split("/")[-1]


def fetch_list(search="", max_pages=0, max_items=0, delay=config.DEFAULT_DELAY):
    """分页抓竞赛列表，按 slug 去重。返回列表字典。

    search: 关键词；为空则抓 Kaggle 默认列表（约 21 场进行中的比赛）
    max_pages: 最多翻几页，0 表示翻到空页为止
    max_items: 最多返回多少条，0 表示不限
    """
    items = []
    seen = set()
    duplicates = 0
    page = 1
    while True:
        if max_pages and page > max_pages:
            print("已达到 --max-pages=%s，停止翻页" % max_pages)
            break
        params = {"page": page}
        if search:
            params["search"] = search
        print("抓取列表第 %s 页 ..." % page)
        result = fetch_json(config.LIST_API, params)
        if result is None:
            break
        if not isinstance(result, list):
            print("  列表返回非数组，停止")
            break
        batch = result
        if not batch:
            print("  第 %s 页为空，停止翻页" % page)
            break
        for item in batch:
            slug = slug_from_ref(item.get("ref") or item.get("url"))
            if not slug or slug in seen:
                duplicates += 1
                continue
            seen.add(slug)
            row = dict(item)
            row["slug"] = slug  # 详情接口用
            items.append(row)
        print("  本页 %s 条，累计 %s 条（去重 %s）" % (len(batch), len(items), duplicates))
        if max_items and len(items) >= max_items:
            items = items[:max_items]
            print("已达到 --max-items=%s，停止" % max_items)
            break
        page += 1
        sleep_jitter(delay)
    return items


def atomic_write_json(path, data):
    """原子写 JSON：先写 .tmp 再 os.replace，防中断写坏文件。"""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def detail_path(slug):
    return os.path.join(config.DETAIL_DIR, "%s.json" % slug)


def load_detail(slug):
    path = detail_path(slug)
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return None


def scan_done_ids():
    """扫描 details 目录，作为断点续传的真正依据（progress.json 丢了也能续）。"""
    result = set()
    if not os.path.isdir(config.DETAIL_DIR):
        return result
    for name in os.listdir(config.DETAIL_DIR):
        if name.endswith(".json"):
            result.add(name[:-5])
    return result


def load_progress():
    path = config.PROGRESS_JSON
    if not os.path.exists(path):
        return {"done": [], "failed": {}}
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return {"done": [], "failed": {}}


def save_progress(progress):
    atomic_write_json(config.PROGRESS_JSON, progress)


def fetch_detail(slug):
    """抓单场详情，失败返回 None。"""
    return fetch_json(config.DETAIL_API + "/" + slug)


def fetch_details(items, force=False, delay=config.DEFAULT_DELAY):
    """批量抓详情：以文件为准续传、按 slug 去重、失败记录到 progress。"""
    os.makedirs(config.DETAIL_DIR, exist_ok=True)
    progress = load_progress()
    done = scan_done_ids()
    # 用实际文件为准，回写 progress（即使 progress.json 丢失也能恢复）
    progress["done"] = sorted(done)
    failed = progress.get("failed", {})

    slugs = []
    seen = set()
    for item in items:
        slug = str(item.get("slug") or slug_from_ref(item.get("ref") or item.get("url")))
        if slug and slug not in seen:
            seen.add(slug)
            slugs.append(slug)

    pending = []
    for slug in slugs:
        if force or slug not in done:
            pending.append(slug)

    print("详情：共 %s 场，已抓 %s 场，待抓 %s 场" % (len(slugs), len(slugs) - len(pending), len(pending)))
    results = {}
    # 已抓的从文件加载进结果（供导出用）
    for slug in slugs:
        if slug in done:
            data = load_detail(slug)
            if data is not None:
                results[slug] = data

    for index, slug in enumerate(pending, 1):
        print("[%s/%s] 抓详情 %s" % (index, len(pending), slug))
        data = fetch_detail(slug)
        if data:
            atomic_write_json(detail_path(slug), data)
            results[slug] = data
            done.add(slug)
            failed.pop(slug, None)
        else:
            failed[slug] = "getDetail 请求失败"
        progress["done"] = sorted(done)
        progress["failed"] = failed
        save_progress(progress)
        if index < len(pending):
            sleep_jitter(delay)
    return results


def ensure_dirs():
    for path in (config.DATA_DIR, config.DETAIL_DIR, config.ARTICLE_DIR):
        os.makedirs(path, exist_ok=True)
