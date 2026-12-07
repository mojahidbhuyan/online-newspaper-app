#!/usr/bin/env python3
"""Update Online Newspaper APK www/index.html to v1.14.

Snapshot-only from the current web state (artifact anlaain-ptrikaa-ayaap,
live v38, the সব শিরোনাম + auto-update fix). Changes vs v1.13, and ONLY
these plus the fresh-data refresh:

  1. 'সব শিরোনাম' NOW OPENS A 'সব' TAB (web v38, user: "'সব শিরোনাম'
     সেকশনে ক্লিক করলে আসে না কেনো সবগুলো একসাথে?"):
     - HSECTIONS gains "সব" as the first chip in the headlines view.
     - Home "সব শিরোনাম ›" button: data-goto="headlines" ->
       data-hsec="সব", so it opens the headlines view with the সব tab
       active (same wiring as the 🔥 ট্রেন্ডিং শিরোনাম button).
     - সব list = ALL headlines from every section together in one
       list, deduped by URL (107 unique in this snapshot; the web
       probe saw 108 on its snapshot), newest first. When the same
       story exists in several sections, the copy from a specific
       category (বাংলাদেশ/আন্তর্জাতিক/খেলাধুলা/বিনোদন/বিজনেস ও
       বিজ্ঞান/স্বাস্থ্য) wins over সর্বশেষ/ট্রেন্ডিং copies, so the
       category label beside each headline is meaningful.
     - Each সব item shows its category name beside it
       (<span class="hcat">section</span>, purple #7c3aed pill,
       same style family as the pink .src source pill).
     - সব chip is active with the deduped count.
     - Default headlines tab stays ট্রেন্ডিং-বাংলাদেশ (v1.10); সব is
       reached via the সব শিরোনাম button or its chip.
  2. HEADLINES + CATEGORIES NOW UPDATE IN THE OPEN APP (web v38,
     user: "আপডেট হয় না কেনো? ক্যাটাগরি গুলোও আপডেট হয় না। তুমি না
     আধা ঘন্টা পরে পরে আপডেট দাও"):
     - New maybeRefresh(): refreshes (quiet RSS refresh) only when
       the cached headlines are older than 30 min (1800000 ms).
     - Poll every 5 min: setInterval(renderDateCard + maybeRefresh,
       300000) replaces the old 30-min unconditional interval.
     - On focus: window "focus" listener + visibilitychange +
       Capacitor appStateChange all call maybeRefresh().
     - On tab tap: bottom-nav tab clicks, data-goto clicks and
       data-hsec clicks all call maybeRefresh().
     - On open: maybeRefresh() runs once after the initial render,
       so a stale (>30m) cache refreshes as soon as the app opens.
     - Server cron stays interval@30m (web side); the APK has no
       server, so its update source remains the RSS refresh, exactly
       as v1.0-v1.13. Category counts are recomputed from S.headlines
       on every render, so they move whenever a refresh/prune lands.
  3. Fresh headlines via artifact getHome AFTER refreshHeadlines,
     2026-12-08 00:32 Dhaka (137 headlines, fetchedAt
     2026-12-07T18:32:32.179Z; refreshHeadlines returned count 137).
  4. Version bump: versionCode 15, versionName 1.14,
     package.json 1.14.0.
No other design/layout/colour/text/feature change. Inner scroll on
the home সর্বশেষ box, fixed single top margin and dark chips panel
are preserved exactly as v1.13.
"""
import json
import re

P = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/www/index.html"
s = open(P, encoding="utf-8").read()

def js_str(x):
    return json.dumps(x, ensure_ascii=False) if x is not None else "null"

data = json.load(open("/home/hatch/workspace/online-newspaper-app-apk/data-v114.json",
                      encoding="utf-8"))
assert data["headlinesFetchedAt"] == "2026-12-07T18:32:32.179Z", data["headlinesFetchedAt"]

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
assert counts == {"সর্বশেষ": 45, "বাংলাদেশ": 20, "আন্তর্জাতিক": 7, "খেলাধুলা": 17,
                  "বিনোদন": 13, "বিজনেস ও বিজ্ঞান": 14, "স্বাস্থ্য": 4,
                  "ট্রেন্ডিং-বাংলাদেশ": 10, "ট্রেন্ডিং-আন্তর্জাতিক": 7}, counts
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
    age = (now - datetime.fromisoformat(pa.replace("Z", "+00:00"))).total_seconds() / 3600
    assert age <= 24, f"stale headline kept: {age:.1f}h {h}"
# Deduped সব count (same rule as the JS allHeadlines below: by URL,
# specific-category copy wins over সর্বশেষ/ট্রেন্ডিং copies).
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
assert DEDUPED == 107, DEDUPED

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

# fetchedAt -> fresh snapshot time (2 occurrences of the v1.13 timestamp)
assert s.count("2026-12-07T18:13:38.242Z") == 2, s.count("2026-12-07T18:13:38.242Z")
s = s.replace("2026-12-07T18:13:38.242Z", data["headlinesFetchedAt"])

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

# ---- 5. সব TAB: HSECTIONS + allHeadlines() + category badge ----
old_hsec = 'var HSECTIONS=["সর্বশেষ","বাংলাদেশ","আন্তর্জাতিক","খেলাধুলা","বিনোদন","বিজনেস ও বিজ্ঞান","স্বাস্থ্য","ট্রেন্ডিং-বাংলাদেশ","ট্রেন্ডিং-আন্তর্জাতিক"];'
assert s.count(old_hsec) == 1, s.count(old_hsec)
new_hsec = ('var HSECTIONS=["সব","সর্বশেষ","বাংলাদেশ","আন্তর্জাতিক","খেলাধুলা","বিনোদন",'
            '"বিজনেস ও বিজ্ঞান","স্বাস্থ্য","ট্রেন্ডিং-বাংলাদেশ","ট্রেন্ডিং-আন্তর্জাতিক"];\n'
            'var CATSECTIONS=["বাংলাদেশ","আন্তর্জাতিক","খেলাধুলা","বিনোদন","বিজনেস ও বিজ্ঞান","স্বাস্থ্য"];\n'
            '// সব tab: every headline from every section in one list, deduped by URL.\n'
            '// A specific-category copy wins over a সর্বশেষ/ট্রেন্ডিং copy, so the\n'
            '// category label beside each headline is meaningful.\n'
            'function allHeadlines(){var best={};\n'
            '  S.headlines.forEach(function(x){var k=x.url||(x.title+"|"+x.source);var cur=best[k];\n'
            '    if(!cur){best[k]=x;return;}\n'
            '    var curSpec=CATSECTIONS.indexOf(cur.section)>=0,newSpec=CATSECTIONS.indexOf(x.section)>=0;\n'
            '    if(newSpec&&!curSpec)best[k]=x;\n'
            '    else if(newSpec===curSpec&&new Date(x.publishedAt||0)>new Date(cur.publishedAt||0))best[k]=x;});\n'
            '  var out=[];for(var k in best)out.push(best[k]);\n'
            '  out.sort(function(a,b){return new Date(b.publishedAt||0)-new Date(a.publishedAt||0);});\n'
            '  return out;}')
s = s.replace(old_hsec, new_hsec)

# Category badge CSS next to the .src source pill.
old_src = '.hlist .src{display:inline-block;background:#e879f9;color:#2a0a4a;border-radius:999px;padding:2px 9px;font-size:11px;font-weight:700}'
assert s.count(old_src) == 1, s.count(old_src)
s = s.replace(old_src, old_src + '\n.hlist .hcat{display:inline-block;background:#7c3aed;color:#fff;border-radius:999px;padding:2px 9px;font-size:11px;font-weight:700;margin-left:6px}')

# headlineHTML gains an optional showCat flag for the সব list.
old_hh = ('function headlineHTML(h){\n'
          '  return \'<a href="javascript:void(0)" data-headline="\'+esc(h.url)+\'"><span class="src">\'+esc(h.source)+\'</span>\'+(h.publishedAt?\'<span class="tm">\'+rel(h.publishedAt)+\'</span>\':\'\')+\'<span class="ti">\'+esc(h.title)+\'</span></a>\';\n'
          '}')
assert s.count(old_hh) == 1, s.count(old_hh)
new_hh = ('function headlineHTML(h,showCat){\n'
          '  return \'<a href="javascript:void(0)" data-headline="\'+esc(h.url)+\'"><span class="src">\'+esc(h.source)+\'</span>\'+(showCat?\'<span class="hcat">\'+esc(h.section)+\'</span>\':\'\')+(h.publishedAt?\'<span class="tm">\'+rel(h.publishedAt)+\'</span>\':\'\')+\'<span class="ti">\'+esc(h.title)+\'</span></a>\';\n'
          '}')
s = s.replace(old_hh, new_hh)

# Home "সব শিরোনাম ›" button now opens the সব tab directly.
old_btn = '<button type="button" class="btn ghost" style="padding:6px 14px;font-size:12px" data-goto="headlines">সব শিরোনাম ›</button>'
assert s.count(old_btn) == 1, s.count(old_btn)
new_btn = '<button type="button" class="btn ghost" style="padding:6px 14px;font-size:12px" data-hsec="সব">সব শিরোনাম ›</button>'
s = s.replace(old_btn, new_btn)

# renderHeadlines: সব count + সব list (deduped, category badge per item).
old_rh = ('  var counts={};HSECTIONS.forEach(function(s){counts[s]=0;});S.headlines.forEach(function(x){if(counts[x.section]!==undefined)counts[x.section]++;});\n'
          '  var list=S.headlines.filter(function(x){return x.section===hsection;});')
assert s.count(old_rh) == 1, s.count(old_rh)
new_rh = ('  var counts={};HSECTIONS.forEach(function(s){counts[s]=0;});S.headlines.forEach(function(x){if(counts[x.section]!==undefined)counts[x.section]++;});\n'
          '  counts["সব"]=allHeadlines().length;\n'
          '  var list=hsection==="সব"?allHeadlines():S.headlines.filter(function(x){return x.section===hsection;});')
s = s.replace(old_rh, new_rh)
old_list = "  else{h+='<div class=\"hlist\">'+list.map(headlineHTML).join(\"\")+'</div>';}"
assert s.count(old_list) == 1, s.count(old_list)
new_list = ("  else{h+='<div class=\"hlist\">'+list.map(function(x){return headlineHTML(x,hsection===\"সব\");}).join(\"\")+'</div>';}")
s = s.replace(old_list, new_list)

# ---- 6. AUTO-UPDATE: 5-min poll + focus + tab tap, stale (>30m) only ----
old_poll = "setInterval(function(){renderDateCard();refreshHeadlines(true);},1800000);"
assert s.count(old_poll) == 1, s.count(old_poll)
new_poll = ("function maybeRefresh(){if(S.headlinesFetchedAt&&(Date.now()-new Date(S.headlinesFetchedAt).getTime()>1800000))refreshHeadlines(true);}\n"
            "setInterval(function(){renderDateCard();maybeRefresh();},300000);\n"
            "window.addEventListener(\"focus\",function(){maybeRefresh();});")
s = s.replace(old_poll, new_poll)
old_vis = 'document.addEventListener("visibilitychange",function(){if(!document.hidden&&S.headlinesFetchedAt&&(Date.now()-new Date(S.headlinesFetchedAt).getTime()>1800000))refreshHeadlines(true);});'
assert s.count(old_vis) == 1, s.count(old_vis)
s = s.replace(old_vis, 'document.addEventListener("visibilitychange",function(){if(!document.hidden)maybeRefresh();});')
old_app = 'Capacitor.Plugins.App.addListener("appStateChange",function(st){if(st&&st.isActive&&S.headlinesFetchedAt&&(Date.now()-new Date(S.headlinesFetchedAt).getTime()>1800000))refreshHeadlines(true);});'
assert s.count(old_app) == 1, s.count(old_app)
s = s.replace(old_app, 'Capacitor.Plugins.App.addListener("appStateChange",function(st){if(st&&st.isActive)maybeRefresh();});')
# On tab tap: bottom-nav clicks refresh if stale.
old_nav = '  b.onclick=function(){view=b.getAttribute("data-view");editId=null;confirmDeleteId=null;render();window.scrollTo({top:0});};'
assert s.count(old_nav) == 1, s.count(old_nav)
s = s.replace(old_nav, '  b.onclick=function(){view=b.getAttribute("data-view");editId=null;confirmDeleteId=null;render();window.scrollTo({top:0});maybeRefresh();};')
# data-goto / data-hsec clicks (incl. সব শিরোনাম button) refresh if stale.
old_goto = '  var g=t.closest("[data-goto]");if(g){view=g.getAttribute("data-goto");render();window.scrollTo({top:0});return;}'
assert s.count(old_goto) == 1, s.count(old_goto)
s = s.replace(old_goto, '  var g=t.closest("[data-goto]");if(g){view=g.getAttribute("data-goto");render();window.scrollTo({top:0});maybeRefresh();return;}')
old_hs = '  var hs=t.closest("[data-hsec]");if(hs){hsection=hs.getAttribute("data-hsec");view="headlines";render();window.scrollTo({top:0});return;}'
assert s.count(old_hs) == 1, s.count(old_hs)
s = s.replace(old_hs, '  var hs=t.closest("[data-hsec]");if(hs){hsection=hs.getAttribute("data-hsec");view="headlines";render();window.scrollTo({top:0});maybeRefresh();return;}')
# On open: refresh once if the embedded cache is already stale.
old_init = "renderTicker();\nrender();"
assert s.count(old_init) == 1, s.count(old_init)
s = s.replace(old_init, "renderTicker();\nrender();\nmaybeRefresh();")

# ---- 7. Guards: v1.13 invariants preserved + new সব / polling checks ----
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
assert s.count("1800000") == 1  # stale threshold, inside maybeRefresh() only
assert s.count("gap:10px 24px") == 1
assert s.count(".th-btns{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:10px}") == 1
assert s.count('data-view="links"') == 1
assert s.count("গুরুত্বপূর্ণ লিংক") >= 2
assert s.count("DEFAULT_LINKS=[") == 1
assert s.count("s2/favicons?domain=") == 1
# সব tab present
assert '"সব"' in s and 'var HSECTIONS=["সব","সর্বশেষ"' in s
assert s.count("function allHeadlines()") == 1
assert s.count('data-hsec="সব"') == 1  # home "সব শিরোনাম ›" button (chips are rendered dynamically)
assert s.count(".hlist .hcat{") == 1
assert s.count("counts[\"সব\"]=allHeadlines().length;") == 1
assert 'hsection==="সব"?allHeadlines()' in s
assert s.count('headlineHTML(x,hsection==="সব")') == 1
assert 'var hsection="ট্রেন্ডিং-বাংলাদেশ";' in s  # default tab unchanged
# Trending present in both places
assert s.count('data-hsec="ট্রেন্ডিং-বাংলাদেশ"') >= 2
assert s.count("🔥 ট্রেন্ডিং শিরোনাম") >= 2
# Polling present
assert s.count("function maybeRefresh()") == 1
assert s.count("300000") == 1  # 5-min poll
assert s.count("maybeRefresh();") >= 8  # poll + focus + visibility + appState + nav + goto + hsec + open
assert 'window.addEventListener("focus",function(){maybeRefresh();});' in s
assert "setInterval(function(){renderDateCard();maybeRefresh();},300000);" in s

# ---- 8. Version bump to 1.14 ----
bg = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/android/app/build.gradle"
g = open(bg, encoding="utf-8").read()
assert "versionCode 14" in g and 'versionName "1.13"' in g
g = g.replace("versionCode 14", "versionCode 15").replace('versionName "1.13"', 'versionName "1.14"')
open(bg, "w", encoding="utf-8").write(g)
pj = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/package.json"
p = open(pj, encoding="utf-8").read()
assert '"version":"1.13.0"' in p
p = p.replace('"version":"1.13.0"', '"version":"1.14.0"')
open(pj, "w", encoding="utf-8").write(p)

open(P, "w", encoding="utf-8").write(s)
print("OK updated", P, "bytes:", len(s))
print(f"OK v1.14 (versionCode 15): সব tab (deduped {DEDUPED}) + 5-min auto-update poll, 137 headlines")
