#!/usr/bin/env python3
"""Update Online Newspaper APK www/index.html from v1.2 to v1.3.
Fresh data via artifact getHome/refreshHeadlines 2026-12-07 19:06 Dhaka
(176 headlines, fetchedAt 2026-12-07T13:06:08.600Z):
- Headline sections: সর্বশেষ 58, বাংলাদেশ 20, আন্তর্জাতিক 9, খেলাধুলা 17,
  বিনোদন 18, বিজনেস ও বিজ্ঞান 19, স্বাস্থ্য 16,
  ট্রেন্ডিং-বাংলাদেশ 10, ট্রেন্ডিং-আন্তর্জাতিক 9
- Trending-Bangladesh verified: 10/10 Bangladesh news, 0 Indian outlets
  (no Anandabazar/ABP/TheWall/Kolkata sources).
- Papers unchanged vs v1.2 (87, 0 diffs, 0 near-black).
Changes vs v1.2:
1. DATE CARD (core fix): the v1.2 APK had NO Bangla/Hijri date at all, so the
   user still saw no correct Arabic date on his phone. A date card is added
   at the very top of the header, where the yellow English-date pill was,
   with the English yellow pill kept below it. It shows:
   - বাংলা তারিখ: ২২ অগ্রহায়ণ ১৪৩৩ (হেমন্ত ঋতু)
   - আরবি তারিখ: ২৬ জমাদিউস সানি ১৪৪৮, with "হিজরি ৬ষ্ঠ মাস" in yellow
     beneath it, the whole Hijri date on ONE line (nowrap).
   The Hijri month NAME comes ONLY from a hardcoded Bengali array
   (জমাদিউস সানি = 6th month) - never from Intl, so it can NEVER render
   as "Jun"/"June"/"২৬ জুন". The numeric month/day/year come from
   Intl islamic-umalqura (minus 1 day, Bangladesh moon-sighting
   convention, same as the web app) with a self-contained Kuwaiti tabular
   algorithm as fallback. The Bangla date uses the 2019 revised calendar
   (month lengths 31x6,30,30,30,30,29,30; Falgun 30 in leap years;
   year starts 14 April) - verified: 2026-12-07 -> 22 Agrahayan 1433,
   matching BD newspapers; Hijri 2026-12-07 -> 26 Jumada II 1448.
2. স্বাস্থ্য headline section added (16 fresh items, live feed).
3. NO WHITE SECTIONS: the light theme is removed - all backgrounds are
   Modern Card Style dark purple-pink gradient / dark surfaces even in
   light mode (cards, headline list, search box, bottom tab bar, forms,
   trending note). The only white left is the white newspaper sheet inside
   the logo artwork.
4. TOP SAFE-AREA MARGIN: the sticky category chips used top:0 and slid up
   under the phone status bar, hiding the time. They now stick at top:30px
   so the status-bar time stays visible while scrolling.
5. Management stays separate (3 tabs, deep link only) - untouched.
"""
import json

P = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/www/index.html"
s = open(P, encoding="utf-8").read()

def must(old, new, count=1):
    global s
    assert s.count(old) == count, f"expected {count}x, found {s.count(old)}x: {old[:90]!r}"
    s = s.replace(old, new)

# ---- 1. Fresh headlines with sections (176, from data-v13.json) ----
data = json.load(open("/home/hatch/workspace/online-newspaper-app-apk/data-v13.json",
                      encoding="utf-8"))
ORDER = ["সর্বশেষ", "বাংলাদেশ", "আন্তর্জাতিক", "খেলাধুলা", "বিনোদন",
         "বিজনেস ও বিজ্ঞান", "স্বাস্থ্য", "ট্রেন্ডিং-বাংলাদেশ", "ট্রেন্ডিং-আন্তর্জাতিক"]
out = []
for sec in ORDER:
    items = [h for h in data["headlines"] if h["section"] == sec]
    items.sort(key=lambda h: h.get("publishedAt") or "", reverse=True)
    out.extend(items)
assert len(out) == 176, len(out)
counts = {sec: sum(1 for h in out if h["section"] == sec) for sec in ORDER}
assert counts == {"সর্বশেষ": 58, "বাংলাদেশ": 20, "আন্তর্জাতিক": 9, "খেলাধুলা": 17,
                  "বিনোদন": 18, "বিজনেস ও বিজ্ঞান": 19, "স্বাস্থ্য": 16,
                  "ট্রেন্ডিং-বাংলাদেশ": 10, "ট্রেন্ডিং-আন্তর্জাতিক": 9}, counts
# Trending-Bangladesh safety check: no Indian outlets / Kolkata news
BAD = ["আনন্দবাজার", "anandabazar", "abp", "thewall", "কলকাতা",
       "kolkata", "পশ্চিমবঙ্গ", "west bengal"]
for h in out:
    if h["section"] == "ট্রেন্ডিং-বাংলাদেশ":
        blob = (h["source"] + " " + h["title"]).lower()
        assert not any(b in blob for b in BAD), f"Indian item in Trending-BD: {h}"
assert counts["ট্রেন্ডিং-বাংলাদেশ"] == 10
assert counts["ট্রেন্ডিং-আন্তর্জাতিক"] == 9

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
assert s.count("2026-12-07T12:10:23.166Z") == 2
s = s.replace("2026-12-07T12:10:23.166Z", "2026-12-07T13:06:08.600Z")

# ---- 2. HSECTIONS: add স্বাস্থ্য ----
must('var HSECTIONS=["সর্বশেষ","বাংলাদেশ","আন্তর্জাতিক","খেলাধুলা","বিনোদন","বিজনেস ও বিজ্ঞান","ট্রেন্ডিং-বাংলাদেশ","ট্রেন্ডিং-আন্তর্জাতিক"];',
     'var HSECTIONS=["সর্বশেষ","বাংলাদেশ","আন্তর্জাতিক","খেলাধুলা","বিনোদন","বিজনেস ও বিজ্ঞান","স্বাস্থ্য","ট্রেন্ডিং-বাংলাদেশ","ট্রেন্ডিং-আন্তর্জাতিক"];')

# ---- 3. No white sections: force the dark Modern Card palette always ----
must(":root{--bg:#f7f4fb;--surface:#ffffff;--wash:#f1ebfa;--border:#e6ddf2;--text:#1e1033;--dim:#6d6480;--purple:#6d28d9;--pink:#db2777;--deep:#2e1065;--yellow:#facc15;--yellowtext:#3b0764;--headline:#6d28d9}",
     ":root{--bg:#150a26;--surface:#221340;--wash:#2e1a52;--border:#3a2566;--text:#f5f0ff;--dim:#b9aec9;--purple:#6d28d9;--pink:#db2777;--deep:#2e1065;--yellow:#facc15;--yellowtext:#3b0764;--headline:#f9a8d4}")
must(".search{display:flex;align-items:center;gap:8px;background:#fff;border-radius:16px;padding:2px 14px;margin-top:14px;box-shadow:0 6px 18px rgba(0,0,0,.2)}",
     ".search{display:flex;align-items:center;gap:8px;background:#221340;border-radius:16px;padding:2px 14px;margin-top:14px;box-shadow:0 6px 18px rgba(0,0,0,.2)}")
must(".search input{flex:1;border:0;outline:0;padding:11px 0;font-size:16px;color:#1e1033;background:transparent}",
     ".search input{flex:1;border:0;outline:0;padding:11px 0;font-size:16px;color:#f5f0ff;background:transparent}")
must(".search input::placeholder{color:#6d6480}",
     ".search input::placeholder{color:#b9aec9}")
must("nav.tabs{position:fixed;left:0;right:0;bottom:0;z-index:30;background:rgba(255,255,255,.97);border-top:1px solid var(--border);box-shadow:0 -4px 20px rgba(59,7,100,.12);padding-bottom:env(safe-area-inset-bottom)}",
     "nav.tabs{position:fixed;left:0;right:0;bottom:0;z-index:30;background:rgba(34,19,64,.97);border-top:1px solid var(--border);box-shadow:0 -4px 20px rgba(59,7,100,.12);padding-bottom:env(safe-area-inset-bottom)}")
must("nav.tabs button.on .ic{background:#f5f0ff}",
     "nav.tabs button.on .ic{background:#3a2566}")
must(".tophead .hlist{background:rgba(255,255,255,.97);margin-top:12px}",
     ".tophead .hlist{background:#221340;margin-top:12px}")
must(".trendnote{margin-top:10px;background:#fff7ed;border:1px solid #fdba74;color:#9a3412;border-radius:12px;padding:10px 12px;font-size:13px;font-weight:600}",
     ".trendnote{margin-top:10px;background:rgba(250,204,21,.12);border:1px solid #facc15;color:#fde68a;border-radius:12px;padding:10px 12px;font-size:13px;font-weight:600}")

# ---- 4. Top safe-area margin: sticky chips no longer stick at y=0 ----
must(".chips{position:sticky;top:0;z-index:20;background:linear-gradient(120deg,#6d28d9,#db2777);padding:14px;border-radius:0 0 20px 20px;display:flex;flex-wrap:wrap;gap:8px;box-shadow:0 4px 14px rgba(109,40,217,.3)}",
     ".chips{position:sticky;top:30px;z-index:20;background:linear-gradient(120deg,#6d28d9,#db2777);padding:14px;border-radius:0 0 20px 20px;display:flex;flex-wrap:wrap;gap:8px;box-shadow:0 4px 14px rgba(109,40,217,.3)}")

# ---- 5. Date card CSS (before .toast rule) ----
must(".toast{position:fixed;",
     """.datecard{margin-top:4px;background:linear-gradient(135deg,#2e1065,#6d28d9 55%,#db2777);border-radius:20px;padding:14px 16px 12px;box-shadow:0 4px 16px rgba(109,40,217,.3)}
.dc-row{display:flex;gap:10px}
.dc-col{flex:1;min-width:0}
.dc-label{display:block;font-size:11px;font-weight:700;color:rgba(255,255,255,.75)}
.dc-date{display:block;font-size:14px;color:#fff;white-space:nowrap;margin-top:2px}
.dc-sub{display:block;font-size:11px;color:rgba(255,255,255,.85);margin-top:2px}
.dc-hijri-ord{color:#facc15;font-weight:700}
.dc-note{margin-top:8px;font-size:11px;color:rgba(255,255,255,.7)}
.toast{position:fixed;""")

# ---- 6. Date card HTML at the very top of the header, above the pills row ----
must('''    <div class="pills">
      <span class="pill" id="todayPill"></span>''',
     '''    <div class="datecard" id="dateCard">
      <div class="dc-row">
        <div class="dc-col"><span class="dc-label">বাংলা তারিখ</span><b class="dc-date" id="bnDate"></b><span class="dc-sub" id="bnSeason"></span></div>
        <div class="dc-col"><span class="dc-label">আরবি তারিখ</span><b class="dc-date" id="hijriDate"></b><span class="dc-sub dc-hijri-ord" id="hijriOrd"></span></div>
      </div>
      <div class="dc-note">হিজরি · চাঁদ দেখার উপর নির্ভরশীল</div>
    </div>
    <div class="pills">
      <span class="pill" id="todayPill"></span>''')

# ---- 7. Date logic JS (Hijri month name ONLY from the hardcoded Bengali array) ----
date_js = '''// ---- Date card: Bangla + Hijri dates. The Hijri month NAME comes ONLY from
// the hardcoded Bengali array below, never from Intl, so it can NEVER render
// as an English month abbreviation. ----
var HIJRI_MONTHS_BN=["মুহররম","সফর","রবিউল আউয়াল","রবিউস সানি","জমাদিউল আউয়াল","জমাদিউস সানি","রজব","শাবান","রমজান","শাওয়াল","জিলকদ","জিলহজ্জ"];
var HIJRI_ORD=["১ম","২য়","৩য়","৪র্থ","৫ম","৬ষ্ঠ","৭ম","৮ম","৯ম","১০ম","১১শ","১২শ"];
var BANGLA_MONTHS=["বৈশাখ","জ্যৈষ্ঠ","আষাঢ়","শ্রাবণ","ভাদ্র","আশ্বিন","কার্তিক","অগ্রহায়ণ","পৌষ","মাঘ","ফাল্গুন","চৈত্র"];
var BANGLA_LEN=[31,31,31,31,31,31,30,30,30,30,29,30];
var BANGLA_SEASONS=["গ্রীষ্ম","গ্রীষ্ম","বর্ষা","বর্ষা","শরৎ","শরৎ","হেমন্ত","হেমন্ত","শীত","শীত","বসন্ত","বসন্ত"];
function dhakaParts(dt){
  var o={day:0,month:0,year:0};
  new Intl.DateTimeFormat("en-GB",{timeZone:"Asia/Dhaka",day:"numeric",month:"numeric",year:"numeric"}).formatToParts(dt).forEach(function(p){if(p.type==="day")o.day=+p.value;else if(p.type==="month")o.month=+p.value;else if(p.type==="year")o.year=+p.value;});
  return o;
}
function banglaDateParts(y,mo,day){
  var leap=((y%4===0&&y%100!==0)||y%400===0);
  var L=BANGLA_LEN.slice(); if(leap)L[10]=30;
  var cur=Date.UTC(y,mo-1,day), start=Date.UTC(y,3,14), by, diff;
  if(cur>=start){by=y-593;diff=Math.round((cur-start)/86400000);}
  else{by=y-594;diff=Math.round((cur-Date.UTC(y-1,3,14))/86400000);}
  var mi=0; while(mi<12&&diff>=L[mi]){diff-=L[mi];mi++;}
  return {day:diff+1,month:mi+1,monthName:BANGLA_MONTHS[mi],year:by,season:BANGLA_SEASONS[mi]};
}
function kuwaitiHijri(jd){
  var l=Math.floor(jd)-1948440+10632;
  var n=Math.floor((l-1)/10631); l=l-10631*n+354;
  var j=Math.floor((10985-l)/5316)*Math.floor((50*l)/17719)+Math.floor(l/5670)*Math.floor((43*l)/15238);
  l=l-Math.floor((30-j)/15)*Math.floor((17719*j)/50)-Math.floor(j/16)*Math.floor((15238*j)/43)+29;
  var m=Math.floor((24*l)/709); var d=l-Math.floor((709*m)/24); var yy=30*n+j-30;
  return [d,m,yy];
}
function hijriDateParts(y,mo,day){
  var res=null;
  try{
    var prev=new Date(Date.UTC(y,mo-1,day)-86400000);
    var fmt=new Intl.DateTimeFormat("en-u-ca-islamic-umalqura",{day:"numeric",month:"numeric",year:"numeric",timeZone:"Asia/Dhaka"});
    var dd=0,mm=0,yy=0;
    fmt.formatToParts(prev).forEach(function(p){if(p.type==="day")dd=+p.value;else if(p.type==="month")mm=+p.value;else if(p.type==="year")yy=+p.value;});
    if(dd>=1&&dd<=30&&mm>=1&&mm<=12&&yy>=1400&&yy<=1500)res={day:dd,month:mm,year:yy};
  }catch(e){}
  if(!res){
    var a=Math.floor((14-mo)/12), yy2=y+4800-a, mm2=mo+12*a-3;
    var jd=day+Math.floor((153*mm2+2)/5)+365*yy2+Math.floor(yy2/4)-Math.floor(yy2/100)+Math.floor(yy2/400)-32045-1;
    var k=kuwaitiHijri(jd); res={day:k[0],month:k[1],year:k[2]};
  }
  res.monthName=HIJRI_MONTHS_BN[res.month-1];
  res.ordinal=HIJRI_ORD[res.month-1];
  return res;
}
function bnNum(n){return String(n).replace(/[0-9]/g,function(d){return "০১২৩৪৫৬৭৮৯"[+d];});}
function renderDateCard(){
  var dp=dhakaParts(new Date());
  var b=banglaDateParts(dp.year,dp.month,dp.day);
  var h=hijriDateParts(dp.year,dp.month,dp.day);
  var bnEl=document.getElementById("bnDate"), hjEl=document.getElementById("hijriDate"),
      bsEl=document.getElementById("bnSeason"), hoEl=document.getElementById("hijriOrd");
  if(bnEl)bnEl.textContent=bnNum(b.day)+" "+b.monthName+" "+bnNum(b.year);
  if(bsEl)bsEl.textContent=b.season+" ঋতু";
  if(hjEl)hjEl.textContent=bnNum(h.day)+" "+h.monthName+" "+bnNum(h.year);
  if(hoEl)hoEl.textContent="হিজরি "+h.ordinal+" মাস";
}
'''
must('document.getElementById("todayPill").textContent=new Intl.DateTimeFormat("bn-BD",{weekday:"long",day:"numeric",month:"long",year:"numeric",timeZone:"Asia/Dhaka"}).format(new Date());',
     date_js + 'renderDateCard();\nsetInterval(renderDateCard,60000);\ndocument.getElementById("todayPill").textContent=new Intl.DateTimeFormat("bn-BD",{weekday:"long",day:"numeric",month:"long",year:"numeric",timeZone:"Asia/Dhaka"}).format(new Date());')

# hourly interval also refreshes the date card
must("setInterval(function(){refreshHeadlines(true);},3600000);",
     "setInterval(function(){renderDateCard();refreshHeadlines(true);},3600000);")

open(P, "w", encoding="utf-8").write(s)
print("OK updated", P, "bytes:", len(s))

# ---- 8. Version bump: 1.2 -> 1.3 ----
bg = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/android/app/build.gradle"
g = open(bg, encoding="utf-8").read()
assert "versionCode 3" in g and 'versionName "1.2"' in g
g = g.replace("versionCode 3", "versionCode 4").replace('versionName "1.2"', 'versionName "1.3"')
open(bg, "w", encoding="utf-8").write(g)
pj = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/package.json"
p = open(pj, encoding="utf-8").read()
assert '"version":"1.2.0"' in p
p = p.replace('"version":"1.2.0"', '"version":"1.3.0"')
open(pj, "w", encoding="utf-8").write(p)
print("OK version bumped to 1.3 (versionCode 4)")
