"""百度 AI Studio（飞桨星河社区）抓取核心：列表 + 详情，零依赖（仅标准库）。

接口（2026-12-07 实测，用 Playwright 监听页面 XHR 挖出）：
  - 列表 GET  /studio/match/search?p=&pageSize=&matchType=0&matchStatus=0&orderBy=0
    → result.data[]，result.totalCount/totalPage 给分页；matchStatus=0 全部约640场
  - 详情 POST /studio/match/detail  body=matchId=<id>&signupCode=0
    → result.matchContent[] = [{tabName, tabKey, md}]，md 是完整赛题 Markdown

重要（实测）：
  1. 必须带 x-requested-with: XMLHttpRequest，否则服务器挂起请求到超时。
  2. 本机 HTTP_PROXY=127.0.0.1:55748，POST 详情走代理会超时；用 ProxyHandler({}) 强制直连。
  3. GET 搜索代理/直连都行，但统一直连最简单。

设计要点（与前五个平台爬虫一致）：
  - 列表按 id 去重、详情按 id 去重
  - 详情原子写入（先写 .tmp 再替换），断点续传以实际文件为准
  - 随机抖动 + 429 长退避，降低风控风险
"""

import json
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request

import config

# 空代理 opener：绕过 HTTP_PROXY 环境变量，直连（POST 详情走代理会超时）
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def sleep_jitter(delay):
    if delay <= 0:
        return
    time.sleep(delay * random.uniform(config.JITTER_MIN_RATIO, config.JITTER_MAX_RATIO))


def _headers():
    h = {"User-Agent": config.USER_AGENT}
    h.update(config.EXTRA_HEADERS)
    return h


def fetch_json(url, params=None, data=None, timeout=config.DEFAULT_TIMEOUT,
               retries=config.DEFAULT_RETRIES):
    """带重试的 GET/POST JSON（直连）。成功返回解析结果，失败返回 None。"""
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    post_data = None
    if data is not None:
        post_data = urllib.parse.urlencode(data).encode("utf-8")
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, data=post_data, headers=_headers(), method="POST" if post_data else "GET")
            with _OPENER.open(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", "replace")
            return json.loads(raw)
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code in (401, 403):
                print("  [失败] 认证/权限问题 HTTP %s" % exc.code)
                return None
            if exc.code == 429:
                wait = config.RATE_LIMIT_BACKOFF[
                    min(attempt - 1, len(config.RATE_LIMIT_BACKOFF) - 1)]
                print("  [限流] HTTP 429，第 %s 次重试，退避 %s 秒" % (attempt, wait))
                if attempt < retries:
                    time.sleep(wait + random.uniform(0, 2))
                    continue
        except (urllib.error.URLError, json.JSONDecodeError,
                TimeoutError, OSError) as exc:
            last_error = exc
        if attempt < retries:
            time.sleep(1.5 * attempt + random.uniform(0, 1))
    print("  [失败] %s -> %s" % (url, last_error))
    return None


def fetch_list(max_pages=0, max_items=0, delay=config.DEFAULT_DELAY):
    """分页抓赛事列表，按 id 去重。max_pages=0 表示抓到 totalPage 为止。"""
    items = []
    seen = set()
    duplicates = 0
    page = 1
    total_page = None
    while True:
        if max_pages and page > max_pages:
            print("已达到 --max-pages=%s，停止翻页" % max_pages)
            break
        print("抓取列表第 %s 页 ..." % page)
        params = {"p": page, "pageSize": config.PAGE_SIZE,
                  "matchType": 0, "matchStatus": config.MATCH_STATUS, "orderBy": 0}
        result = fetch_json(config.LIST_API, params=params)
        if not result or result.get("errorCode") != 0:
            print("  列表请求失败，停止")
            break
        res = result.get("result") or {}
        batch = res.get("data") or []
        total_page = res.get("totalPage")
        total_count = res.get("totalCount")
        if not batch:
            print("  第 %s 页为空，停止翻页" % page)
            break
        for item in batch:
            mid = str(item.get("id") or "")
            if not mid or mid in seen:
                duplicates += 1
                continue
            seen.add(mid)
            row = dict(item)
            row["id"] = mid
            row["url"] = config.DETAIL_PAGE + mid
            items.append(row)
        print("  本页 %s 条，累计 %s 条（去重 %s，totalCount=%s totalPage=%s）"
              % (len(batch), len(items), duplicates, total_count, total_page))
        if max_items and len(items) >= max_items:
            items = items[:max_items]
            print("已达到 --max-items=%s，停止" % max_items)
            break
        if total_page and page >= total_page:
            print("已到最后一页 %s/%s" % (page, total_page))
            break
        page += 1
        sleep_jitter(delay)
    return items


def atomic_write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def detail_path(mid):
    return os.path.join(config.DETAIL_DIR, "%s.json" % mid)


def load_detail(mid):
    path = detail_path(mid)
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return None


def scan_done_ids():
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


def fetch_detail(mid):
    """抓单场详情（POST），失败返回 None。"""
    result = fetch_json(config.DETAIL_API, data={"matchId": mid, "signupCode": 0})
    if not result or result.get("errorCode") != 0 or not result.get("result"):
        return None
    return result["result"]


def fetch_details(items, force=False, delay=config.DEFAULT_DELAY):
    os.makedirs(config.DETAIL_DIR, exist_ok=True)
    progress = load_progress()
    done = scan_done_ids()
    progress["done"] = sorted(done)
    failed = progress.get("failed", {})

    ids = []
    seen = set()
    for item in items:
        mid = str(item.get("id") or "")
        if mid and mid not in seen:
            seen.add(mid)
            ids.append(mid)

    pending = [m for m in ids if force or m not in done]
    print("详情：共 %s 场，已抓 %s 场，待抓 %s 场"
          % (len(ids), len(ids) - len(pending), len(pending)))
    results = {}
    for mid in ids:
        if mid in done:
            data = load_detail(mid)
            if data is not None:
                results[mid] = data

    for index, mid in enumerate(pending, 1):
        print("[%s/%s] 抓详情 matchId=%s" % (index, len(pending), mid))
        data = fetch_detail(mid)
        if data:
            atomic_write_json(detail_path(mid), data)
            results[mid] = data
            done.add(mid)
            failed.pop(mid, None)
        else:
            failed[mid] = "详情请求失败"
        progress["done"] = sorted(done)
        progress["failed"] = failed
        save_progress(progress)
        if index < len(pending):
            sleep_jitter(delay)
    return results


def ensure_dirs():
    for path in (config.DATA_DIR, config.DETAIL_DIR, config.ARTICLE_DIR):
        os.makedirs(path, exist_ok=True)
