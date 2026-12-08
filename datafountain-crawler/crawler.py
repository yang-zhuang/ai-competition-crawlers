"""DataFountain 抓取核心：列表 + 详情，零依赖（仅标准库）。

设计要点（与天池/Kaggle 爬虫一致）：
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


def sleep_jitter(delay):
    """带随机抖动的等待，避免固定间隔形成机器指纹。"""
    if delay <= 0:
        return
    time.sleep(delay * random.uniform(config.JITTER_MIN_RATIO, config.JITTER_MAX_RATIO))


def fetch_json(url, params=None, timeout=config.DEFAULT_TIMEOUT,
               retries=config.DEFAULT_RETRIES):
    """带重试的 GET JSON。成功返回解析结果，失败返回 None。"""
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    headers = {
        "User-Agent": config.USER_AGENT,
        "Accept": "application/json",
        "Referer": config.BASE_URL + "/competitions",
    }
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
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
    """分页抓竞赛列表，按 id 去重。max_pages=0 表示抓到空页为止。"""
    items = []
    seen = set()
    duplicates = 0
    page = 1
    while True:
        if max_pages and page > max_pages:
            print("已达到 --max-pages=%s，停止翻页" % max_pages)
            break
        print("抓取列表第 %s 页 ..." % page)
        result = fetch_json(config.LIST_API, {"page": page})
        if result is None:
            break
        cmpt = result.get("cmpt") or {}
        batch = cmpt.get("competitions") or []
        if not batch:
            print("  第 %s 页为空，停止翻页" % page)
            break
        for item in batch:
            cid = str(item.get("id") or "")
            if not cid or cid in seen:
                duplicates += 1
                continue
            seen.add(cid)
            row = dict(item)
            row["id"] = cid
            row["url"] = config.BASE_URL + "/competitions/" + cid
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


def detail_path(cid):
    return os.path.join(config.DETAIL_DIR, "%s.json" % cid)


def load_detail(cid):
    path = detail_path(cid)
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return None


def scan_done_ids():
    """扫描 details 目录，作为断点续传的真正依据。"""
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


def fetch_detail(cid):
    """抓单场详情，失败返回 None。"""
    return fetch_json(config.DETAIL_API + cid)


def fetch_details(items, force=False, delay=config.DEFAULT_DELAY):
    """批量抓详情：以文件为准续传、按 id 去重、失败记录到 progress。"""
    os.makedirs(config.DETAIL_DIR, exist_ok=True)
    progress = load_progress()
    done = scan_done_ids()
    progress["done"] = sorted(done)
    failed = progress.get("failed", {})

    ids = []
    seen = set()
    for item in items:
        cid = str(item.get("id") or "")
        if cid and cid not in seen:
            seen.add(cid)
            ids.append(cid)

    pending = [cid for cid in ids if force or cid not in done]
    print("详情：共 %s 场，已抓 %s 场，待抓 %s 场"
          % (len(ids), len(ids) - len(pending), len(pending)))
    results = {}
    for cid in ids:
        if cid in done:
            data = load_detail(cid)
            if data is not None:
                results[cid] = data

    for index, cid in enumerate(pending, 1):
        print("[%s/%s] 抓详情 id=%s" % (index, len(pending), cid))
        data = fetch_detail(cid)
        if data:
            atomic_write_json(detail_path(cid), data)
            results[cid] = data
            done.add(cid)
            failed.pop(cid, None)
        else:
            failed[cid] = "详情请求失败"
        progress["done"] = sorted(done)
        progress["failed"] = failed
        save_progress(progress)
        if index < len(pending):
            sleep_jitter(delay)
    return results


def ensure_dirs():
    for path in (config.DATA_DIR, config.DETAIL_DIR, config.ARTICLE_DIR):
        os.makedirs(path, exist_ok=True)
