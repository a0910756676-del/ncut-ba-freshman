import json, hashlib, datetime, urllib.request, urllib.error
items = json.load(open("data.json", encoding="utf-8"))
today = datetime.date.today().isoformat()
for x in items:
    if not x.get("url"):
        continue
    try:
        req = urllib.request.Request(x["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read(200000)
        h = hashlib.sha256(body).hexdigest()[:16]
        if x.get("hash") and x["hash"] != h:
            x["status"] = "內容已變更，待確認"
        elif x.get("status") in ("連結失效",):
            x["status"] = "待確認"
        x["hash"] = h
        x["checked"] = today
    except urllib.error.HTTPError as e:
        x["status"] = "連結失效" if e.code == 404 else "待確認"
        x["checked"] = today
    except Exception:
        x["status"] = "待確認"
        x["checked"] = today
json.dump(items, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("checked", len(items), today)
