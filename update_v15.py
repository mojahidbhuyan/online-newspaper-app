#!/usr/bin/env python3
"""Update Online Newspaper APK www/index.html from v1.4 to v1.5.
Fresh data: data-v15.json (159 headlines, fetchedAt
2026-12-07T15:14:37.000Z), built by build_data_v15.py from the
data-v14.json getHome snapshot + 26 fresh RSS items (Prothom Alo 7,
Channel i 7, Daily Bangladesh 7, Prothom Alo English 5; BBC blocked,
TBS stale, NTV 403, Daily Star unparseable - same as v14).
- Headline sections: সর্বশেষ 54, বাংলাদেশ 20, আন্তর্জাতিক 14,
  খেলাধুলা 14, বিনোদন 14, বিজনেস ও বিজ্ঞান 19, স্বাস্থ্য 4,
  ট্রেন্ডিং-বাংলাদেশ 10, ট্রেন্ডিং-আন্তর্জাতিক 10
- 24-hour rule: 1 v14 item dropped as >24h (খেলাধুলা); oldest kept
  is 23.7h old. Trending-Bangladesh verified: 10/10 Bangladesh news,
  0 Indian outlets.
- Papers unchanged (87); the 7 amber/yellow brand colours were
  already replaced in www by update_v14.py and are fixed again in
  data-v15.json by build_data_v15.py.
Changes vs v1.4 (matches today's web change, ~21:04 Dhaka):
1. TEXT: "প্রতি ঘণ্টায় আপডেট হয়" -> "প্রতি আধা ঘণ্টায় আপডেট হয়"
   (trendnote, 1 occurrence) - the ONLY visible-text difference.
2. AUTO-REFRESH INTERVAL: 3600000 (1h) -> 1800000 (30 min) in all
   3 places: the setInterval timer, the visibilitychange threshold
   and the Capacitor appStateChange threshold. This matches the web
   app, whose server cron (anlaain-ptrikaa-hourly-headlines) now
   runs every 30m.
3. Everything else preserved from v1.4: Programming Hero colours,
   no yellow anywhere, earlier date-card format (Hijri month name
   only from the hardcoded Bengali array - 0 "Jun"), last-24h-only
   headlines with prune24h(), health category, premium newspaper
   cards, chips top:30px, 3 tabs only, management completely
   separate (deep link onlinenewspaper://management only), gradient
   newspaper launcher icon.
"""
import json

P = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/www/index.html"
s = open(P, encoding="utf-8").read()

def must(old, new, count=1):
    global s
    assert s.count(old) == count, f"expected {count}x, found {s.count(old)}x: {old[:90]!r}"
    s = s.replace(old, new)

# ---- 1. Fresh headlines (159, from data-v15.json) ----
data = json.load(open("/home/hatch/workspace/online-newspaper-app-apk/data-v15.json",
                      encoding="utf-8"))
ORDER = ["সর্বশেষ", "বাংলাদেশ", "আন্তর্জাতিক", "খেলাধুলা", "বিনোদন",
         "বিজনেস ও বিজ্ঞান", "স্বাস্থ্য", "ট্রেন্ডিং-বাংলাদেশ", "ট্রেন্ডিং-আন্তর্জাতিক"]
out = []
for sec in ORDER:
    items = [h for h in data["headlines"] if h["section"] == sec]
    items.sort(key=lambda h: h.get("publishedAt") or "", reverse=True)
    out.extend(items)
assert len(out) == 159, len(out)
counts = {sec: sum(1 for h in out if h["section"] == sec) for sec in ORDER}
assert counts == {"সর্বশেষ": 54, "বাংলাদেশ": 20, "আন্তর্জাতিক": 14, "খেলাধুলা": 14,
                  "বিনোদন": 14, "বিজনেস ও বিজ্ঞান": 19, "স্বাস্থ্য": 4,
                  "ট্রেন্ডিং-বাংলাদেশ": 10, "ট্রেন্ডিং-আন্তর্জাতিক": 10}, counts
BAD = ["আনন্দবাজার", "anandabazar", "abp", "thewall", "কলকাতা",
       "kolkata", "পশ্চিমবঙ্গ", "west bengal"]
for h in out:
    if h["section"] == "ট্রেন্ডিং-বাংলাদেশ":
        blob = (h["source"] + " " + h["title"]).lower()
        assert not any(b in blob for b in BAD), f"Indian item in Trending-BD: {h}"
assert counts["ট্রেন্ডিং-বাংলাদেশ"] == 10
assert counts["ট্রেন্ডিং-আন্তর্জাতিক"] == 10
# 24-hour rule: nothing older than 24h (null publishedAt = live blog, kept)
from datetime import datetime, timezone
now = datetime.now(timezone.utc)
for h in out:
    pa = h.get("publishedAt")
    if pa:
        age = (now - datetime.fromisoformat(pa.replace("Z", "+00:00"))).total_seconds() / 3600
        assert age <= 24, f"stale headline kept: {age:.1f}h {h}"

def js_str(x):
    return json.dumps(x, ensure_ascii=False) if x is not None else "null"

new_block = ("// [source, title, url, publishedAt, section]\n"
             "var DEFAULT_HEADLINES=[\n" + ",\n".join(
    "[" + ",".join(js_str(v) for v in
                   (h["source"], h["title"], h["url"], h["publishedAt"], h["section"])) + "]"
    for h in out) + "\n];")
start = s.index("// [source, title, url, publishedAt, section]\nvar DEFAULT_HEADLINES=[")
end = s.index("];", start) + 2
s = s[:start] + new_block + s[end:]

# fetchedAt -> fresh snapshot time (2 occurrences)
assert s.count("2026-12-07T13:57:23.849Z") == 2
s = s.replace("2026-12-07T13:57:23.849Z", data["headlinesFetchedAt"])

# ---- 2. Text: প্রতি ঘণ্টায় -> প্রতি আধা ঘণ্টায় (trendnote) ----
must("২৪ ঘণ্টা থাকবে, প্রতি ঘণ্টায় আপডেট হয়।",
     "২৪ ঘণ্টা থাকবে, প্রতি আধা ঘণ্টায় আপডেট হয়।")
assert "প্রতি ঘণ্টায়" not in s

# ---- 3. Auto-refresh interval: 1h (3600000) -> 30 min (1800000) ----
must("setInterval(function(){renderDateCard();refreshHeadlines(true);},3600000);",
     "setInterval(function(){renderDateCard();refreshHeadlines(true);},1800000);")
must('if(!document.hidden&&S.headlinesFetchedAt&&(Date.now()-new Date(S.headlinesFetchedAt).getTime()>3600000))refreshHeadlines(true);',
     'if(!document.hidden&&S.headlinesFetchedAt&&(Date.now()-new Date(S.headlinesFetchedAt).getTime()>1800000))refreshHeadlines(true);')
must('if(st&&st.isActive&&S.headlinesFetchedAt&&(Date.now()-new Date(S.headlinesFetchedAt).getTime()>3600000))refreshHeadlines(true);',
     'if(st&&st.isActive&&S.headlinesFetchedAt&&(Date.now()-new Date(S.headlinesFetchedAt).getTime()>1800000))refreshHeadlines(true);')
assert "3600000" not in s

# ---- 4. Final guards: no yellow, no old palette, no Jun, no hourly left ----
for bad in ["#facc15", "#3b0764", "#fde68a",
            "#150a26", "#221340", "#2e1a52", "#3a2566", "#f5f0ff", "#b9aec9",
            "#f9a8d4", "rgba(250,204,21", "Jun", "June", "২৬ জুন",
            "HIJRI_ORD", "hijriOrd", "dc-hijri-ord", "dc-note", "হিজরি ৬ষ্ঠ",
            "প্রতি ঘণ্টায়", "3600000"]:
    assert bad not in s, f"leftover {bad!r} in index.html"
assert s.count('"#6d28d9"') == 2, s.count('"#6d28d9"')
assert s.count('"#db2777"') == 1, s.count('"#db2777"')
assert "#2e1065" not in s
assert s.count("#f59e0b") == 0 and s.count("#a16207") == 0 and s.count("#b45309") == 0
assert s.count("প্রতি আধা ঘণ্টায়") == 1
assert s.count("1800000") == 3

open(P, "w", encoding="utf-8").write(s)
print("OK updated", P, "bytes:", len(s))

# ---- 5. Version bump: 1.4 -> 1.5 ----
bg = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/android/app/build.gradle"
g = open(bg, encoding="utf-8").read()
assert "versionCode 5" in g and 'versionName "1.4"' in g
g = g.replace("versionCode 5", "versionCode 6").replace('versionName "1.4"', 'versionName "1.5"')
open(bg, "w", encoding="utf-8").write(g)
pj = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/package.json"
p = open(pj, encoding="utf-8").read()
assert '"version":"1.4.0"' in p
p = p.replace('"version":"1.4.0"', '"version":"1.5.0"')
open(pj, "w", encoding="utf-8").write(p)
print("OK version bumped to 1.5 (versionCode 6)")
