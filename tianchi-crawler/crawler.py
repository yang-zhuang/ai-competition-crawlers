"""天池竞赛抓取核心：只依赖 Python 标准库。

两个公开接口（都无需登录）：
  /v3/proxy/competition/api/race/page       竞赛列表，分页
  /v3/proxy/competition/api/race/getDetail  单场详情，含赛题说明正文

可靠性设计：
  - 列表按页抓取，按 raceId 去重（接口翻页偶尔会重复推同一场）
  - 详情按 raceId 去重，逐个存成 data/details/<raceId>.json
  - 文件原子写入：先写 .tmp 再替换，中断不会留下半截 JSON
  - 断点续传以 details 目录里的实际文件为准，progress.json 只是辅助记录；
    progress.json 丢了或没记全，重跑会自动扫描目录重建，不会重复抓
"""

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

import config


def ensure_dirs():
    """确保输出目录存在。"""
    os.makedirs(config.DATA_DIR, exist_ok=True)
    os.makedirs(config.DETAIL_DIR, exist_ok=True)


def atomic_write_json(path, data):
    """原子写 JSON：先写 .tmp 再替换，避免中断时留下损坏文件。"""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def fetch_json(url, params=None, timeout=config.DEFAULT_TIMEOUT,
               retries=config.DEFAULT_RETRIES):
    """带重试的 GET JSON 请求。成功返回完整响应，失败返回 None。"""
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=config.HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", "replace")
            result = json.loads(raw)
            if result.get("code") != "SUCCESS":
                raise ValueError("code=%s message=%s" %
                                 (result.get("code"), result.get("message")))
            return result
        except (urllib.error.URLError, urllib.error.HTTPError,
                json.JSONDecodeError, ValueError, TimeoutError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(1.5 * attempt)
    print("  [失败] %s -> %s" % (url, last_error))
    return None


def fetch_list(visual_tab="", is_active="", max_items=0, max_pages=0,
               delay=config.DEFAULT_DELAY):
    """分页拉取竞赛列表，按 raceId 去重。

    visual_tab: 空=全部, 1=AI大模型赛, 2=数据算法赛, 3=工程开发赛, 4=日常学习赛
    is_active:  空=全部, 1=进行中, 0=已结束
    max_items:  最多返回多少场，0 表示不限
    max_pages:  最多翻多少页，0 表示不限（每页约 10 场）
    """
    items = []
    seen = set()
    duplicates = 0
    page = 1
    total = None
    while True:
        if max_pages and page > max_pages:
            print("已达到 --max-pages=%s，停止翻页" % max_pages)
            break
        params = {
            "visualTab": visual_tab,
            "raceName": "",
            "pageNum": page,
            "isActive": is_active,
        }
        result = fetch_json(config.LIST_API, params)
        if result is None:
            print("第 %s 页抓取失败，保留已抓到的 %s 场" % (page, len(items)))
            break
        data = result.get("data") or {}
        batch = data.get("list") or []
        if total is None:
            total = data.get("total", 0)
            print("列表总数: %s" % total)

        added = 0
        for item in batch:
            rid = str(item.get("raceId") or "")
            if not rid:
                continue
            if rid in seen:
                duplicates += 1
                continue
            seen.add(rid)
            items.append(item)
            added += 1
        print("  第 %s 页: 返回 %s 条, 新增 %s 条, 重复 %s 条, 累计 %s/%s" %
              (page, len(batch), added, duplicates, len(items), total))

        if max_items and len(items) >= max_items:
            items = items[:max_items]
            print("已达到 --max-items=%s，停止翻页" % max_items)
            break
        # 天池接口的 hasNextPage 恒为 False、pages 恒为 0，这两个字段不可信。
        # 只靠"本页返回空"判断结束；有 max_pages 时按页数停止。
        if not batch:
            print("第 %s 页返回空，列表结束" % page)
            break
        page += 1
        time.sleep(delay)
    if duplicates:
        print("列表去重: 跳过 %s 条重复记录" % duplicates)
    return items


def fetch_detail(race_id, timeout=config.DEFAULT_TIMEOUT,
                 retries=config.DEFAULT_RETRIES):
    """抓单场详情，返回 data 字典；失败返回 None。调用方负责限速。"""
    result = fetch_json(config.DETAIL_API, {"raceId": race_id},
                        timeout=timeout, retries=retries)
    if result is None:
        return None
    return result.get("data")


def detail_path(race_id):
    return os.path.join(config.DETAIL_DIR, "%s.json" % race_id)


def save_detail(race_id, data):
    """原子写一场详情到 data/details/<raceId>.json。"""
    path = detail_path(race_id)
    atomic_write_json(path, data)
    return path


def load_detail(race_id):
    """读缓存的详情；不存在或文件损坏返回 None。"""
    path = detail_path(race_id)
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return None


def scan_done_ids():
    """扫描 details 目录，返回所有已成功抓到详情的 raceId。

    这是断点续传的真正依据：就算 progress.json 丢了，文件还在就不会重抓。
    """
    if not os.path.isdir(config.DETAIL_DIR):
        return set()
    result = set()
    for name in os.listdir(config.DETAIL_DIR):
        if name.endswith(".json") and not name.endswith(".tmp"):
            result.add(name[:-5])
    return result


def load_progress():
    """读进度文件；文件缺失或损坏时返回空记录。"""
    if not os.path.exists(config.PROGRESS_FILE):
        return {"done": [], "failed": {}}
    try:
        with open(config.PROGRESS_FILE, encoding="utf-8") as handle:
            data = json.load(handle)
        return {"done": data.get("done", []), "failed": data.get("failed", {})}
    except (json.JSONDecodeError, OSError, AttributeError):
        print("progress.json 损坏，将按 details 目录重建进度")
        return {"done": [], "failed": {}}


def save_progress(progress):
    atomic_write_json(config.PROGRESS_FILE, progress)


def fetch_details(race_ids, force=False, delay=config.DEFAULT_DELAY):
    """批量抓详情：去重 + 断点续爬 + 原子写入。"""
    ensure_dirs()

    # 1) 入队去重，保持原顺序
    unique = []
    seen = set()
    for value in race_ids:
        rid = str(value)
        if not rid or rid in seen:
            continue
        seen.add(rid)
        unique.append(rid)
    if len(unique) != len(race_ids):
        print("详情去重: %s -> %s 场" % (len(race_ids), len(unique)))

    # 2) 进度以实际文件为准，progress.json 记录做补充
    progress = load_progress()
    failed = progress.get("failed", {})
    done = scan_done_ids() | set(str(x) for x in progress.get("done", []))
    results = {}

    # 先把已抓过的读进 results，保证导出时不丢
    for rid in unique:
        if rid in done:
            cached = load_detail(rid)
            if cached is not None:
                results[rid] = cached

    pending = [rid for rid in unique if rid not in results or force]
    print("待抓 %s 场，跳过 %s 场（已抓过）" % (len(pending), len(unique) - len(pending)))

    for index, rid in enumerate(pending, 1):
        print("[%s/%s] 抓取详情 raceId=%s" % (index, len(pending), rid))
        data = fetch_detail(rid)
        if data:
            save_detail(rid, data)
            results[rid] = data
            done.add(rid)
            failed.pop(rid, None)
        else:
            failed[rid] = "getDetail 请求失败或返回非 SUCCESS"
        progress["done"] = sorted(done)
        progress["failed"] = failed
        save_progress(progress)
        if index < len(pending):
            time.sleep(delay)
    return results


# ---------------- 论坛帖子 ----------------

def fetch_forum_list(race_id, max_pages=0, delay=config.DEFAULT_DELAY):
    """抓某场比赛的论坛帖子列表，按 postId 去重。返回帖子简要字典列表。"""
    posts = []
    seen = set()
    page = 1
    while True:
        if max_pages and page > max_pages:
            break
        params = {
            "requestCode": race_id,
            "pageNum": page,
            "pageSize": 12,
            "requestType": "race",
        }
        result = fetch_json(config.FORUM_LIST_API, params)
        if result is None:
            break
        data = result.get("data") or {}
        batch = data.get("list") or []
        if not batch:
            break
        for post in batch:
            pid = str(post.get("id") or "")
            if not pid or pid in seen:
                continue
            seen.add(pid)
            posts.append(post)
        if len(batch) < 12:
            break
        page += 1
        time.sleep(delay)
    return posts


def forum_post_path(race_id, post_id):
    return os.path.join(config.FORUM_DIR, str(race_id), "%s.json" % post_id)


def fetch_forum_post(race_id, post_id, timeout=config.DEFAULT_TIMEOUT,
                     retries=config.DEFAULT_RETRIES):
    """抓单条帖子详情；失败返回 None。注意路径不是 /v3/proxy 前缀。"""
    result = fetch_json(config.FORUM_POST_API,
                        {"postId": post_id, "seo": "false"},
                        timeout=timeout, retries=retries)
    if result is None:
        return None
    return result.get("data")


def save_forum_post(race_id, post_id, data):
    path = forum_post_path(race_id, post_id)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    atomic_write_json(path, data)
    return path


def load_forum_post(race_id, post_id):
    path = forum_post_path(race_id, post_id)
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return None


def scan_forum_done():
    """扫描论坛目录，返回 (raceId, postId) 集合，作为续抓依据。"""
    result = set()
    if not os.path.isdir(config.FORUM_DIR):
        return result
    for race_name in os.listdir(config.FORUM_DIR):
        sub = os.path.join(config.FORUM_DIR, race_name)
        if not os.path.isdir(sub):
            continue
        for name in os.listdir(sub):
            if name.endswith(".json"):
                result.add((race_name, name[:-5]))
    return result


def fetch_forums(race_ids, max_pages=0, force=False, delay=config.DEFAULT_DELAY):
    """批量抓论坛：去重 + 断点续抓 + 原子写入。返回 {raceId: {postId: 详情}}。"""
    os.makedirs(config.FORUM_DIR, exist_ok=True)
    done = scan_forum_done()
    all_results = {}
    total_new = 0

    for index, race_id in enumerate(race_ids, 1):
        rid = str(race_id)
        posts = fetch_forum_list(rid, max_pages=max_pages, delay=delay)
        if not posts:
            print("[论坛 %s/%s] raceId=%s 无帖子" % (index, len(race_ids), rid))
            all_results[rid] = {}
            continue

        # 帖子入队去重
        unique = []
        seen = set()
        for post in posts:
            pid = str(post.get("id") or "")
            if pid and pid not in seen:
                seen.add(pid)
                unique.append(post)
        cached = {}
        pending = []
        for post in unique:
            pid = str(post.get("id"))
            if (rid, pid) in done and not force:
                detail = load_forum_post(rid, pid)
                if detail is not None:
                    cached[pid] = detail
                    continue
            pending.append(pid)

        print("[论坛 %s/%s] raceId=%s 帖子 %s 条（待抓 %s，跳过 %s）" %
              (index, len(race_ids), rid, len(unique), len(pending), len(cached)))
        for pid, detail in cached.items():
            all_results.setdefault(rid, {})[pid] = detail
        for j, pid in enumerate(pending, 1):
            detail = fetch_forum_post(rid, pid)
            if detail:
                save_forum_post(rid, pid, detail)
                done.add((rid, pid))
                all_results.setdefault(rid, {})[pid] = detail
                total_new += 1
            if j < len(pending):
                time.sleep(delay)
    print("论坛抓取完成：新增 %s 条帖子正文" % total_new)
    return all_results
