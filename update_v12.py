#!/usr/bin/env python3
"""Update Online Newspaper APK www/index.html from v1.1 to v1.2.
Fresh data via artifact getHome/refreshHeadlines 2026-12-07 18:10 Dhaka
(162 headlines, fetchedAt 2026-12-07T12:10:23.166Z):
- Headline sections: সর্বশেষ 59, বাংলাদেশ 20, আন্তর্জাতিক 12, খেলাধুলা 13,
  বিনোদন 18, বিজনেস ও বিজ্ঞান 20, ট্রেন্ডিং-বাংলাদেশ 10, ট্রেন্ডিং-আন্তর্জাতিক 10
- Trending-Bangladesh verified: 10/10 Bangladesh news, 0 Indian outlets
  (no Anandabazar/ABP/TheWall/Kolkata sources).
- Papers unchanged vs v1.1 (87, 0 diffs, 0 near-black).
Changes:
1. Headlines carry a section field; headlines view has section chips for the
   5 sections + 2 trending sections (Modern Card Style).
2. Trending: 10 BD + 10 Intl, 24-hour note, auto-refresh hourly.
3. Refresh bug fix: cache-first (renders saved headlines immediately),
   feeds fetched in parallel with ONE retry for failed feeds, and the
   no-internet toast shows ONLY when navigator.onLine === false.
   The false "ইন্টারনেট সংযোগ নেই বা আপডেট করা যায়নি" toast is removed.
4. Headlines panel sits directly under the top header (first thing in home
   on mobile); category chips section now purple-to-pink gradient (not white).
5. Management stays separate (3 tabs, deep link only) - untouched.
"""
import json

P = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/www/index.html"
s = open(P, encoding="utf-8").read()

def must(old, new, count=1):
    global s
    assert s.count(old) == count, f"expected {count}x, found {s.count(old)}x: {old[:90]!r}"
    s = s.replace(old, new)

# ---- 1. Fresh headlines with sections (162, from data-v12.json) ----
data = json.load(open("/home/hatch/workspace/online-newspaper-app-apk/data-v12.json",
                      encoding="utf-8"))
ORDER = ["সর্বশেষ", "বাংলাদেশ", "আন্তর্জাতিক", "খেলাধুলা", "বিনোদন",
         "বিজনেস ও বিজ্ঞান", "ট্রেন্ডিং-বাংলাদেশ", "ট্রেন্ডিং-আন্তর্জাতিক"]
hl = sorted(data["headlines"],
            key=lambda h: (ORDER.index(h["section"]),
                           h.get("publishedAt") or ""),
            reverse=False)
# sort within each section by publishedAt desc, keep section order
out = []
for sec in ORDER:
    items = [h for h in data["headlines"] if h["section"] == sec]
    items.sort(key=lambda h: h.get("publishedAt") or "", reverse=True)
    out.extend(items)
assert len(out) == 162, len(out)
# Trending-Bangladesh safety check: no Indian outlets / Kolkata news
BAD = ["আনন্দবাজার", "anandabazar", "abp", "thewall", "কলকাতা",
       "kolkata", "পশ্চিমবঙ্গ", "west bengal"]
for h in out:
    if h["section"] == "ট্রেন্ডিং-বাংলাদেশ":
        blob = (h["source"] + " " + h["title"]).lower()
        assert not any(b in blob for b in BAD), f"Indian item in Trending-BD: {h}"
assert sum(1 for h in out if h["section"] == "ট্রেন্ডিং-বাংলাদেশ") == 10
assert sum(1 for h in out if h["section"] == "ট্রেন্ডিং-আন্তর্জাতিক") == 10

def js_str(x):
    return json.dumps(x, ensure_ascii=False) if x is not None else "null"

new_block = ("// [source, title, url, publishedAt, section]\n"
             "var DEFAULT_HEADLINES=[\n" + ",\n".join(
    "[" + ",".join(js_str(v) for v in
                   (h["source"], h["title"], h["url"], h["publishedAt"], h["section"])) + "]"
    for h in out) + "\n];")
start = s.index("// [source, title, url, publishedAt]\nvar DEFAULT_HEADLINES=[")
end = s.index("];", start) + 2
s = s[:start] + new_block + s[end:]

# ---- 2. loadState: keep section; upgrade old v1.1 cached headlines ----
must('  try{var s=JSON.parse(localStorage.getItem(KEY)||"null");if(s&&s.papers&&s.papers.length)return s;}catch(e){}',
     '  try{var s=JSON.parse(localStorage.getItem(KEY)||"null");if(s&&s.papers&&s.papers.length){if(s.headlines&&s.headlines.length&&!s.headlines[0].section){s.headlines=DEFAULT_HEADLINES.map(function(h){return{source:h[0],title:h[1],url:h[2],publishedAt:h[3],section:h[4]||"সর্বশেষ"};});s.headlinesFetchedAt="2026-12-07T12:10:23.166Z";}return s;}}catch(e){}')
must('headlines:DEFAULT_HEADLINES.map(function(h,i){return{source:h[0],title:h[1],url:h[2],publishedAt:h[3]}}),headlinesFetchedAt:"2026-12-07T11:31:28.616Z"',
     'headlines:DEFAULT_HEADLINES.map(function(h,i){return{source:h[0],title:h[1],url:h[2],publishedAt:h[3],section:h[4]||"সর্বশেষ"}}),headlinesFetchedAt:"2026-12-07T12:10:23.166Z"')
must('var view="home",category=-1,mgmtSearch="",editId=null,confirmDeleteId=null,confirmClear=false;',
     'var view="home",category=-1,mgmtSearch="",editId=null,confirmDeleteId=null,confirmClear=false;\nvar HSECTIONS=["সর্বশেষ","বাংলাদেশ","আন্তর্জাতিক","খেলাধুলা","বিনোদন","বিজনেস ও বিজ্ঞান","ট্রেন্ডিং-বাংলাদেশ","ট্রেন্ডিং-আন্তর্জাতিক"];\nvar hsection="সর্বশেষ";')

# ---- 3. CSS: gradient category chips + section chips + top headlines panel ----
must('.chips{position:sticky;top:0;z-index:20;background:rgba(247,244,251,.97);padding:12px 0;display:flex;flex-wrap:wrap;gap:8px}',
     '.chips{position:sticky;top:0;z-index:20;background:linear-gradient(120deg,#6d28d9,#db2777);padding:14px;border-radius:0 0 20px 20px;display:flex;flex-wrap:wrap;gap:8px;box-shadow:0 4px 14px rgba(109,40,217,.3)}')
must('.chip{border:0;border-radius:999px;padding:8px 14px;font-size:13px;font-weight:600;background:var(--wash);color:var(--text)}',
     '.chip{border:0;border-radius:999px;padding:8px 14px;font-size:13px;font-weight:600;background:rgba(255,255,255,.18);color:#fff}')
must('.chip.on{background:linear-gradient(120deg,#6d28d9,#db2777);color:#fff;box-shadow:0 3px 10px rgba(109,40,217,.35)}',
     '.chip.on{background:#facc15;color:#3b0764;box-shadow:0 3px 10px rgba(0,0,0,.25)}')
must('.chip i{font-style:normal;background:#facc15;color:#3b0764;border-radius:999px;padding:1px 6px;font-size:11px;font-weight:700;margin-left:4px}',
     '.chip i{font-style:normal;background:rgba(255,255,255,.25);color:#fff;border-radius:999px;padding:1px 6px;font-size:11px;font-weight:700;margin-left:4px}\n.chip.on i{background:#facc15;color:#3b0764}')
must('.chip:not(.on) i{color:var(--dim);background:transparent}',
     '.chip:not(.on) i{color:#fff;background:rgba(255,255,255,.15)}')
must('.toast{position:fixed;',
     '.hsec{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}\n.hsec button{border:1px solid var(--border);background:var(--surface);color:var(--text);border-radius:999px;padding:7px 13px;font-size:13px;font-weight:600}\n.hsec button.on{background:linear-gradient(120deg,#6d28d9,#db2777);color:#fff;border-color:transparent}\n.tophead{margin-top:16px;background:linear-gradient(135deg,#2e1065,#6d28d9 55%,#db2777);border-radius:20px;padding:16px;box-shadow:0 4px 16px rgba(109,40,217,.3)}\n.tophead h2{color:#fff;font-size:19px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}\n.tophead h2 .cnt{background:#facc15;color:#3b0764;border-radius:999px;padding:2px 8px;font-size:11px;font-weight:700}\n.tophead .hlist{background:rgba(255,255,255,.97);margin-top:12px}\n.tophead .note{color:rgba(255,255,255,.85)}\n.tophead .btn.ghost{background:rgba(255,255,255,.2);color:#fff}\n.trendnote{margin-top:10px;background:#fff7ed;border:1px solid #fdba74;color:#9a3412;border-radius:12px;padding:10px 12px;font-size:13px;font-weight:600}\n.toast{position:fixed;')

# ---- 4. renderHome: top headlines panel under header; drop bottom list ----
must("  var h='<div class=\"chips\">';",
     """  var h='';
  if(!q&&category<0&&S.headlines.length){
    var latest=S.headlines.filter(function(x){return x.section==="সর্বশেষ";}).slice(0,6);
    h+='<section class="tophead"><h2>📈 সর্বশেষ শিরোনাম <span class="cnt">'+bn(S.headlines.length)+'টি</span><button type="button" class="btn ghost" style="margin-left:auto;padding:6px 14px;font-size:12px" data-goto="headlines">সব শিরোনাম ›</button></h2><div class="hlist">'+latest.map(headlineHTML).join("")+'</div><p class="note" style="margin-top:10px">শিরোনাম আপডেট: '+(S.headlinesFetchedAt?rel(S.headlinesFetchedAt):"")+' · <a href="javascript:void(0)" data-hsec="ট্রেন্ডিং-বাংলাদেশ" style="color:#facc15;font-weight:700">🔥 ট্রেন্ডিং শিরোনাম দেখুন ›</a></p></section>';
  }
  h+='<div class="chips">';""")
must("""    if(S.headlines.length){
      h+='<section class="sec"><h2>📈 সর্বশেষ শিরোনাম <button type="button" class="btn ghost" style="margin-left:auto;padding:6px 14px;font-size:12px" data-goto="headlines">সব শিরোনাম ›</button></h2><div class="hlist">'+S.headlines.slice(0,8).map(headlineHTML).join("")+'</div>';
      if(S.headlinesFetchedAt)h+='<p class="note">শিরোনাম আপডেট: '+rel(S.headlinesFetchedAt)+'</p>';
      h+='</section>';
    }
""", "")

# ---- 5. renderHeadlines: section chips incl. trending ----
old_rh = """function renderHeadlines(){
  var h='<section class="sec"><h2>📈 সর্বশেষ শিরোনাম <span class="cnt">'+bn(S.headlines.length)+'টি</span></h2>';
  if(S.headlinesFetchedAt)h+='<p class="note">শেষ আপডেট: '+rel(S.headlinesFetchedAt)+' - শিরোনামে ক্লিক করলে মূল খবর খুলবে</p>';
  h+='<div style="margin-top:12px"><button type="button" class="btn" id="refreshBtn2">↻ রিফ্রেশ করুন</button></div>';
  if(!S.headlines.length){h+='<div class="empty"><div class="big">📰</div><p>এখনো শিরোনাম আসেনি</p><span>রিফ্রেশ বোতামে ক্লিক করে সর্বশেষ শিরোনাম আনুন।</span></div>';}
  else{h+='<div class="hlist">'+S.headlines.map(headlineHTML).join("")+'</div>';}
  h+='</section>';
  document.getElementById("main").innerHTML=h;
  var b=document.getElementById("refreshBtn2");if(b)b.onclick=function(){refreshHeadlines();};
}"""
new_rh = """function renderHeadlines(){
  var counts={};HSECTIONS.forEach(function(s){counts[s]=0;});S.headlines.forEach(function(x){if(counts[x.section]!==undefined)counts[x.section]++;});
  var list=S.headlines.filter(function(x){return x.section===hsection;});
  var isTrend=hsection.indexOf("ট্রেন্ডিং")===0;
  var h='<section class="sec"><h2>📈 শিরোনাম <span class="cnt">'+bn(S.headlines.length)+'টি</span></h2>';
  if(S.headlinesFetchedAt)h+='<p class="note">শেষ আপডেট: '+rel(S.headlinesFetchedAt)+' - শিরোনামে ক্লিক করলে মূল খবর খুলবে</p>';
  h+='<div class="hsec">'+HSECTIONS.map(function(s){return '<button type="button" data-hsec="'+s+'" class="'+(hsection===s?'on':'')+'">'+(s.indexOf("ট্রেন্ডিং")===0?'🔥 ':'')+s+' <span style="font-size:11px;opacity:.8">('+bn(counts[s]||0)+')</span></button>';}).join("")+'</div>';
  if(isTrend)h+='<p class="trendnote">🔥 '+hsection+' - আজকের সবচেয়ে আলোচিত খবর। ২৪ ঘণ্টা থাকবে, প্রতি ঘণ্টায় আপডেট হয়।'+(hsection==="ট্রেন্ডিং-বাংলাদেশ"?' শুধু বাংলাদেশের খবর।':'')+'</p>';
  h+='<div style="margin-top:12px"><button type="button" class="btn" id="refreshBtn2">↻ রিফ্রেশ করুন</button></div>';
  if(!list.length){h+='<div class="empty"><div class="big">📰</div><p>এই বিভাগে এখনো শিরোনাম আসেনি</p><span>রিফ্রেশ বোতামে ক্লিক করে সর্বশেষ শিরোনাম আনুন।</span></div>';}
  else{h+='<div class="hlist">'+list.map(headlineHTML).join("")+'</div>';}
  h+='</section>';
  document.getElementById("main").innerHTML=h;
  var b=document.getElementById("refreshBtn2");if(b)b.onclick=function(){refreshHeadlines();};
}"""
must(old_rh, new_rh)

# ---- 6. Section-chip clicks ----
must('  var c=t.closest("[data-cat]");if(c){category=parseInt(c.getAttribute("data-cat"),10);render();return;}',
     '  var hs=t.closest("[data-hsec]");if(hs){hsection=hs.getAttribute("data-hsec");view="headlines";render();window.scrollTo({top:0});return;}\n  var c=t.closest("[data-cat]");if(c){category=parseInt(c.getAttribute("data-cat"),10);render();return;}')

# ---- 7. Refresh bug fix: cache-first, parallel + one retry, onLine-gated toast ----
old_rf = """function refreshHeadlines(){
  var btn=document.getElementById("refreshBtn");if(btn)btn.textContent="আপডেট হচ্ছে…";
  var got=[];
  var jobs=FEEDS.map(function(f){
    return fetch(f[1]).then(function(r){if(!r.ok)throw 0;return r.text();}).then(function(x){got=got.concat(parseFeed(x,f[0]));}).catch(function(){});
  });
  Promise.all(jobs).then(function(){
    if(btn)btn.textContent="↻ সর্বশেষ শিরোনাম";
    if(!got.length){toast("ইন্টারনেট সংযোগ নেই বা আপডেট করা যায়নি - আগের শিরোনাম দেখানো হচ্ছে।");render();return;}
    got.sort(function(a,b){return new Date(b.publishedAt||0)-new Date(a.publishedAt||0);});
    S.headlines=got.slice(0,54);S.headlinesFetchedAt=new Date().toISOString();save();renderTicker();render();
    toast("শিরোনাম আপডেট হয়েছে।");
  });
}"""
new_rf = """var refreshing=false;
function fetchFeedOnce(f){
  return fetch(f[1]).then(function(r){if(!r.ok)throw new Error("http "+r.status);return r.text();}).then(function(x){return parseFeed(x,f[0]);}).catch(function(){return null;});
}
function refreshHeadlines(quiet){
  if(refreshing)return;refreshing=true;
  var btn=document.getElementById("refreshBtn");if(btn)btn.textContent="আপডেট হচ্ছে…";
  render();
  if(typeof navigator!=="undefined"&&navigator.onLine===false){
    if(btn)btn.textContent="↻ সর্বশেষ শিরোনাম";refreshing=false;
    toast("ইন্টারনেট সংযোগ নেই - আগের শিরোনাম দেখানো হচ্ছে।");render();return;
  }
  function run(jobs){
    return Promise.all(jobs.map(function(f){return fetchFeedOnce(f);})).then(function(results){
      var got=[],failed=[];
      results.forEach(function(r,i){if(r&&r.length){got=got.concat(r);}else{failed.push(jobs[i]);}});
      return{got:got,failed:failed};
    });
  }
  run(FEEDS).then(function(res){
    if(res.failed.length)return run(res.failed).then(function(res2){res.got=res.got.concat(res2.got);return res;});
    return res;
  }).then(function(res){
    refreshing=false;
    if(btn)btn.textContent="↻ সর্বশেষ শিরোনাম";
    if(!res.got.length){
      if(!quiet)toast("আপডেট করা যায়নি - আগের শিরোনাম দেখানো হচ্ছে।");
      render();return;
    }
    res.got.sort(function(a,b){return new Date(b.publishedAt||0)-new Date(a.publishedAt||0);});
    var fresh=res.got.slice(0,54).map(function(x){x.section="সর্বশেষ";return x;});
    var kept=S.headlines.filter(function(x){return x.section&&x.section!=="সর্বশেষ";});
    var seen={};fresh.forEach(function(x){seen[x.url]=1;});
    kept=kept.filter(function(x){return !seen[x.url];});
    S.headlines=fresh.concat(kept);
    S.headlinesFetchedAt=new Date().toISOString();save();renderTicker();render();
    if(!quiet)toast("শিরোনাম আপডেট হয়েছে।");
  });
}"""
must(old_rf, new_rf)
assert "ইন্টারনেট সংযোগ নেই বা আপডেট করা যায়নি" not in s, "false no-internet toast still present"

# ---- 8. Hourly auto-refresh + refresh on return to app ----
must("renderTicker();\nrender();",
     """renderTicker();
render();
setInterval(function(){refreshHeadlines(true);},3600000);
document.addEventListener("visibilitychange",function(){if(!document.hidden&&S.headlinesFetchedAt&&(Date.now()-new Date(S.headlinesFetchedAt).getTime()>3600000))refreshHeadlines(true);});
if(window.Capacitor&&Capacitor.Plugins&&Capacitor.Plugins.App){Capacitor.Plugins.App.addListener("appStateChange",function(st){if(st&&st.isActive&&S.headlinesFetchedAt&&(Date.now()-new Date(S.headlinesFetchedAt).getTime()>3600000))refreshHeadlines(true);});}""")

open(P, "w", encoding="utf-8").write(s)
print("OK updated", P, "bytes:", len(s))

# ---- 9. Version bump: 1.1 -> 1.2 ----
bg = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/android/app/build.gradle"
g = open(bg, encoding="utf-8").read()
assert "versionCode 2" in g and 'versionName "1.1"' in g
g = g.replace("versionCode 2", "versionCode 3").replace('versionName "1.1"', 'versionName "1.2"')
open(bg, "w", encoding="utf-8").write(g)
pj = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/package.json"
p = open(pj, encoding="utf-8").read()
assert '"version":"1.1.0"' in p
p = p.replace('"version":"1.1.0"', '"version":"1.2.0"')
open(pj, "w", encoding="utf-8").write(p)
print("OK version bumped to 1.2 (versionCode 3)")
