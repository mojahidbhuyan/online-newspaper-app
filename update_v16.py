#!/usr/bin/env python3
"""Update Online Newspaper APK www/index.html from v1.5 to v1.6.
Fresh data: data-v16.json (158 headlines, fetchedAt
2026-12-07T16:09:08.000Z), built by build_data_v16.py from the
data-v15.json snapshot + 26 fresh RSS items (Prothom Alo 7,
Channel i 7, Daily Bangladesh 7 via /rss.xml - /feed now times out,
Prothom Alo English 5; BBC reachable again but not merged, TBS stale,
NTV stale, Daily Star unparseable - same pattern as v15).
- Headline sections: সর্বশেষ 54, বাংলাদেশ 20, আন্তর্জাতিক 14,
  খেলাধুলা 13, বিনোদন 14, বিজনেস ও বিজ্ঞান 19, স্বাস্থ্য 4,
  ট্রেন্ডিং-বাংলাদেশ 10, ট্রেন্ডিং-আন্তর্জাতিক 10
- 24-hour rule: 1 v15 item dropped as >24h (খেলাধুলা); oldest kept
  in সর্বশেষ is 13:52 UTC (2.3h old). Trending-Bangladesh verified:
  10/10 Bangladesh news, 0 Indian outlets.
- Papers unchanged (87); the 7 amber/yellow brand colours were
  already replaced in v14/v15 and are verified 0 again here.
Changes vs v1.5 (matches the web change of 2026-12-07 ~21:54 Dhaka,
web artifact versions v23-v26, request "সর্বশেষ শিরোনাম পিলটা
মাঝখানে (মিডলে) নিয়ে আসো"):
1. DATE PILLS ROW (.pills, header, below the date card - the APK
   equivalent of the web date-card bottom row):
   - gap 8px -> 10px vertical / 24px horizontal (web: gap-x-6
     gap-y-2.5, py-3) so the date pill and the ৮৭ পত্রিকা pill no
     longer look joined.
   - today pill (.pill): added the web date pill's shadow
     (0 8px 22px rgba(232,121,249,.4)) + ring (1px solid
     rgba(255,255,255,.5)).
   - ৮৭ pill (.pill.ghost): was translucent white bg, now the web's
     Modern Card Style gradient pill: linear-gradient(90deg,#6d28d9
     0%,#bb09f9 55%,#e855de 100%), px-3.5, font-weight 700, shadow
     (0 8px 22px rgba(187,9,249,.45)) + ring (1px solid
     rgba(255,255,255,.4)).
2. সর্বশেষ শিরোনাম HEADING (.tophead h2, home top section):
   - was a left-aligned plain bold heading (flex, gap 8px) with the
     "সব শিরোনাম" button pushed right (margin-left:auto); now a
     CENTRED Modern Card Style gradient pill, exactly the web h2:
     linear-gradient(90deg,#4c1d95 0%,#bb09f9 55%,#e855de 100%),
     rounded-full, px-4 py-1.5 (16px font), shadow
     (0 10px 26px rgba(187,9,249,.5)), ring (1px solid
     rgba(255,255,255,.4)), margin:0 auto, width:fit-content.
   - count badge (.tophead h2 .cnt): was pink bg #e879f9 + dark
     text; now translucent white bg rgba(255,255,255,.25) + white
     text + ring, exactly the web badge.
   - "সব শিরোনাম" button moved out of the h2 into a centred button
     row below it (.th-btns: flex, justify-content:center, gap 8px,
     margin-top 10px) - exactly the web's centred buttons row
     (flex flex-wrap items-center justify-center gap-2).
3. Everything else preserved from v1.5: Programming Hero colours,
   no yellow anywhere, date-card format (Hijri month name only from
   the hardcoded Bengali array - 0 "Jun"), "প্রতি আধা ঘণ্টায়
   আপডেট হয়" text, 30-min auto-refresh (1800000 x3), prune24h,
   health category, premium newspaper cards, chips top:30px,
   3 tabs only, management completely separate (deep link
   onlinenewspaper://management only), gradient newspaper launcher
   icon. The header refresh button and the "🔥 ট্রেন্ডিং শিরোনাম
   দেখুন ›" note link are unchanged.
"""
import json

P = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/www/index.html"
s = open(P, encoding="utf-8").read()

def must(old, new, count=1):
    global s
    assert s.count(old) == count, f"expected {count}x, found {s.count(old)}x: {old[:90]!r}"
    s = s.replace(old, new)

# ---- 1. Fresh headlines (158, from data-v16.json) ----
data = json.load(open("/home/hatch/workspace/online-newspaper-app-apk/data-v16.json",
                      encoding="utf-8"))
ORDER = ["সর্বশেষ", "বাংলাদেশ", "আন্তর্জাতিক", "খেলাধুলা", "বিনোদন",
         "বিজনেস ও বিজ্ঞান", "স্বাস্থ্য", "ট্রেন্ডিং-বাংলাদেশ", "ট্রেন্ডিং-আন্তর্জাতিক"]
out = []
for sec in ORDER:
    items = [h for h in data["headlines"] if h["section"] == sec]
    items.sort(key=lambda h: h.get("publishedAt") or "", reverse=True)
    out.extend(items)
assert len(out) == 158, len(out)
counts = {sec: sum(1 for h in out if h["section"] == sec) for sec in ORDER}
assert counts == {"সর্বশেষ": 54, "বাংলাদেশ": 20, "আন্তর্জাতিক": 14, "খেলাধুলা": 13,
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
assert s.count("2026-12-07T15:14:37.000Z") == 2
s = s.replace("2026-12-07T15:14:37.000Z", data["headlinesFetchedAt"])

# ---- 2. Date pills row: clear gap + gradient ৮৭ pill + ring/shadow on date pill ----
must(".pills{display:flex;flex-wrap:wrap;gap:8px;align-items:center}",
     ".pills{display:flex;flex-wrap:wrap;gap:10px 24px;align-items:center}")
must(".pill{background:#e879f9;color:#2a0a4a;border-radius:999px;padding:5px 12px;font-size:12px;font-weight:700}",
     ".pill{background:#e879f9;color:#2a0a4a;border-radius:999px;padding:5px 12px;font-size:12px;font-weight:700;box-shadow:0 8px 22px rgba(232,121,249,.4);border:1px solid rgba(255,255,255,.5)}")
must(".pill.ghost{background:rgba(255,255,255,.2);color:#fff;font-weight:600}",
     ".pill.ghost{background:linear-gradient(90deg,#6d28d9 0%,#bb09f9 55%,#e855de 100%);color:#fff;font-weight:700;padding:5px 14px;box-shadow:0 8px 22px rgba(187,9,249,.45);border:1px solid rgba(255,255,255,.4)}")

# ---- 3. সর্বশেষ শিরোনাম heading: centred gradient pill + centred button row ----
must(".tophead h2{color:#fff;font-size:19px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}",
     ".tophead h2{color:#fff;font-size:16px;display:flex;align-items:center;justify-content:center;gap:6px;margin:0 auto;width:fit-content;background:linear-gradient(90deg,#4c1d95 0%,#bb09f9 55%,#e855de 100%);border:1px solid rgba(255,255,255,.4);border-radius:999px;padding:6px 16px;box-shadow:0 10px 26px rgba(187,9,249,.5)}")
must(".tophead h2 .cnt{background:#e879f9;color:#2a0a4a;border-radius:999px;padding:2px 8px;font-size:11px;font-weight:700}",
     ".tophead h2 .cnt{background:rgba(255,255,255,.25);color:#fff;border:1px solid rgba(255,255,255,.4);border-radius:999px;padding:2px 8px;font-size:11px;font-weight:700}\n.th-btns{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:10px}")
must("h+='<section class=\"tophead\"><h2>📈 সর্বশেষ শিরোনাম <span class=\"cnt\">'+bn(S.headlines.length)+'টি</span><button type=\"button\" class=\"btn ghost\" style=\"margin-left:auto;padding:6px 14px;font-size:12px\" data-goto=\"headlines\">সব শিরোনাম ›</button></h2><div class=\"hlist\">",
     "h+='<section class=\"tophead\"><h2>📈 সর্বশেষ শিরোনাম <span class=\"cnt\">'+bn(S.headlines.length)+'টি</span></h2><div class=\"th-btns\"><button type=\"button\" class=\"btn ghost\" style=\"padding:6px 14px;font-size:12px\" data-goto=\"headlines\">সব শিরোনাম ›</button></div><div class=\"hlist\">")

# ---- 4. Final guards: v1.5 invariants preserved ----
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
# new v1.6 header/pill markers present exactly once each
assert s.count("gap:10px 24px") == 1
assert s.count("linear-gradient(90deg,#6d28d9 0%,#bb09f9 55%,#e855de 100%)") == 1
assert s.count("linear-gradient(90deg,#4c1d95 0%,#bb09f9 55%,#e855de 100%)") == 1
assert s.count(".th-btns{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:10px}") == 1
assert 'style="margin-left:auto;padding:6px 14px;font-size:12px" data-goto="headlines"' not in s

open(P, "w", encoding="utf-8").write(s)
print("OK updated", P, "bytes:", len(s))

# ---- 5. Version bump: 1.5 -> 1.6 ----
bg = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/android/app/build.gradle"
g = open(bg, encoding="utf-8").read()
assert "versionCode 6" in g and 'versionName "1.5"' in g
g = g.replace("versionCode 6", "versionCode 7").replace('versionName "1.5"', 'versionName "1.6"')
open(bg, "w", encoding="utf-8").write(g)
pj = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/package.json"
p = open(pj, encoding="utf-8").read()
assert '"version":"1.5.0"' in p
p = p.replace('"version":"1.5.0"', '"version":"1.6.0"')
open(pj, "w", encoding="utf-8").write(p)
print("OK version bumped to 1.6 (versionCode 7)")
