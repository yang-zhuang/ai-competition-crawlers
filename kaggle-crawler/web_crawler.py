"""网页版抓取：Playwright 有头浏览器翻页抓全站竞赛列表。

与 crawler.py（API 版）的区别：
  - API 版默认只给 21 场；网页版能翻页抓全站（实测 9 页 ~180 场）
  - 网页会弹 reCAPTCHA 人机验证：首次弹窗人工点一次，登录态存 state.json；
    之后自动静默运行（无头、不弹窗），不用再登录
  - 网页只给列表摘要；详情仍用官方 API 补（crawler.fetch_detail）

依赖：py12 环境（C:/Users/18372/.conda/envs/py12/python.exe），已装 playwright。
"""

import json
import os
import random
import re
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from playwright.sync_api import sync_playwright

import config
import crawler  # 复用 sleep_jitter，抖动口径与 API 模式一致

PROXY = "http://127.0.0.1:7897"
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
BASE_URL = "https://www.kaggle.com"
LIST_URL = BASE_URL + "/competitions?listOption=all&page=1"


def _parse_card(text, href):
    """解析卡片文本：标题/副标题/类别·队伍数·时间。"""
    lines = [x.strip() for x in (text or "").split("\n") if x.strip()]
    title = lines[0] if lines else ""
    subtitle = lines[1] if len(lines) > 1 else ""
    meta = lines[-1] if lines else ""
    category = ""
    teams = ""
    timing = ""
    m = re.search(r"([A-Za-z][A-Za-z ]*?)\s*·\s*([\d,]+)\s*Teams", meta)
    if m:
        category = m.group(1).strip()
        teams = m.group(2).replace(",", "")
        rest = meta[m.end():].lstrip(" ·")
        timing = rest.rstrip(" ·")
    slug = ""
    ms = re.search(r"/competitions/([^/?]+)", href or "")
    if ms:
        slug = ms.group(1)
    return {
        "slug": slug,
        "title": title,
        "subtitle": subtitle,
        "category": category,
        "teamCount": teams,
        "timing": timing,
        "url": BASE_URL + "/competitions/" + slug if slug else "",
    }


def wait_captcha(page, timeout_sec=180):
    """等待人工过验证码。标题不再含 reCAPTCHA/检查 即视为通过。"""
    started = time.time()
    attempts = 0
    while time.time() - started < timeout_sec:
        title = page.title() or ""
        if "recaptcha" not in title.lower() and "检查" not in title:
            return True
        attempts += 1
        print("  等待人工过验证码... (%s)" % attempts, flush=True)
        page.wait_for_timeout(5000)
    return False


def fetch_all_pages(max_pages=0, delay=1.0, headless=None, timeout_sec=180):
    """翻页抓全站列表。返回按 slug 去重的列表。

    max_pages: 最多抓几页，0 表示抓到页码按钮尽头
    headless:  None=自动（有 state.json 就静默无头，没有才弹窗让人工点一次验证码）
               True=强制无头，False=强制有头
    """
    if headless is None:
        headless = os.path.exists(STATE_FILE)
        if headless:
            # 已有登录态：静默跑。验证码若失效，30 秒就报错提示，不白等 180 秒
            timeout_sec = min(timeout_sec, 30)
            print("自动模式：检测到登录态，静默运行（不弹窗）", flush=True)
        else:
            print("自动模式：首次运行，将弹窗请你点一次验证码（之后不再需要）", flush=True)
    items = []
    seen = set()
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME,
            headless=headless,
            proxy={"server": PROXY},
            timeout=30000,
            args=["--disable-blink-features=AutomationControlled"],
        )
        ctx_args = {
            "user_agent": config.USER_AGENT,
            "viewport": {"width": 1400, "height": 900},
        }
        if os.path.exists(STATE_FILE):
            ctx_args["storage_state"] = STATE_FILE
            print("复用已保存的登录态:", STATE_FILE, flush=True)
        ctx = browser.new_context(**ctx_args)
        page = ctx.new_page()
        print("打开:", LIST_URL, flush=True)
        page.goto(LIST_URL, wait_until="domcontentloaded", timeout=45000)

        if not wait_captcha(page, timeout_sec=timeout_sec):
            if headless:
                print("登录态可能已失效：无头模式点不了验证码。",
                      "删掉项目根目录的 state.json 后重跑，会弹窗让你重新点一次（只需这一次）。",
                      flush=True)
            else:
                print("验证码超时未通过，请在弹出的窗口里手动点验证。", flush=True)
            browser.close()
            return items
        print("验证通过，开始抓取。", flush=True)
        page.wait_for_timeout(2000)

        # 确定页码按钮总数
        nums = page.locator("button.MuiPaginationItem-root").filter(has_text=re.compile(r"^\d+$"))
        total_pages = nums.count() or 1
        if max_pages:
            total_pages = min(total_pages, max_pages)
        print("共 %s 页" % total_pages, flush=True)

        for pno in range(1, total_pages + 1):
            if pno > 1:
                btn = page.locator("button.MuiPaginationItem-root").filter(
                    has_text=re.compile(r"^%s$" % pno)).first
                if btn.count() == 0:
                    print("找不到第 %s 页按钮，停止" % pno, flush=True)
                    break
                btn.click()
                page.wait_for_timeout(1200 + int(random.uniform(0, 600)))  # 1.2~1.8s 抖动
            links = page.locator('a[href^="/competitions/"]')
            page_items = []
            for i in range(links.count()):
                href = links.nth(i).get_attribute("href") or ""
                row = _parse_card(links.nth(i).inner_text(), href)
                if row["slug"] and row["slug"] not in seen:
                    seen.add(row["slug"])
                    page_items.append(row)
            items.extend(page_items)
            print("第 %s/%s 页: %s 场（累计 %s，去重后）" %
                  (pno, total_pages, len(page_items), len(items)), flush=True)
            if pno < total_pages:
                crawler.sleep_jitter(delay)

        # 保存登录态供下次复用
        ctx.storage_state(path=STATE_FILE)
        print("登录态已保存:", STATE_FILE, flush=True)
        browser.close()
    return items
