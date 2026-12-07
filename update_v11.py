#!/usr/bin/env python3
"""Update Online Newspaper APK www/index.html from v1.0 to v1.1.
- Fresh paper colors from getHome 2026-12-07 17:39 (no near-black left)
- Fresh 56 headlines from getHome (ids 200-255)
- Headline/section headings purple (light) / light pink (dark)
- Management removed from main app: 3 tabs only, #management hash-gated
  standalone screen, no tab/button/mention in main app.
"""
import json, re, sys

P = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/www/index.html"
s = open(P, encoding="utf-8").read()
orig = s

def must(old, new, count=1):
    global s
    assert s.count(old) == count, f"expected {count}x, found {s.count(old)}x: {old[:90]!r}"
    s = s.replace(old, new)

# ---- 1. Fresh paper colors (id -> color from getHome 2026-12-07) ----
COLORS = {
    4: "#7c3aed", 8: "#db2777", 10: "#0369a1", 18: "#0891b2",
    20: "#b45309", 34: "#c026d3", 46: "#1d4ed8", 49: "#0f766e",
    59: "#ea580c", 84: "#7c3aed", 86: "#0369a1", 87: "#1d4ed8",
}
def repl_paper(m):
    pid = int(m.group(1))
    if pid in COLORS:
        return m.group(0)[: m.group(0).rfind('"#')] + '"' + COLORS[pid] + '"' + m.group(0)[m.group(0).rfind('"', m.group(0).rfind('"#') + 1):] if False else m.group(0)
    return m.group(0)

# Simpler: operate line by line on DEFAULT_PAPERS lines
lines = s.split("\n")
changed = 0
for i, ln in enumerate(lines):
    m = re.match(r'\[(\d+),".*,"#[0-9a-f]{6}",\d\]?,?$', ln)
    if m:
        pid = int(m.group(1))
        if pid in COLORS:
            lines[i] = re.sub(r'"#[0-9a-f]{6}"', '"%s"' % COLORS[pid], ln, count=1)
            changed += 1
s = "\n".join(lines)
assert changed == 12, f"paper color changes: {changed}"
# No near-black colors may remain in the papers block
papers_block = s[s.index("var DEFAULT_PAPERS=["):s.index("];", s.index("var DEFAULT_PAPERS=["))]
for bad in ("#111827", "#0f172a", "#1f2937", "#334155"):
    assert bad not in papers_block, f"near-black {bad} still in papers"

# ---- 2. Fresh headlines (56, getHome ids 200-255) ----
HEADLINES = [
("ডেইলি বাংলাদেশ","এক সপ্তাহের মধ্যে ৫০তম বিসিএসের চূড়ান্ত ফল","https://www.daily-bangladesh.com/national/544344","2026-12-07T17:12:00.000Z"),
("চ্যানেল আই","ব্রিটিশ হাইকমিশনে মাসে ২ লাখ ৪৭ হাজার টাকা বেতনে চাকরির সুযোগ","https://www.channelionline.com/british-high-commission-dhaka-job/","2026-12-07T11:30:47.000Z"),
("Prothom Alo English","Bangladesh choose to bat first against South Africa","https://en.prothomalo.com/sports/cricket/gt5cwre432","2026-12-07T11:20:07.000Z"),
("প্রথম আলো","ডায়াবেটিসে কিডনি ক্ষতিগ্রস্ত হচ্ছে কি না, আগেভাগে বুঝবেন কীভাবে","https://www.prothomalo.com/lifestyle/health/ajwf1ffegp","2026-12-07T10:44:45.000Z"),
("বিবিসি বাংলা","কেএনএফ-এর সাথে আলোচনা কীভাবে হচ্ছে, কী জানা যাচ্ছে","https://www.bbc.com/bengali/articles/cqe9kmdy7zgxo?at_medium=RSS&at_campaign=rss","2026-12-07T10:44:45.000Z"),
("ডেইলি বাংলাদেশ","ইউপি নির্বাচনে পোস্টার নিষিদ্ধ, আচরণবিধি লঙ্ঘনে বাতিল হতে পারে প্রার্থিতা","https://www.daily-bangladesh.com/national/544343","2026-12-07T16:58:00.000Z"),
("চ্যানেল আই","এআই ব্যবহারে নিরাপত্তা ছাড়পত্র বাধ্যতামূলক করছে যুক্তরাষ্ট্র","https://www.channelionline.com/nsa-ai-cryptography-research-rules/","2026-12-07T11:22:00.000Z"),
("Prothom Alo English","Prime NOW: A new dimension to personalised digital banking","https://en.prothomalo.com/corporate/local/ox13bxqdnc","2026-12-07T10:53:00.000Z"),
("প্রথম আলো","বাংলাদেশ বংশোদ্ভূত বিগ বসের বিজয়ী রাজবীর","https://www.prothomalo.com/video/entertainment/p7epdart7f","2026-12-07T11:16:34.000Z"),
("বিবিসি বাংলা","শেখ হাসিনার দেশে ফেরার প্রশ্নে ভারতের সাথে সমঝোতায় যেতে চায় না বিএনপি সরকার","https://www.bbc.com/bengali/articles/cq8j4x44lmp1o?at_medium=RSS&at_campaign=rss","2026-12-07T05:35:13.000Z"),
("ডেইলি বাংলাদেশ","কৃষি উৎপাদন বাড়াতে তজুমদ্দিনে সাড়ে ৩ হাজার কৃষককে প্রণোদনা","https://www.daily-bangladesh.com/country/544342","2026-12-07T16:55:00.000Z"),
("চ্যানেল আই","কেন চিত্রনাট্য নির্বাচনে আমিরকে সেরা মানেন জাভেদ আখতার?","https://www.channelionline.com/javed-akhtar-praises-aamir-khans-choice-of-script/","2026-12-07T11:18:54.000Z"),
("Prothom Alo English","Banned Chhatra League blocks roads in Gopalganj by burning tyres and placing trees","https://en.prothomalo.com/bangladesh/9i82mpvphs","2026-12-07T10:40:57.000Z"),
("প্রথম আলো","গুজরাটের সংঘবদ্ধ ধর্ষণের শিকার বিলকিসের আবেদন শুনবেন সুপ্রিম কোর্ট","https://www.prothomalo.com/world/india/l8apziioiv","2026-12-07T11:15:08.000Z"),
("বিবিসি বাংলা","নেতানিয়াহু বাদ,  ইসরায়েলে সরকার গঠনের ঘোষণা আইজেনকোটের","https://www.bbc.com/bengali/articles/cmx28rx02x7zo?at_medium=RSS&at_campaign=rss","2026-12-07T03:11:34.000Z"),
("ডেইলি বাংলাদেশ","জুনিয়র বৃত্তিতে বসছে ৩ লাখ ৮১ হাজার শিক্ষার্থী, মানতে হবে যেসব নির্দেশনা","https://www.daily-bangladesh.com/education/544341","2026-12-07T16:30:00.000Z"),
("চ্যানেল আই","পৃথিবীর কাছের ব্ল্যাক হোলের নতুন প্রার্থী","https://www.channelionline.com/gaia-bh27-nearest-black-hole/","2026-12-07T11:13:56.000Z"),
("Prothom Alo English","No one will be allowed to disrupt peace in Bangladesh: PM","https://en.prothomalo.com/bangladesh/9loo01wovh","2026-12-07T09:49:41.000Z"),
("প্রথম আলো","পোষ্য কোটা বাতিল না হলে চট্টগ্রাম বিশ্ববিদ্যালয় অচল করে দেওয়ার হুমকি","https://www.prothomalo.com/bangladesh/district/scezznl17v","2026-12-07T11:10:17.000Z"),
("বিবিসি বাংলা","পত্রিকা: 'জিম্মিদের মিয়ানমারে নিয়ে গেছে কেএনএফ'","https://www.bbc.com/bengali/articles/c6y801edpk97o?at_medium=RSS&at_campaign=rss","2026-12-07T02:45:49.000Z"),
("ডেইলি বাংলাদেশ","চাঁদের বুকে একদিন","https://www.daily-bangladesh.com/science/544340","2026-12-07T16:21:00.000Z"),
("চ্যানেল আই","দুই শতকের সূর্যপুরী আমগাছ, অক্টোপাসের মতো ছড়িয়েছে দুই বিঘায়","https://www.channelionline.com/balidadangi-suryapuri-200-year-history/","2026-12-07T11:10:23.000Z"),
("Prothom Alo English","Army has full mandate to conduct operations in Chittagong Hill Tracts: Home minister","https://en.prothomalo.com/bangladesh/srjgyzi2pr","2026-12-07T09:44:25.000Z"),
("প্রথম আলো","ইউপি নির্বাচন বাধাগ্রস্ত হওয়ার শঙ্কা দেখছে না ইসি","https://www.prothomalo.com/politics/f8cafv84qh","2026-12-07T11:00:41.000Z"),
("বিবিসি বাংলা","সম্রাট শাহজাহান কীভাবে তাজমহল তৈরি করেছিলেন?","https://www.bbc.com/bengali/articles/crk53rg26y4o?at_medium=RSS&at_campaign=rss","2026-12-07T01:47:16.000Z"),
("ডেইলি বাংলাদেশ","‘হিউম্যানিটি ইন ওয়ার’ সম্মেলনে যোগ দিয়েছেন রাষ্ট্রপতি","https://www.daily-bangladesh.com/national/544339","2026-12-07T16:12:00.000Z"),
("চ্যানেল আই","সরাসরি কেপ টাউন: বাংলাদেশ-সাউথ আফ্রিকা","https://www.channelionline.com/bangladesh-south-africa-live/","2026-12-07T11:09:54.000Z"),
("Prothom Alo English","Magura bus collision: 2 drivers killed, at least 15 injured","https://en.prothomalo.com/bangladesh/local-news/qaefb6j89c","2026-12-07T09:07:54.000Z"),
("প্রথম আলো","এমি: গন্তব্যে পৌঁছানোর আগেও একটা যাত্রা থাকে","https://www.prothomalo.com/business/industry/hc2uom7rgt","2026-12-07T10:55:07.000Z"),
("বিবিসি বাংলা","কেএনএফ যেভাবে বারবার আলোচনায় এসেছে","https://www.bbc.com/bengali/articles/c9gkl2r543vgo?at_medium=RSS&at_campaign=rss","2026-12-06T06:25:58.000Z"),
("ডেইলি বাংলাদেশ","শহীদ সেনাসদস্য ফিরোজের বাড়িতে জামায়াত নেতারা, স্ত্রী-সন্তানদের সহযোগিতার আশ্বাস","https://www.daily-bangladesh.com/country/544338","2026-12-07T16:04:00.000Z"),
("চ্যানেল আই","সাতক্ষীরায় মাকে ধর্ষণের মামলায় ছেলের মৃত্যুদণ্ড","https://www.channelionline.com/son-gets-maximum-sentence-raping-mother-satkhira/","2026-12-07T10:59:48.000Z"),
("Prothom Alo English","Egrets in Sylhet: See 9 photos of the birds in search of food","https://en.prothomalo.com/photo/74yyfo9bwg","2026-12-07T08:45:56.000Z"),
("প্রথম আলো","ব্যাটিংয়ে বাংলাদেশ, একাদশে ৪ পরিবর্তন, অভিষেক রিপনের","https://www.prothomalo.com/sports/cricket/dfp74p3w10","2026-12-07T10:54:58.000Z"),
("বিবিসি বাংলা","ফায়ারিং স্কোয়াডে গুলি করে সেই নিদাল হাসানের মৃত্যুদণ্ড কার্যকর করল মার্কিন সামরিক বাহিনী","https://www.bbc.com/bengali/articles/c6wy482zl8w2o?at_medium=RSS&at_campaign=rss","2026-12-06T03:55:27.000Z"),
("ডেইলি বাংলাদেশ","সাবেক উপদেষ্টা রিজওয়ানার বাসার কাছে দুটি বিস্ফোরণ","https://www.daily-bangladesh.com/capital/544337","2026-12-07T16:00:00.000Z"),
("চ্যানেল আই","নাশকতার মামলায় সাবেক এমপি আজিজুল ৫ দিনের রিমান্ডে","https://www.channelionline.com/former-mp-azizul-5-day-remand/","2026-12-07T10:52:44.000Z"),
("Prothom Alo English","Will Pakistan finally apologise to Bangladesh over 1971?","https://en.prothomalo.com/opinion/op-ed/syufifdjbo","2026-12-07T07:43:35.000Z"),
("প্রথম আলো","ভ্রমণ পরিকল্পনা থেকে গন্তব্য: ভ্রমণের সব সমাধান দিচ্ছে প্যাক মাই ব্যাগ","https://www.prothomalo.com/business/industry/30yeplxvcx","2026-12-07T10:47:09.000Z"),
("বিবিসি বাংলা","পাকিস্তানের যে গুরুদুয়ারা প্রায় ৮০ বছর ধরে রক্ষণাবেক্ষণ করেছেন মুসলিমরা","https://www.bbc.com/bengali/articles/c62l5g24vlezo?at_medium=RSS&at_campaign=rss","2026-12-06T01:50:12.000Z"),
("ডেইলি বাংলাদেশ","তজুমদ্দিনে শান্তি ও সম্প্রীতির পক্ষে নাগরিক সমাবেশ অনুষ্ঠিত","https://www.daily-bangladesh.com/country/544336","2026-12-07T15:58:00.000Z"),
("চ্যানেল আই","হামে আরও ৩ শিশুর মৃত্যু","https://www.channelionline.com/hamidpur-3-more-children-die-1166-hospitalized/","2026-12-07T10:27:26.000Z"),
("Prothom Alo English","DNA test ‘positive’ in colleague’s rape attempt case against DNA lab employee","https://en.prothomalo.com/bangladesh/zz7cabpwpd","2026-12-07T07:18:01.000Z"),
("প্রথম আলো","দেশের পর্যটনশিল্পের সম্ভাবনা ও চ্যালেঞ্জ নিয়ে বিশেষ আলোচনা । পর্ব-০১ । ট্যুরিজম মেলা","https://www.prothomalo.com/video/f673yzntoh","2026-12-07T10:45:46.000Z"),
("বিবিসি বাংলা","ওয়ারেন বাফেটের বিনিয়োগ কৌশল কি বাংলাদেশের শেয়ারবাজারে কাজ করবে?","https://www.bbc.com/bengali/articles/cwg5rg9z2qd6o?at_medium=RSS&at_campaign=rss","2026-12-05T01:50:44.000Z"),
("ডেইলি বাংলাদেশ","স্কুল ফিডিংয়ে কমছে ঝরে পড়া শিক্ষার্থী, বদলে যাচ্ছে ভোলার চরাঞ্চলের প্রাথমিক শিক্ষা ব্যবস্থা","https://www.daily-bangladesh.com/country/544335","2026-12-07T15:52:00.000Z"),
("চ্যানেল আই","গাজাসহ ফিলিস্তিনের জন্য ৪৬০ কোটি ডলার চায় জাতিসংঘ","https://www.channelionline.com/un-humanitarian-appeal-palestine-2027/","2026-12-07T10:25:34.000Z"),
("Prothom Alo English","Sheikh Hasina said ‘let’s see what can be done’ when ex-DGFI chief sought Humam's release","https://en.prothomalo.com/bangladesh/b5xrvd9paw","2026-12-07T06:52:43.000Z"),
("প্রথম আলো","স্ত্রীর পরকীয়ায় স্বামীর অদ্ভুত প্রতিক্রিয়া, ‘ও সাথী রে’ নিয়ে বিতর্ক","https://www.prothomalo.com/entertainment/ott/1ir5x914sv","2026-12-07T10:45:00.000Z"),
("বিবিসি বাংলা","রিজাল আল-ফজর: আলজেরিয়া থেকে মুসলিম বিশ্বে দ্রুত ছড়িয়ে পড়া এই আন্দোলন কিছু দেশে কেন বিতর্কিত হয়ে উঠেছে?","https://www.bbc.com/bengali/articles/cq1md7974n27o?at_medium=RSS&at_campaign=rss","2026-12-03T10:37:09.000Z"),
("চ্যানেল আই","স্যান্ডপেপার কেলেঙ্কারির ঝড়ে ‘অসহায় লাগছে’ পন্টিংয়ের","https://www.channelionline.com/2018-south-africa-test-usman-khawaja-pat-cummins/","2026-12-07T10:23:00.000Z"),
("প্রথম আলো","মেয়ের লাশের পাশে দাঁড়িয়ে বাবা বললেন, ‘ওকে নিয়ে অনেক আশা ছিল’","https://www.prothomalo.com/bangladesh/district/8k4pcl6v4b","2026-12-07T10:42:19.000Z"),
("বিবিসি বাংলা","কেএনএফ-এর সাথে আলোচনা করতে টিম গঠন করেছে সরকার","https://www.bbc.co.uk/bengali/live/cqwy038dn6n0t?at_medium=RSS&at_campaign=rss",None),
("চ্যানেল আই","নীরব ঘাতক ‘সাকার ফিশ’, হুমকিতে জলজ জীববৈচিত্র্য","https://www.channelionline.com/invasive-sakar-fish-spreading-despite-ban/","2026-12-07T10:19:04.000Z"),
("প্রথম আলো","‘ভালো করে পরীক্ষা দাও’, ছেলেকে বলা গোলাম মোস্তফার শেষ কথা","https://www.prothomalo.com/bangladesh/district/nbth60anku","2026-12-07T10:42:10.000Z"),
("বিবিসি বাংলা","অপহৃতদের উদ্ধারে কেএনএফ-এর সাথে সরকারের আলোচনা শুরু হয়েছে","https://www.bbc.co.uk/bengali/live/cm7427p17yd7t?at_medium=RSS&at_campaign=rss",None),
]
assert len(HEADLINES) == 56, len(HEADLINES)
def js_str(x):
    return json.dumps(x, ensure_ascii=False) if x is not None else "null"
new_block = "var DEFAULT_HEADLINES=[\n" + ",\n".join(
    "[" + ",".join(js_str(v) for v in h) + "]" for h in HEADLINES) + "\n];"
start = s.index("var DEFAULT_HEADLINES=[")
end = s.index("];", start) + 2
s = s[:start] + new_block + s[end:]
must('"2026-12-07T11:17:23.555Z"', '"2026-12-07T11:31:28.616Z"')

# ---- 3. Headline colors: purple light / light pink dark ----
must(":root{--bg:#f7f4fb;--surface:#ffffff;--wash:#f1ebfa;--border:#e6ddf2;--text:#1e1033;--dim:#6d6480;--purple:#6d28d9;--pink:#db2777;--deep:#2e1065;--yellow:#facc15;--yellowtext:#3b0764}",
     ":root{--bg:#f7f4fb;--surface:#ffffff;--wash:#f1ebfa;--border:#e6ddf2;--text:#1e1033;--dim:#6d6480;--purple:#6d28d9;--pink:#db2777;--deep:#2e1065;--yellow:#facc15;--yellowtext:#3b0764;--headline:#6d28d9}")
must(".sec h2{font-size:20px;display:flex;align-items:center;gap:8px}",
     ".sec h2{font-size:20px;display:flex;align-items:center;gap:8px;color:var(--headline)}")
must(".hlist .ti{display:block;margin-top:5px;font-size:15px;font-weight:600;line-height:1.5}",
     ".hlist .ti{display:block;margin-top:5px;font-size:15px;font-weight:600;line-height:1.5;color:var(--headline)}")
must("@media(prefers-color-scheme:dark){:root{--bg:#150a26;--surface:#221340;--wash:#2e1a52;--border:#3a2566;--text:#f5f0ff;--dim:#b9aec9}",
     "@media(prefers-color-scheme:dark){:root{--bg:#150a26;--surface:#221340;--wash:#2e1a52;--border:#3a2566;--text:#f5f0ff;--dim:#b9aec9;--headline:#f9a8d4}")

# ---- 4. Management separate: 3 tabs, hide header+tabs in mgmt mode ----
must("nav.tabs .in{max-width:960px;margin:0 auto;display:grid;grid-template-columns:repeat(4,1fr)}",
     "nav.tabs .in{max-width:960px;margin:0 auto;display:grid;grid-template-columns:repeat(3,1fr)}\nbody.mgmt header,body.mgmt nav.tabs{display:none}\nbody.mgmt main{padding-bottom:24px}")
must('  <button type="button" data-view="management"><span class="ic">⚙️</span>ম্যানেজমেন্ট</button>\n', '')
must("অন্য নামে খুঁজুন, অথবা ম্যানেজমেন্ট থেকে নতুন পত্রিকা যোগ করুন।", "অন্য নামে খুঁজুন।")

# render(): hash-gated management
old_render = """function render(){
  document.querySelectorAll("nav.tabs button").forEach(function(b){b.classList.toggle("on",b.getAttribute("data-view")===view);});
  var vis=visible();
  document.getElementById("countPill").textContent=bn(vis.length)+"টি পত্রিকা একসাথে";
  if(view==="home")renderHome();
  else if(view==="headlines")renderHeadlines();
  else if(view==="favorites")renderFavorites();
  else renderManagement();
}"""
new_render = """function isMgmt(){return window.location.hash==="#management";}
function render(){
  var mgmt=isMgmt();
  document.body.classList.toggle("mgmt",mgmt);
  document.querySelectorAll("nav.tabs button").forEach(function(b){b.classList.toggle("on",!mgmt&&b.getAttribute("data-view")===view);});
  var vis=visible();
  document.getElementById("countPill").textContent=bn(vis.length)+"টি পত্রিকা একসাথে";
  if(mgmt){renderManagement();return;}
  if(view==="home")renderHome();
  else if(view==="headlines")renderHeadlines();
  else if(view==="favorites")renderFavorites();
  else renderHome();
}"""
must(old_render, new_render)

# renderManagement(): back-to-app button + wiring
must("  var h='<div class=\"mgmt-hero\">",
     "  var h='<div style=\"margin-top:16px\"><button type=\"button\" class=\"btn ghost\" id=\"backToAppBtn\">← অ্যাপে ফিরুন</button></div><div class=\"mgmt-hero\">")
must('  document.getElementById("main").innerHTML=h;\n  document.getElementById("addPaperBtn")',
     '  document.getElementById("main").innerHTML=h;\n  var bb=document.getElementById("backToAppBtn");if(bb)bb.onclick=function(){window.location.hash="";view="home";render();window.scrollTo({top:0});};\n  document.getElementById("addPaperBtn")')

# hashchange listener before final render
must("renderTicker();\nrender();",
     "window.addEventListener(\"hashchange\",function(){editId=null;confirmDeleteId=null;render();window.scrollTo({top:0});});\nrenderTicker();\nrender();")

open(P, "w", encoding="utf-8").write(s)
print("OK updated", P, "bytes:", len(s))
print("mgmt mentions outside renderManagement:", s.count("ম্যানেজমেন্ট"))
