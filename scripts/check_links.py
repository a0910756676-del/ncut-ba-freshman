#!/usr/bin/env python3
"""每週檢查 data.json 的官方連結。

邏輯（自動偵測、人工把關）：
- 連結 404        -> 狀態標「連結失效」
- 頁面內容有變    -> 自動抓新公告標題寫入 pending，狀態標「內容已變更，待確認」
- PDF 檔案有變    -> pending 提示開啟確認，不抓亂碼摘要
- IG／銀行入口    -> 只確認連得上，不抓內容（這類網站擋自動抓取，抓了也是登入頁）
- 連不上（非 404）-> 保留原狀態、不更新確認日期，避免誤報失效
人工確認新內容後，把重點整理進 note、刪掉 pending、狀態改回「已確認」。
"""
import hashlib
import json
import re
import urllib.error
import urllib.request
from datetime import date
from html import unescape

# 只確認連得上、不抓內容的網站（登入牆／擋自動檢查）
REACH_ONLY = ("instagram.com", "firstbank.com.tw")

# 抓公告標題時要跳過的導覽列文字
NAV_WORDS = ("首頁", "聯絡我們", "網站地圖", "回上一頁", "更多", "English",
             "登入", "搜尋", "跳到主要內容", "無障礙")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status, r.headers.get_content_type(), r.read()


def text_of(html):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", html, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", unescape(t)).strip()


def normalize(text):
    """拿掉日期、時間、點閱數這類每週自己會變的東西，避免誤報「內容已變更」。"""
    text = re.sub(r"1\d{2}\s*[-/年]\s*\d{1,2}\s*[-/月]\s*\d{1,2}\s*日?", " ", text)
    text = re.sub(r"20\d{2}\s*[-/]\s*\d{1,2}\s*[-/]\s*\d{1,2}", " ", text)
    text = re.sub(r"\d{1,2}:\d{2}(:\d{2})?", " ", text)
    text = re.sub(r"(點閱|瀏覽|人次|views?)\s*[:：]?\s*[\d,]+", " ", text, flags=re.I)
    return re.sub(r"\s+", " ", text).strip()


def announcement_titles(html, limit=3):
    """從頁面連結文字裡挑像公告標題的（夠長、不是導覽列），取前幾則。"""
    titles, seen = [], set()
    for raw in re.findall(r"<a[^>]*>(.*?)</a>", html, flags=re.S | re.I):
        t = text_of(raw)
        if len(t) < 10 or t in seen or any(w in t for w in NAV_WORDS):
            continue
        seen.add(t)
        titles.append(t)
        if len(titles) >= limit:
            break
    return titles


def snippet(html):
    m = re.search(r"<title[^>]*>(.*?)</title>", html, flags=re.S | re.I)
    title = text_of(m.group(1)) if m else ""
    dates = re.findall(r"1\d{2}\s*[-/年]\s*\d{1,2}\s*[-/月]\s*\d{1,2}\s*日?",
                       text_of(html))[:2]
    parts = [p for p in [title, "、".join(dates)] if p]
    parts += announcement_titles(html)
    return "｜".join(parts)[:220] or "頁面內容已變更，請開啟官方連結確認"


def check_one(x, today):
    url = x.get("url", "")
    if not url:
        return
    try:
        code, ctype, raw = fetch(url)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            x["status"] = "連結失效"
        # 其他錯誤（403/429/5xx）多半是擋自動檢查，保留原狀態與確認日期
        return
    except Exception:
        return  # 連不上不代表失效，保留原狀等下週再查

    if any(host in url for host in REACH_ONLY):
        x["checked"] = today  # 連得上就好，內容人工看
        return

    if url.lower().endswith(".pdf") or ctype == "application/pdf":
        h = hashlib.sha256(raw).hexdigest()[:16]
        if x.get("hash") and h != x["hash"]:
            x["pending"] = "PDF 檔案已更新，請開啟官方連結確認新版內容"
            x["status"] = "內容已變更，待確認"
        elif x.get("status") == "連結失效":
            x["status"] = "待確認"
        x["hash"] = h
        x["checked"] = today
        return

    html = raw.decode("utf-8", "ignore")
    h = hashlib.sha256(normalize(text_of(html)).encode()).hexdigest()[:16]
    if x.get("hash") and h != x["hash"]:
        x["pending"] = snippet(html)
        x["status"] = "內容已變更，待確認"
    elif x.get("status") == "連結失效":
        x["status"] = "待確認"
    x["hash"] = h
    x["checked"] = today


def main():
    with open("data.json", encoding="utf-8") as f:
        data = json.load(f)
    today = date.today().isoformat()
    for x in data:
        check_one(x, today)
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    changed = sum(1 for x in data if x.get("pending"))
    broken = sum(1 for x in data if x.get("status") == "連結失效")
    print(f"done {len(data)} 筆，待確認新內容 {changed} 筆，連結失效 {broken} 筆")


if __name__ == "__main__":
    main()
