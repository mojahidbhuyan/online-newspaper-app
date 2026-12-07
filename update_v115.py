#!/usr/bin/env python3
"""Update Online Newspaper APK www/index.html to v1.15.

Carries the web v39 fix into the APK (user: "হ্যাঁ, v1.15 APK বানাও").
Changes vs v1.14, and ONLY these plus the fresh-data refresh:

  1. DAILY BANGLADESH TIME FIX in the APK's direct RSS refresh
     (web v39: the feed sends Dhaka wall-clock mislabeled +0000,
     so it was stored ~6h in the future):
     - New fixPubDate(dt, source): for source "ডেইলি বাংলাদেশ"
       subtract 6h (21600000 ms); for ANY source clamp a future
       publishedAt to now.
     - parseFeed() now stores fixPubDate(...) instead of the raw
       pubDate, and refreshHeadlines() clamps any future
       publishedAt in the fetched batch to now before sorting.
     - The embedded snapshot itself is already fixed server-side
       (0 future publishedAt in data-v115.json), so this only
       guards future on-device refreshes.
  2. ON-OPEN / TAB TAP / FOCUS / RESUME NOW ACTUALLY FETCHES
     (v1.14 bug, user screenshot 01:11 Dhaka: 137 headlines,
     "শেষ আপডেট: ৩৮ মিনিট আগে", while the server already had
     139 - the v1.14 maybeRefresh() 30-min gate never fired):
     - The 1800000 ms (30-min) stale gate is REMOVED. maybeRefresh()
       now refreshes on every trigger, with only a 60-second
       debounce (lastRefreshAttempt) so the focus + visibility +
       appStateChange listeners firing together do not spam the
       feeds, and the 5-min poll (300000 ms) still runs.
     - On open, tab tap, data-goto, data-hsec, focus,
       visibilitychange and Capacitor appStateChange all still
       call maybeRefresh() (same 8+ call sites as v1.14).
  3. "শেষ আপডেট" LABEL NOW SHOWS CLOCK TIME, matching the web:
     - New clockLabel(iso): Asia/Dhaka wall-clock with a Bengali
       day-part, e.g. "রাত ১২:৪২", "দুপুর ১:২২", "সকাল ৭:৩০".
     - Home note and headlines-view note now read
       "শেষ আপডেট: রাত ১২:৪২ (৩৮ মিনিট আগে)" instead of only
       "৩৮ মিনিট আগে".
  4. Fresh headlines via artifact getHome AFTER refreshHeadlines,
     2026-12-08 01:22 Dhaka (137 headlines, fetchedAt
     2026-12-07T19:22:30.576Z; refreshHeadlines returned count 137).
  5. Version bump: versionCode 16, versionName 1.15,
     package.json 1.15.0.
No other design/layout/colour/text/feature change. Inner scroll on
the home সর্বশেষ box, fixed single top margin and dark chips panel
are preserved exactly as v1.14. The সব tab (v1.14) is unchanged.
"""
import json
import re

P = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/www/index.html"
s = open(P, encoding="utf-8").read()

def js_str(x):
    return json.dumps(x, ensure_ascii=False) if x is not None else "null"

data = json.load(open("/home/hatch/workspace/online-newspaper-app-apk/data-v115.json",
                      encoding="utf-8"))
assert data["headlinesFetchedAt"] == "2026-12-07T19:22:30.576Z", data["headlinesFetchedAt"]

# ---- 0. Paper colours: replace the 7 amber/yellow brand colours ----
AMBER = {"#f59e0b": {17: "#d946ef", 69: "#7c3aed"},
         "#b45309": {20: "#7c3aed", 28: "#c026d3", 71: "#d946ef"},
         "#a16207": {42: "#d946ef", 72: "#c026d3"}}
for p in data["papers"]:
    c = p["color"].lower()
    if c in AMBER:
        assert p["id"] in AMBER[c], p
        p["color"] = AMBER[c][p["id"]]
assert not any(p["color"].lower() in AMBER for p in data["papers"])
assert len(data["papers"]) == 87

# ---- 1. Fresh headlines (137) ----
ORDER = ["সর্বশেষ", "বাংলাদেশ", "আন্তর্জাতিক", "খেলাধুলা", "বিনোদন",
         "বিজনেস ও বিজ্ঞান", "স্বাস্থ্য", "ট্রেন্ডিং-বাংলাদেশ", "ট্রেন্ডিং-আন্তর্জাতিক"]
out = []
for sec in ORDER:
    items = [h for h in data["headlines"] if h["section"] == sec]
    items.sort(key=lambda h: h.get("publishedAt") or "", reverse=True)
    out.extend(items)
assert len(out) == 137, len(out)
counts = {sec: sum(1 for h in out if h["section"] == sec) for sec in ORDER}
assert counts == {"সর্বশেষ": 46, "বাংলাদেশ": 20, "আন্তর্জাতিক": 5, "খেলাধুলা": 20,
                  "বিনোদন": 14, "বিজনেস ও বিজ্ঞান": 13, "স্বাস্থ্য": 4,
                  "ট্রেন্ডিং-বাংলাদেশ": 10, "ট্রেন্ডিং-আন্তর্জাতিক": 5}, counts
BAD = ["আনন্দবাজার", "anandabazar", "abp", "thewall", "কলকাতা",
       "kolkata", "পশ্চিমবঙ্গ", "west bengal"]
for h in out:
    if h["section"] == "ট্রেন্ডিং-বাংলাদেশ":
        blob = (h["source"] + " " + h["title"]).lower()
        assert not any(b in blob for b in BAD), f"Indian item in Trending-BD: {h}"
from datetime import datetime, timezone
now = datetime.now(timezone.utc)
for h in out:
    pa = h.get("publishedAt")
    assert pa, f"headline without publishedAt: {h}"
    dt = datetime.fromisoformat(pa.replace("Z", "+00:00"))
    assert dt <= now, f"future headline kept: {h}"
    age = (now - dt).total_seconds() / 3600
    assert age <= 24, f"stale headline kept: {age:.1f}h {h}"
# Deduped সব count (same rule as JS allHeadlines: by URL, specific-category
# copy wins over সর্বশেষ/ট্রেন্ডিং copies).
CATSECTIONS = ["বাংলাদেশ", "আন্তর্জাতিক", "খেলাধুলা", "বিনোদন",
               "বিজনেস ও বিজ্ঞান", "স্বাস্থ্য"]
best = {}
for h in out:
    k = h["url"] or (h["title"] + "|" + h["source"])
    cur = best.get(k)
    if not cur:
        best[k] = h
    elif (h["section"] in CATSECTIONS) and (cur["section"] not in CATSECTIONS):
        best[k] = h
    elif (h["section"] in CATSECTIONS) == (cur["section"] in CATSECTIONS) \
            and (h.get("publishedAt") or "") > (cur.get("publishedAt") or ""):
        best[k] = h
DEDUPED = len(best)
assert DEDUPED == 108, DEDUPED
assert sum(1 for h in best.values() if h["section"] in CATSECTIONS) == 76

# ---- 2. Fresh papers (87) ----
CATS = ["জাতীয় দৈনিক", "অনলাইন পোর্টাল", "ইংরেজি পত্রিকা", "টিভি নিউজ",
        "আঞ্চলিক পত্রিকা", "ই-পেপার"]
papers_block = ("var DEFAULT_PAPERS=[\n" + ",\n".join(
    "[" + ",".join(js_str(v) for v in
                   (p["id"], p["nameBn"], p["nameEn"], p["url"],
                    CATS.index(p["category"]), p.get("language") or "বাংলা",
                    p["color"], 1 if p.get("featured") else 0)) + "]"
    for p in sorted(data["papers"], key=lambda p: p["id"])) + "\n];")
start = s.index("var DEFAULT_PAPERS=[")
end = s.index("];", start) + 2
s = s[:start] + papers_block + s[end:]

# ---- 3. Fresh headlines block ----
new_block = ("// [source, title, url, publishedAt, section]\n"
             "var DEFAULT_HEADLINES=[\n" + ",\n".join(
    "[" + ",".join(js_str(v) for v in
                   (h["source"], h["title"], h["url"], h["publishedAt"], h["section"])) + "]"
    for h in out) + "\n];")
start = s.index("// [source, title, url, publishedAt, section]\nvar DEFAULT_HEADLINES=[")
end = s.index("];", start) + 2
s = s[:start] + new_block + s[end:]

# fetchedAt -> fresh snapshot time (2 occurrences of the v1.14 timestamp)
assert s.count("2026-12-07T18:32:32.179Z") == 2, s.count("2026-12-07T18:32:32.179Z")
s = s.replace("2026-12-07T18:32:32.179Z", data["headlinesFetchedAt"])

# ---- 4. Important Links data (115, unchanged content, refreshed) ----
links = sorted(data["links"], key=lambda l: l["sortOrder"])
assert len(links) == 115, len(links)
assert sum(1 for l in links if l.get("logoFile")) == 114
assert sum(1 for l in links if not l.get("logoFile")) == 1
assert [l["id"] for l in links if not l.get("logoFile")] == [53]
assert sum(1 for l in links if l.get("hidden")) == 0
LINK_CATS = data["linkCategories"]
assert len(LINK_CATS) == 24
links_block = ("var LINK_CATS=" + json.dumps(LINK_CATS, ensure_ascii=False) + ";\n"
               "// [id, title, description, url, category, logoFile]\n"
               "var DEFAULT_LINKS=[\n" + ",\n".join(
    "[" + ",".join(js_str(v) for v in
                   (l["id"], l["title"], l["description"], l["url"],
                    l["category"], l.get("logoFile") or "")) + "]"
    for l in links) + "\n];")
start = s.index("var LINK_CATS=")
end = s.index("];", s.index("var DEFAULT_LINKS=[", start)) + 2
s = s[:start] + links_block + s[end:]

# ---- 5. DAILY BANGLADESH TIME FIX in parseFeed + refresh clamp ----
old_push = ('      if(t&&l)out.push({source:source,title:t.textContent.trim(),url:l.textContent.trim(),publishedAt:d?new Date(d.textContent).toISOString():null});')
assert s.count(old_push) == 1, s.count(old_push)
new_push = ('      if(t&&l)out.push({source:source,title:t.textContent.trim(),url:l.textContent.trim(),publishedAt:fixPubDate(d?new Date(d.textContent):null,source)});')
s = s.replace(old_push, new_push)
old_pf = "function parseFeed(xml,source){"
assert s.count(old_pf) == 1, s.count(old_pf)
fix_fn = ('// Daily Bangladesh sends Dhaka wall-clock mislabeled +0000, so it\n'
          '// arrived ~6h in the future. Shift it back 6h, and clamp any\n'
          '// future publishedAt (any source) to now, like the web v39 fix.\n'
          'function fixPubDate(dt,source){if(!dt||isNaN(dt.getTime()))return null;\n'
          '  if(source==="ডেইলি বাংলাদেশ")dt=new Date(dt.getTime()-21600000);\n'
          '  var now=new Date();if(dt>now)dt=now;return dt.toISOString();}\n'
          'function parseFeed(xml,source){')
s = s.replace(old_pf, fix_fn)
# Defensive clamp in refreshHeadlines before sorting the fetched batch.
old_sort = '    res.got.sort(function(a,b){return new Date(b.publishedAt||0)-new Date(a.publishedAt||0);});'
assert s.count(old_sort) == 1, s.count(old_sort)
new_sort = ('    res.got.forEach(function(x){if(x.publishedAt&&new Date(x.publishedAt)>new Date())x.publishedAt=new Date().toISOString();});\n'
            '    res.got.sort(function(a,b){return new Date(b.publishedAt||0)-new Date(a.publishedAt||0);});')
s = s.replace(old_sort, new_sort)

# ---- 6. CLOCK LABEL: "শেষ আপডেট: রাত ১২:৪২ (৩৮ মিনিট আগে)" ----
old_rel = 'function rel(iso){if(!iso)return"";var d=Date.now()-new Date(iso).getTime();var m=Math.floor(d/60000);if(m<1)return"এইমাত্র";if(m<60)return bn(m)+" মিনিট আগে";var h=Math.floor(m/60);if(h<24)return bn(h)+" ঘণ্টা আগে";return bn(Math.floor(h/24))+" দিন আগে";}'
assert s.count(old_rel) == 1, s.count(old_rel)
clock_fn = (old_rel + '\n'
            'function clockLabel(iso){if(!iso)return"";try{var parts=new Intl.DateTimeFormat("en-GB",{timeZone:"Asia/Dhaka",hour:"numeric",minute:"2-digit",hourCycle:"h23"}).formatToParts(new Date(iso));var hh=0,mm="00";parts.forEach(function(p){if(p.type==="hour")hh=+p.value;if(p.type==="minute")mm=p.value;});var part=hh<4?"রাত":hh<6?"ভোর":hh<12?"সকাল":hh<16?"দুপুর":hh<18?"বিকেল":hh<20?"সন্ধ্যা":"রাত";var h12=hh%12;if(h12===0)h12=12;var mmBn=mm.replace(/[0-9]/g,function(d){return "০১২৩৪৫৬৭৮৯"[+d];});return part+" "+bn(h12)+":"+mmBn;}catch(e){return"";}}')
s = s.replace(old_rel, clock_fn)
# Index-based replaces (the file text has \' escapes, so match the
# rel(...) token after each label instead of the escaped quotes).
_rel_tok = "rel(S.headlinesFetchedAt)"
_clock_expr = 'clockLabel(S.headlinesFetchedAt)+" ("+rel(S.headlinesFetchedAt)+")"'
_i = s.index("শিরোনাম আপডেট: ")
_j = s.index(_rel_tok, _i)
s = s[:_j] + _clock_expr + s[_j + len(_rel_tok):]
_i = s.index("শেষ আপডেট: ")
_j = s.index(_rel_tok, _i)
s = s[:_j] + _clock_expr + s[_j + len(_rel_tok):]
assert s.count("clockLabel(S.headlinesFetchedAt)") == 2

# ---- 7. REMOVE THE 30-MIN GATE: refresh on every trigger (60s debounce) ----
old_gate = "function maybeRefresh(){if(S.headlinesFetchedAt&&(Date.now()-new Date(S.headlinesFetchedAt).getTime()>1800000))refreshHeadlines(true);}"
assert s.count(old_gate) == 1, s.count(old_gate)
new_gate = ("function maybeRefresh(){var now=Date.now();if(now-lastRefreshAttempt<60000)return;lastRefreshAttempt=now;refreshHeadlines(true);}")
s = s.replace(old_gate, new_gate)
old_ref = "var refreshing=false;"
assert s.count(old_ref) == 1, s.count(old_ref)
s = s.replace(old_ref, "var refreshing=false;\nvar lastRefreshAttempt=0;")

# ---- 8. Guards: v1.14 invariants preserved + new v1.15 checks ----
assert s.count("position:sticky") == 0, "no sticky element left"
assert s.count('class="safearea"') == 1
assert s.count('class="saspacer"') == 1
assert s.count("z-index:9999") == 1
assert s.count("max(calc(env(safe-area-inset-top,0px) + .75rem),2.75rem)") == 2
assert "calc(12px + env(safe-area-inset-top))" not in s
assert "paddingTop" not in s
assert "linear-gradient(120deg,#7c3aed,#e855de)" not in s
assert s.count("linear-gradient(150deg,#14082b 0%,#0c0518 58%,#1a0b31 100%)") == 1
assert s.count("overflow-y:auto") == 1  # inner scroll still exactly one container
assert s.count("max-height:288px") == 1
assert s.count("overscroll-behavior:contain") == 1
assert s.count(".tophead .hlist{background:#1a0d38;margin-top:12px;max-height:288px;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch}") == 1
assert s.count("padding:0 16px 128px") == 1
assert s.count("touch-action:pan-y") == 2
assert "top:30px" not in s
assert not re.search(r"(html|body)\{[^}]*overflow\s*:\s*hidden", s), "page overflow hidden!"
assert not re.search(r"(?<![a-z-])height\s*:\s*100(?:vh|%|dvh)", s), "page fixed height!"
for bad in ["#facc15", "#3b0764", "#fde68a", "rgba(250,204,21", "Jun", "June",
            "২৬ জুন", "HIJRI_ORD", "hijriOrd", "dc-hijri-ord", "dc-note",
            "হিজরি ৬ষ্ঠ", "প্রতি ঘণ্টায়",
            'data-view="favorites"', "renderFavorites", "পছন্দের</button>",
            "position:sticky;top:30px", "rgba(12,5,24,.94)"]:
    assert bad not in s, f"leftover {bad!r} in index.html"
assert s.count("প্রতি আধা ঘণ্টায়") == 1
assert s.count("1800000") == 0, "30-min stale gate must be gone"
assert s.count("gap:10px 24px") == 1
assert s.count(".th-btns{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:10px}") == 1
assert s.count('data-view="links"') == 1
assert s.count("গুরুত্বপূর্ণ লিংক") >= 2
assert s.count("DEFAULT_LINKS=[") == 1
assert s.count("s2/favicons?domain=") == 1
# সব tab present (v1.14, unchanged)
assert '"সব"' in s and 'var HSECTIONS=["সব","সর্বশেষ"' in s
assert s.count("function allHeadlines()") == 1
assert s.count('data-hsec="সব"') == 1
assert s.count(".hlist .hcat{") == 1
assert s.count('counts["সব"]=allHeadlines().length;') == 1
assert 'hsection==="সব"?allHeadlines()' in s
assert s.count('headlineHTML(x,hsection==="সব")') == 1
assert 'var hsection="ট্রেন্ডিং-বাংলাদেশ";' in s
assert s.count('data-hsec="ট্রেন্ডিং-বাংলাদেশ"') >= 2
assert s.count("🔥 ট্রেন্ডিং শিরোনাম") >= 2
# Polling + new refresh logic
assert s.count("function maybeRefresh()") == 1
assert s.count("300000") == 1  # 5-min poll
assert s.count("maybeRefresh();") >= 8  # poll + focus + visibility + appState + nav + goto + hsec + open
assert 'window.addEventListener("focus",function(){maybeRefresh();});' in s
assert "setInterval(function(){renderDateCard();maybeRefresh();},300000);" in s
assert s.count("var lastRefreshAttempt=0;") == 1
assert s.count("60000") == 4  # rel() minutes + renderDateCard poll + 21600000 (6h) + 60s debounce
assert "lastRefreshAttempt<60000" in s
# Daily Bangladesh fix + clock label
assert s.count("function fixPubDate(") == 1
assert s.count("21600000") == 1  # 6h shift, Daily Bangladesh only
assert s.count("function clockLabel(") == 1
assert 'clockLabel(S.headlinesFetchedAt)' in s
assert s.count('clockLabel(S.headlinesFetchedAt)') == 2  # home note + headlines note

# ---- 9. Version bump to 1.15 ----
bg = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/android/app/build.gradle"
g = open(bg, encoding="utf-8").read()
assert "versionCode 15" in g and 'versionName "1.14"' in g
g = g.replace("versionCode 15", "versionCode 16").replace('versionName "1.14"', 'versionName "1.15"')
open(bg, "w", encoding="utf-8").write(g)
pj = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/package.json"
p = open(pj, encoding="utf-8").read()
assert '"version":"1.14.0"' in p
p = p.replace('"version":"1.14.0"', '"version":"1.15.0"')
open(pj, "w", encoding="utf-8").write(p)

open(P, "w", encoding="utf-8").write(s)
print("OK updated", P, "bytes:", len(s))
print(f"OK v1.15 (versionCode 16): Daily Bangladesh -6h fix + no 30-min gate + clock label, {len(out)} headlines, সব deduped {DEDUPED}")
