#!/usr/bin/env python3
"""Update Online Newspaper APK www/index.html from v1.6 to v1.7.
Fresh data: data-v17.json (155 headlines, fetchedAt
2026-12-07T16:12:28.296Z, from artifact getHome AFTER refreshHeadlines
returned 155), 87 papers, 115 important links.
- Headline sections: সর্বশেষ 50, বাংলাদেশ 20, আন্তর্জাতিক 16,
  খেলাধুলা 19, বিনোদন 9, বিজনেস ও বিজ্ঞান 17, স্বাস্থ্য 4,
  ট্রেন্ডিং-বাংলাদেশ 10, ট্রেন্ডিং-আন্তর্জাতিক 10 (155 total).
  বিনোদন is 9 (was 14 in v1.6) - the server returned 9; reported
  honestly, not topped up. 24-hour rule: 0 items older than 24h.
  Trending-Bangladesh verified: 10/10 Bangladesh news, 0 Indian outlets.
- Papers: same 87; the live server data still carries the 7 amber/yellow
  brand colours, replaced here exactly as in v14-v16 (ids 17, 20, 28,
  42, 69, 71, 72).
NEW in v1.7 (matches the web change of 2026-12-07 ~22:09 Dhaka,
verified by artifact inspection ac6f77cd):
- Bottom tab ❤️ পছন্দের is REPLACED by 🔗 গুরুত্বপূর্ণ লিংক
  (data-view="links"). Tabs are now: পত্রিকা / শিরোনাম / গুরুত্বপূর্ণ লিংক.
- Important Links view (renderLinks): gradient header panel with
  "গুরুত্বপূর্ণ লিংক" + "১১৫টি" pill + subtitle; search box
  ("লিংকের নাম লিখে খুঁজুন… যেমন: পাসপোর্ট"); category chips
  (সবগুলো first, then categories by count desc, each with count pill);
  default view groups links by category with section headers + counts,
  cards stacked below (1 column mobile, 2 columns >=640px); search or
  a specific category shows a flat list. Each card: Modern Card Style
  dark gradient, pink-violet top accent bar, white round 64px logo tile,
  bold title, max 2-line description, pink category pill, domain pill,
  chevron; whole card opens the site directly (Capacitor Browser).
- Logos: the web app bundles 58 local logo files copied from
  https://itlancerbd.com/links (DB stores only the filename, e.g.
  img-....png) - those files are NOT accessible to this APK build, so
  the APK loads each site's favicon via Google's favicon service
  (https://www.google.com/s2/favicons?domain=<host>&sz=128) and falls
  back to the gradient first-letter monogram tile when the favicon
  fails/offline - the same fallback the web app uses for its 28
  logo-less links (87 of 115 have a logoFile in the DB).
- Heart buttons on newspaper cards are KEPT (they still toggle, and
  management still shows the পছন্দের count); only the tab/view is
  replaced, per the user's request.
Everything else preserved from v1.6: Programming Hero colours, no
yellow anywhere, date-card format (Hijri month name only from the
hardcoded Bengali array - 0 "Jun"), "প্রতি আধা ঘণ্টায় আপডেট হয়",
30-min auto-refresh (1800000 x3), prune24h, health category, premium
newspaper cards, centred gradient সর্বশেষ শিরোনাম pill, gradient ৮৭
pill with 24px gap, chips top:30px, 3 tabs only, management completely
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

def js_str(x):
    return json.dumps(x, ensure_ascii=False) if x is not None else "null"

data = json.load(open("/home/hatch/workspace/online-newspaper-app-apk/data-v17.json",
                      encoding="utf-8"))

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

# ---- 1. Fresh headlines (155, from data-v17.json) ----
ORDER = ["সর্বশেষ", "বাংলাদেশ", "আন্তর্জাতিক", "খেলাধুলা", "বিনোদন",
         "বিজনেস ও বিজ্ঞান", "স্বাস্থ্য", "ট্রেন্ডিং-বাংলাদেশ", "ট্রেন্ডিং-আন্তর্জাতিক"]
out = []
for sec in ORDER:
    items = [h for h in data["headlines"] if h["section"] == sec]
    items.sort(key=lambda h: h.get("publishedAt") or "", reverse=True)
    out.extend(items)
assert len(out) == 155, len(out)
counts = {sec: sum(1 for h in out if h["section"] == sec) for sec in ORDER}
assert counts == {"সর্বশেষ": 50, "বাংলাদেশ": 20, "আন্তর্জাতিক": 16, "খেলাধুলা": 19,
                  "বিনোদন": 9, "বিজনেস ও বিজ্ঞান": 17, "স্বাস্থ্য": 4,
                  "ট্রেন্ডিং-বাংলাদেশ": 10, "ট্রেন্ডিং-আন্তর্জাতিক": 10}, counts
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

# fetchedAt -> fresh snapshot time (2 occurrences)
assert s.count("2026-12-07T16:09:08.000Z") == 2
s = s.replace("2026-12-07T16:09:08.000Z", data["headlinesFetchedAt"])

# ---- 4. Important Links data (115) ----
links = sorted(data["links"], key=lambda l: l["sortOrder"])
assert len(links) == 115, len(links)
assert sum(1 for l in links if l.get("logoFile")) == 87
assert sum(1 for l in links if not l.get("logoFile")) == 28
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
anchor = "var KEY=\"onlinenewspaper_state_v1\";"
assert s.count(anchor) == 1
s = s.replace(anchor, links_block + "\n" + anchor)

# ---- 5. Tab bar: favorites -> important links ----
must('  <button type="button" data-view="favorites"><span class="ic">❤️</span>পছন্দের</button>',
     '  <button type="button" data-view="links"><span class="ic">🔗</span>গুরুত্বপূর্ণ লিংক</button>')

# ---- 6. View dispatch: favorites -> links ----
must('  else if(view==="favorites")renderFavorites();',
     '  else if(view==="links")renderLinks();')

# ---- 7. State: linkClicks + link filter state ----
must('var hsection="সর্বশেষ";',
     'var hsection="সর্বশেষ";\nvar linkQ="",linkCat="সবগুলো";')
must('if(s.headlines)s.headlines=prune24h(s.headlines);return s;',
     'if(s.headlines)s.headlines=prune24h(s.headlines);if(!s.linkClicks)s.linkClicks={};return s;')
must('return{papers:DEFAULT_PAPERS.map(toPaper),favs:{},clicks:{},lastClicked:{},headlines:',
     'return{papers:DEFAULT_PAPERS.map(toPaper),favs:{},clicks:{},lastClicked:{},linkClicks:{},headlines:')

# ---- 8. Replace renderFavorites() with renderLinks() + linkCardHTML() ----
start = s.index("function renderFavorites(){")
end = s.index("function renderManagement(){")
new_fns = r'''function linkCardHTML(L){
  var dom=domainOf(L[3]);
  var fav="https://www.google.com/s2/favicons?domain="+encodeURIComponent(dom)+"&sz=128";
  var first=esc(L[1].charAt(0));
  return '<a class="linkcard" href="javascript:void(0)" data-link="'+L[0]+'">'
  +'<span class="topstrip" style="background:linear-gradient(90deg,#e855de 0%,#bb09f9 55%,#7c3aed 100%)"></span>'
  +'<span class="linklogo"><img src="'+fav+'" alt="" loading="lazy" onerror="this.style.display=\'none\';var m=this.nextElementSibling;if(m)m.style.display=\'inline-flex\'"><span class="mono" style="display:none;width:56px;height:56px;font-size:24px">'+first+'</span></span>'
  +'<span class="linkbody"><span class="linktitle">'+esc(L[1])+'</span>'
  +'<span class="linkdesc">'+esc(L[2])+'</span>'
  +'<span class="linkpills"><span class="lpill cat">'+esc(L[4])+'</span><span class="lpill dom">'+esc(dom)+' ↗</span></span></span>'
  +'<span class="linkchev">›</span></a>';
}
function renderLinks(){
  var q=linkQ.trim().toLowerCase();
  var counts={};LINK_CATS.forEach(function(c){counts[c]=0;});
  DEFAULT_LINKS.forEach(function(L){if(counts[L[4]]!==undefined)counts[L[4]]++;});
  var cats=LINK_CATS.slice().sort(function(a,b){return (counts[b]||0)-(counts[a]||0);});
  var h='<section class="linkhead"><h2>🔗 গুরুত্বপূর্ণ লিংক <span class="cnt">'+bn(DEFAULT_LINKS.length)+'টি</span></h2><p>বাংলাদেশের গুরুত্বপূর্ণ ওয়েবসাইটের লিংক একসাথে - লোগোতে ক্লিক করলেই সরাসরি সেই ওয়েবসাইটে ঢুকে যাবেন।</p></section>';
  h+='<label class="search" style="margin-top:12px"><span>🔍</span><input id="linkSearchInput" type="text" placeholder="লিংকের নাম লিখে খুঁজুন… যেমন: পাসপোর্ট" autocomplete="off"><button id="clearLinkSearch" type="button" style="display:none">✕</button></label>';
  h+='<div class="hsec"><button type="button" data-lcat="সবগুলো" class="'+(linkCat==="সবগুলো"?'on':'')+'">সবগুলো <span style="font-size:11px;opacity:.8">('+bn(DEFAULT_LINKS.length)+')</span></button>'
    +cats.map(function(c){return '<button type="button" data-lcat="'+esc(c)+'" class="'+(linkCat===c?'on':'')+'">'+esc(c)+' <span style="font-size:11px;opacity:.8">('+bn(counts[c]||0)+')</span></button>';}).join("")+'</div>';
  var filtered=DEFAULT_LINKS.filter(function(L){
    if(linkCat!=="সবগুলো"&&L[4]!==linkCat)return false;
    if(!q)return true;
    return L[1].toLowerCase().indexOf(q)>=0||L[2].toLowerCase().indexOf(q)>=0||domainOf(L[3]).toLowerCase().indexOf(q)>=0;
  });
  if(q)h+='<p class="note">“'+esc(linkQ.trim())+'” খুঁজে '+bn(filtered.length)+'টি লিংক পাওয়া গেছে</p>';
  if(!filtered.length){
    h+='<div class="empty"><div class="big">🔗</div><p>কোনো লিংক পাওয়া যায়নি</p><span>অন্য নামে খুঁজুন।</span></div>';
  }else if(q||linkCat!=="সবগুলো"){
    h+='<div class="linkgrid">'+filtered.map(linkCardHTML).join("")+'</div>';
  }else{
    cats.forEach(function(c){
      var inCat=filtered.filter(function(L){return L[4]===c;});
      if(!inCat.length)return;
      h+='<section class="sec"><h2>▦ '+esc(c)+' <span class="cnt">'+bn(inCat.length)+'টি</span></h2><div class="linkgrid">'+inCat.map(linkCardHTML).join("")+'</div></section>';
    });
  }
  document.getElementById("main").innerHTML=h;
  var li=document.getElementById("linkSearchInput");
  if(li){
    if(linkQ)li.value=linkQ;
    var cb=document.getElementById("clearLinkSearch");
    if(cb)cb.style.display=linkQ?"":"none";
    li.oninput=function(){linkQ=li.value;var pos=li.selectionStart;render();var n=document.getElementById("linkSearchInput");if(n){n.focus();n.setSelectionRange(pos,pos);}};
    if(cb)cb.onclick=function(){linkQ="";render();};
  }
}
'''
s = s[:start] + new_fns + s[end:]

# ---- 9. Click delegation: link category chips + link cards ----
must('  var c=t.closest("[data-cat]");if(c){category=parseInt(c.getAttribute("data-cat"),10);render();return;}',
     '  var c=t.closest("[data-cat]");if(c){category=parseInt(c.getAttribute("data-cat"),10);render();return;}\n'
     '  var lc=t.closest("[data-lcat]");if(lc){linkCat=lc.getAttribute("data-lcat");render();window.scrollTo({top:0});return;}\n'
     '  var lk=t.closest("[data-link]");if(lk){var L=DEFAULT_LINKS.filter(function(x){return x[0]===parseInt(lk.getAttribute("data-link"),10);})[0];if(L){if(!S.linkClicks)S.linkClicks={};S.linkClicks[L[0]]=(S.linkClicks[L[0]]||0)+1;save();openUrl(L[3]);}return;}')

# ---- 10. CSS for the links view ----
css = '''
.linkhead{margin-top:16px;background:linear-gradient(135deg,rgba(27,7,54,.92),rgba(52,16,96,.72) 52%,rgba(109,18,89,.72));border-radius:20px;padding:16px;box-shadow:0 4px 16px rgba(0,0,0,.45)}
.linkhead h2{color:#fff;font-size:20px;display:flex;align-items:center;gap:8px}
.linkhead h2 .cnt{background:#e879f9;color:#2a0a4a;border-radius:999px;padding:2px 8px;font-size:11px;font-weight:700}
.linkhead p{font-size:13px;color:rgba(255,255,255,.85);margin-top:6px}
.linkgrid{display:grid;grid-template-columns:1fr;gap:12px;margin-top:12px}
@media(min-width:640px){.linkgrid{grid-template-columns:1fr 1fr}}
.linkcard{position:relative;display:flex;gap:12px;align-items:flex-start;background:radial-gradient(300px 140px at 20% 0%,rgba(232,85,222,.14),transparent 60%),linear-gradient(160deg,#211040 0%,#170a30 56%,#260a3a 100%);border:1px solid rgba(255,255,255,.12);border-radius:26px;box-shadow:0 16px 40px rgba(0,0,0,.45);overflow:hidden;padding:14px;text-decoration:none;color:var(--text)}
.linkcard .topstrip{position:absolute;top:0;left:0;right:0;height:6px}
.linklogo{flex:0 0 64px;width:64px;height:64px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;overflow:hidden;margin-top:6px}
.linklogo img{width:56px;height:56px;object-fit:contain}
.linklogo .mono{width:56px;height:56px;border-radius:16px;background:linear-gradient(135deg,#e855de 0%,#bb09f9 52%,#6366f1 115%);color:#fff;font-weight:700;align-items:center;justify-content:center;font-size:24px;box-shadow:0 4px 14px rgba(217,70,239,.5)}
.linkbody{flex:1;min-width:0;margin-top:6px}
.linktitle{display:block;font-size:17px;font-weight:700;line-height:1.35;color:#fff}
.linkdesc{display:block;font-size:13px;line-height:1.5;color:rgba(255,255,255,.85);margin-top:4px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.linkpills{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.lpill{display:inline-block;border-radius:999px;padding:3px 9px;font-size:11px;font-weight:700}
.lpill.cat{background:#e879f9;color:#2a0a4a}
.lpill.dom{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.15);color:rgba(255,255,255,.85)}
.linkchev{font-size:22px;color:#e879f9;font-weight:700;margin-top:6px}
'''
assert s.count("</style>") == 1
s = s.replace("</style>", css + "</style>")

# ---- 11. Final guards: v1.6 invariants preserved + v1.7 markers ----
for bad in ["#facc15", "#3b0764", "#fde68a", "rgba(250,204,21", "Jun", "June",
            "২৬ জুন", "HIJRI_ORD", "hijriOrd", "dc-hijri-ord", "dc-note",
            "হিজরি ৬ষ্ঠ", "প্রতি ঘণ্টায়", "3600000",
            'data-view="favorites"', "renderFavorites", "পছন্দের</button>"]:
    assert bad not in s, f"leftover {bad!r} in index.html"
assert s.count("প্রতি আধা ঘণ্টায়") == 1
assert s.count("1800000") == 3
assert s.count("gap:10px 24px") == 1
assert s.count("linear-gradient(90deg,#4c1d95 0%,#bb09f9 55%,#e855de 100%)") == 1
assert s.count(".th-btns{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:10px}") == 1
# v1.7 markers
assert s.count('data-view="links"') == 1
assert s.count("গুরুত্বপূর্ণ লিংক") >= 2
assert s.count("renderLinks") >= 2
assert s.count("DEFAULT_LINKS=[") == 1
assert s.count("s2/favicons?domain=") == 1
assert s.count("linkSearchInput") >= 2

open(P, "w", encoding="utf-8").write(s)
print("OK updated", P, "bytes:", len(s))

# ---- 12. Version bump: 1.6 -> 1.7 ----
bg = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/android/app/build.gradle"
g = open(bg, encoding="utf-8").read()
assert "versionCode 7" in g and 'versionName "1.6"' in g
g = g.replace("versionCode 7", "versionCode 8").replace('versionName "1.6"', 'versionName "1.7"')
open(bg, "w", encoding="utf-8").write(g)
pj = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/package.json"
p = open(pj, encoding="utf-8").read()
assert '"version":"1.6.0"' in p
p = p.replace('"version":"1.6.0"', '"version":"1.7.0"')
open(pj, "w", encoding="utf-8").write(p)
print("OK version bumped to 1.7 (versionCode 8)")
