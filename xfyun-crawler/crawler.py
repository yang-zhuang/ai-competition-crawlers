"""讯飞 AI 开发者大赛抓取核心：列表 + 详情，零依赖（仅标准库）。

接口（2026-12-07 实测，从网页 JS 包挖出）：
  - 列表 contests-list：一次返回全部约672场，无需分页/登录
  - 详情 page-data/<flag>：返回 blocks，正文在 detail_intro_problem，
    FAQ 在 faq_faq_problem

设计要点（与天池/Kaggle/DataFountain 爬虫一致）：
  - 列表按 contest_flag 去重、详情按 contest_flag 去重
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


def safe_name(flag):
    """把赛事标识转成安全文件名：斜杠等路径字符换成下划线。
    实测有9个flag形如 'detail/alzheimer'，直接当文件名会生成不存在的子目录。"""
    result = flag
    for ch in ('/', '\\', ':', '*', '?', '"', '<', '>', '|'):
        result = result.replace(ch, '_')
    return result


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
        "Accept": "application/json, text/plain, */*",
        "Referer": config.BASE_URL + "/competition",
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


def fetch_list(delay=config.DEFAULT_DELAY):
    """抓全站赛事列表（一次请求），按 contest_flag 去重。"""
    print("抓取赛事列表 ...")
    result = fetch_json(config.LIST_API)
    if result is None:
        return []
    # 接口返回 {"flag":true,"code":0,"data":[...]}
    batch = result.get("data") or []
    if isinstance(batch, dict):
        batch = batch.get("list") or batch.get("competitions") or []
    items = []
    seen = set()
    duplicates = 0
    for item in batch:
        flag = str(item.get("contest_flag") or "")
        if not flag or flag in seen:
            duplicates += 1
            continue
        seen.add(flag)
        row = dict(item)
        row["flag"] = flag
        row["id"] = flag  # 统一主键，和天池/Kaggle/DataFountain 对齐
        row["url"] = config.DETAIL_PAGE + flag
        items.append(row)
    print("列表共 %s 场（去重 %s）" % (len(items), duplicates))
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


def detail_path(flag):
    return os.path.join(config.DETAIL_DIR, "%s.json" % safe_name(flag))


def load_detail(flag):
    path = detail_path(flag)
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (json.JSONDecodeError, OSError):
        return None


def scan_done_ids():
    """扫描 details 目录，作为断点续传的真正依据。返回安全文件名集合。"""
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


def parse_detail(result, flag):
    """从 page-data 返回中抽出正文/FAQ/基本信息。返回扁平 dict 或 None。"""
    if not result or not result.get("flag"):
        return None
    data = result.get("data") or {}
    blocks = data.get("blocks") or []
    intro_parts = []
    faq_parts = []
    meta = {}
    for block in blocks:
        bd = block.get("data") or {}
        # 第一个含 name_basic_problem 的 block 作为基本信息
        if not meta and bd.get("name_basic_problem"):
            meta = dict(bd)
        for key, val in bd.items():
            if not isinstance(val, str) or not val.strip():
                continue
            if key == "detail_intro_problem":
                intro_parts.append(val.strip())
            elif key == "faq_faq_problem":
                faq_parts.append(val.strip())
    return {
        "flag": flag,
        "intro": "\n\n".join(intro_parts),
        "faq": "\n\n".join(faq_parts),
        "meta": meta,
        "page_style": data.get("pageStyle", ""),
    }


def fetch_detail(flag, item=None):
    """抓单场详情，解析后返回扁平 dict。
    接口失败/详情未配置时，用列表摘要兜底写占位文件，保证每场都有正文，返回 None 仅表示网络失败。"""
    result = fetch_json(config.DETAIL_API + flag)
    parsed = parse_detail(result, flag)
    if parsed:
        return parsed
    # 接口返回 flag=false（详情未配置）时，用列表摘要兜底
    if result and result.get("flag") is False:
        item = item or {}
        summary = str(item.get("desc_basic_problem") or "").strip()
        return {
            "flag": flag,
            "intro": summary,
            "faq": "",
            "meta": {},
            "page_style": "",
            "note": "详情接口未配置，正文用列表摘要兜底",
        }
    return None


def fetch_details(items, force=False, delay=config.DEFAULT_DELAY):
    """批量抓详情：以文件为准续传、按 flag 去重、失败记录到 progress。"""
    os.makedirs(config.DETAIL_DIR, exist_ok=True)
    progress = load_progress()
    done = scan_done_ids()
    progress["done"] = sorted(done)
    failed = progress.get("failed", {})

    flags = []
    seen = set()
    for item in items:
        flag = str(item.get("flag") or "")
        if flag and flag not in seen:
            seen.add(flag)
            flags.append(flag)

    # done/failed 用安全文件名作 key，results 用原始 flag 作 key（export 查表用 flag）
    item_by_flag = {str(i.get("flag") or ""): i for i in items}
    pending = [f for f in flags if force or safe_name(f) not in done]
    print("详情：共 %s 场，已抓 %s 场，待抓 %s 场"
          % (len(flags), len(flags) - len(pending), len(pending)))
    results = {}
    for flag in flags:
        if safe_name(flag) in done:
            data = load_detail(flag)
            if data is not None:
                results[flag] = data

    for index, flag in enumerate(pending, 1):
        print("[%s/%s] 抓详情 flag=%s" % (index, len(pending), flag))
        data = fetch_detail(flag, item=item_by_flag.get(flag))
        key = safe_name(flag)
        if data:
            atomic_write_json(detail_path(flag), data)
            results[flag] = data
            done.add(key)
            failed.pop(key, None)
        else:
            failed[key] = "详情请求失败"
        progress["done"] = sorted(done)
        progress["failed"] = failed
        save_progress(progress)
        if index < len(pending):
            sleep_jitter(delay)
    return results


def ensure_dirs():
    for path in (config.DATA_DIR, config.DETAIL_DIR, config.ARTICLE_DIR):
        os.makedirs(path, exist_ok=True)
