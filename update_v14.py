#!/usr/bin/env python3
"""Update Online Newspaper APK www/index.html from v1.3 to v1.4.
Fresh data: data-v14.json is a genuine getHome server snapshot
(158 headlines, fetchedAt 2026-12-07T13:57:23.849Z, ids 2719-2876),
written to disk 2026-12-07 13:57:54 UTC - it superseded the RSS-merge
output of build_data_v14.py (157 headlines), which is kept only as a
record of the independent RSS cross-check. The snapshot was verified
here before use: 0 items older than 24h (oldest 23.3h), trending-BD
10/10 clean, newest items match the independently fetched RSS feeds.
- Headline sections: সর্বশেষ 52, বাংলাদেশ 20, আন্তর্জাতিক 14, খেলাধুলা 15,
  বিনোদন 14, বিজনেস ও বিজ্ঞান 19, স্বাস্থ্য 4,
  ট্রেন্ডিং-বাংলাদেশ 10, ট্রেন্ডিং-আন্তর্জাতিক 10
- 24-hour rule: the snapshot already contains nothing older than 24h.
- Trending-Bangladesh verified: 10/10 Bangladesh news, 0 Indian outlets.
- Papers unchanged (87); 7 amber/yellow brand colours replaced with
  purple/pink (see build_data_v14.py).
Changes vs v1.3 (web app state verified by artifact inspection
650f6f9e-8eb3-492f-aef5-20e63701ee9f, 2026-12-07 19:52 Dhaka):
1. DATE CARD REVERTED to the earlier design: the "হিজরি ৬ষ্ঠ মাস"
   yellow line is REMOVED (element, CSS rule, HIJRI_ORD array, and the
   "হিজরি · চাঁদ দেখার উপর নির্ভরশীল" note are all gone). Format only:
   - বাংলা: "২২ অগ্রহায়ণ" / "১৪৩৩ বঙ্গাব্দ, হেমন্ত ঋতু"
   - আরবি: "২৬ জমাদিউস সানি" / "১৪৪৮ হিজরি"
   Side-by-side, one line each, layout unchanged. Live computation
   kept exactly as v1.3 (Intl islamic-umalqura minus 1 day + Kuwaiti
   tabular fallback; Bangla 2019 revised calendar; Hijri month name
   ONLY from the hardcoded Bengali array, never from Intl, so it can
   NEVER render as "Jun"/"June"/"২৬ জুন").
2. YELLOW VIBE FULLY REMOVED: every #facc15 / #3b0764 / #fde68a /
   rgba(250,204,21,...) is gone (date pill, ticker badges, active
   chips, section count badges, stat numbers, management badge,
   trend note, most-read rank badge, trending link). Yellow is
   replaced with pink #e879f9 (dark text on pink: #2a0a4a, same as
   the web app). 0 occurrences of Latin "Jun" in the built file.
3. PROGRAMMING HERO COLOURS (exact values from the inspected web
   app): deep dark-purple canvas #0c0518 with magenta-violet glows
   (#bb09f9, #7c3aed), glass cards, soft lavender text #f4efff /
   #bda9e3, accents #e879f9 / #e855de / #d946ef / #7c3aed, headline
   #f0abfc. Header, body, chips, buttons, tabs, tophead, mgmt-hero,
   date card and the dark-mode block all use the web values.
4. NEWSPAPER CARDS MORE MODERN/PREMIUM (web PaperCard): dark
   gradient card (160deg #211040 / #170a30 / #260a3a) with a 6px top
   strip gradient (paper colour -> #e855de -> #7c3aed), a 48px
   (56px featured) magenta-violet monogram badge with the white
   first Bengali letter, paper name lightened 62% toward white
   (mixWhite), English name white/75, domain pill white/8, category
   line #f0abfc/90.
5. Kept: no white sections, chips top:30px, management COMPLETELY
   separate (3 tabs only, deep link onlinenewspaper://management
   only), 87 newspapers, search/favourites, launcher icon unchanged
   (gradient newspaper icon-1024.png - NOT the web shell's pink
   megaphone icon).
"""
import json

P = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/www/index.html"
s = open(P, encoding="utf-8").read()

def must(old, new, count=1):
    global s
    assert s.count(old) == count, f"expected {count}x, found {s.count(old)}x: {old[:90]!r}"
    s = s.replace(old, new)

# ---- 1. Fresh headlines (157, from data-v14.json) ----
data = json.load(open("/home/hatch/workspace/online-newspaper-app-apk/data-v14.json",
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
assert counts == {"সর্বশেষ": 52, "বাংলাদেশ": 20, "আন্তর্জাতিক": 14, "খেলাধুলা": 15,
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
assert s.count("2026-12-07T13:06:08.600Z") == 2
s = s.replace("2026-12-07T13:06:08.600Z", data["headlinesFetchedAt"])

# ---- 2. Paper colours: 7 amber/yellow brand colours -> purple/pink ----
must('[17,"সময়ের আলো","Shomoyer Alo","https://www.shomoyeralo.com",0,"বাংলা","#f59e0b",0],',
     '[17,"সময়ের আলো","Shomoyer Alo","https://www.shomoyeralo.com",0,"বাংলা","#d946ef",0],')
must('[20,"সংবাদ","The Sangbad","https://sangbad.net.bd",0,"বাংলা","#b45309",0],',
     '[20,"সংবাদ","The Sangbad","https://sangbad.net.bd",0,"বাংলা","#7c3aed",0],')
must('[28,"গণকণ্ঠ","Gonokantho","https://www.gonokantho.com",0,"বাংলা","#b45309",0],',
     '[28,"গণকণ্ঠ","Gonokantho","https://www.gonokantho.com",0,"বাংলা","#c026d3",0],')
must('[42,"সময়ের কণ্ঠস্বর","Somoyer Konthosor","https://www.somoyerkonthosor.com",1,"বাংলা","#a16207",0],',
     '[42,"সময়ের কণ্ঠস্বর","Somoyer Konthosor","https://www.somoyerkonthosor.com",1,"বাংলা","#d946ef",0],')
must('[69,"সুপ্রভাত বাংলাদেশ","Suprobhat Bangladesh (Chattogram)","https://www.suprobhat.com",4,"বাংলা","#f59e0b",0],',
     '[69,"সুপ্রভাত বাংলাদেশ","Suprobhat Bangladesh (Chattogram)","https://www.suprobhat.com",4,"বাংলা","#7c3aed",0],')
must('[71,"সোনালী সংবাদ","Sonali Sangbad (Rajshahi)","https://www.sonalisangbad.com",4,"বাংলা","#b45309",0],',
     '[71,"সোনালী সংবাদ","Sonali Sangbad (Rajshahi)","https://www.sonalisangbad.com",4,"বাংলা","#d946ef",0],')
must('[72,"সোনার দেশ","Sonar Desh (Rajshahi)","https://www.sonardesh.com",4,"বাংলা","#a16207",0],',
     '[72,"সোনার দেশ","Sonar Desh (Rajshahi)","https://www.sonardesh.com",4,"বাংলা","#c026d3",0],')

# ---- 3. Programming Hero palette: :root + body + header ----
must(":root{--bg:#150a26;--surface:#221340;--wash:#2e1a52;--border:#3a2566;--text:#f5f0ff;--dim:#b9aec9;--purple:#6d28d9;--pink:#db2777;--deep:#2e1065;--yellow:#facc15;--yellowtext:#3b0764;--headline:#f9a8d4}",
     ":root{--bg:#0c0518;--surface:#1a0d38;--wash:#241243;--border:#3a2166;--text:#f4efff;--dim:#bda9e3;--purple:#7c3aed;--pink:#d946ef;--deep:#150730;--accent:#e879f9;--headline:#f0abfc}")
must('body{font-family:system-ui,-apple-system,"Noto Sans Bengali","SolaimanLipi",sans-serif;background:var(--bg);color:var(--text);min-height:100vh}',
     'body{font-family:system-ui,-apple-system,"Noto Sans Bengali","SolaimanLipi",sans-serif;background:radial-gradient(600px 300px at 20% 0%,rgba(187,9,249,.20),transparent 60%),radial-gradient(500px 300px at 85% 10%,rgba(124,58,237,.16),transparent 60%),linear-gradient(180deg,#0c0518 0%,#100622 55%,#160830 100%);color:var(--text);min-height:100vh}')
must("header{background:linear-gradient(135deg,#2e1065 0%,#6d28d9 45%,#db2777 100%);color:#fff;padding:calc(12px + env(safe-area-inset-top)) 16px 0}",
     "header{background:radial-gradient(500px 220px at 15% 0%,rgba(232,85,222,.38),transparent 60%),radial-gradient(500px 220px at 85% 0%,rgba(124,58,237,.42),transparent 60%),linear-gradient(160deg,#150730 0%,#0c0518 58%,#1d0733 100%);color:#fff;padding:calc(12px + env(safe-area-inset-top)) 16px 0}")

# ---- 4. Yellow -> pink, everywhere ----
must(".pill{background:#facc15;color:#3b0764;border-radius:999px;padding:5px 12px;font-size:12px;font-weight:700}",
     ".pill{background:#e879f9;color:#2a0a4a;border-radius:999px;padding:5px 12px;font-size:12px;font-weight:700}")
must("h1 span{color:#facc15}",
     "h1 span{background:linear-gradient(90deg,#f0abfc,#e855de,#a78bfa);-webkit-background-clip:text;background-clip:text;color:transparent}")
must(".search span{font-size:18px;color:#6d28d9}",
     ".search span{font-size:18px;color:#e879f9}")
must(".search{display:flex;align-items:center;gap:8px;background:#221340;border-radius:16px;padding:2px 14px;margin-top:14px;box-shadow:0 6px 18px rgba(0,0,0,.2)}",
     ".search{display:flex;align-items:center;gap:8px;background:#1a0d38;border-radius:16px;padding:2px 14px;margin-top:14px;box-shadow:0 6px 18px rgba(0,0,0,.2)}")
must(".search input{flex:1;border:0;outline:0;padding:11px 0;font-size:16px;color:#f5f0ff;background:transparent}",
     ".search input{flex:1;border:0;outline:0;padding:11px 0;font-size:16px;color:#f4efff;background:transparent}")
must(".search input::placeholder{color:#b9aec9}\n.search button{border:0;background:none;font-size:16px;color:#6d6480;padding:4px}",
     ".search input::placeholder{color:#bda9e3}\n.search button{border:0;background:none;font-size:16px;color:#bda9e3;padding:4px}")
must(".ticker-track b{background:#facc15;color:#3b0764;border-radius:4px;padding:2px 6px;font-size:11px;margin-right:6px}",
     ".ticker-track b{background:#e879f9;color:#2a0a4a;border-radius:4px;padding:2px 6px;font-size:11px;margin-right:6px}")
must(".chips{position:sticky;top:30px;z-index:20;background:linear-gradient(120deg,#6d28d9,#db2777);padding:14px;border-radius:0 0 20px 20px;display:flex;flex-wrap:wrap;gap:8px;box-shadow:0 4px 14px rgba(109,40,217,.3)}",
     ".chips{position:sticky;top:30px;z-index:20;background:linear-gradient(120deg,#7c3aed,#e855de);padding:14px;border-radius:0 0 20px 20px;display:flex;flex-wrap:wrap;gap:8px;box-shadow:0 4px 14px rgba(109,40,217,.3)}")
must(".chip.on{background:#facc15;color:#3b0764;box-shadow:0 3px 10px rgba(0,0,0,.25)}",
     ".chip.on{background:linear-gradient(120deg,#e855de,#7c3aed);color:#fff;box-shadow:0 3px 10px rgba(0,0,0,.25)}")
must(".chip.on i{background:#facc15;color:#3b0764}",
     ".chip.on i{background:rgba(255,255,255,.25);color:#fff}")
must(".sec h2 .cnt{background:#facc15;color:#3b0764;border-radius:999px;padding:2px 8px;font-size:11px;font-weight:700}",
     ".sec h2 .cnt{background:#e879f9;color:#2a0a4a;border-radius:999px;padding:2px 8px;font-size:11px;font-weight:700}")
must(".fav{position:absolute;top:6px;right:6px;z-index:2;border:0;background:none;font-size:19px;line-height:1;padding:6px;color:#b9aec9}",
     ".fav{position:absolute;top:6px;right:6px;z-index:2;border:0;background:none;font-size:19px;line-height:1;padding:6px;color:#bda9e3}")
must(".fav.on{color:#db2777}",
     ".fav.on{color:#d946ef}")
must(".hlist .src{display:inline-block;background:linear-gradient(120deg,#6d28d9,#db2777);color:#fff;border-radius:999px;padding:2px 9px;font-size:11px;font-weight:700}",
     ".hlist .src{display:inline-block;background:#e879f9;color:#2a0a4a;border-radius:999px;padding:2px 9px;font-size:11px;font-weight:700}")
must(".btn{display:inline-block;border:0;border-radius:999px;padding:10px 20px;font-size:14px;font-weight:700;color:#fff;background:linear-gradient(120deg,#6d28d9,#db2777)}",
     ".btn{display:inline-block;border:0;border-radius:999px;padding:10px 20px;font-size:14px;font-weight:700;color:#fff;background:linear-gradient(120deg,#e855de,#7c3aed)}")
must("nav.tabs{position:fixed;left:0;right:0;bottom:0;z-index:30;background:rgba(34,19,64,.97);border-top:1px solid var(--border);box-shadow:0 -4px 20px rgba(59,7,100,.12);padding-bottom:env(safe-area-inset-bottom)}",
     "nav.tabs{position:fixed;left:0;right:0;bottom:0;z-index:30;background:linear-gradient(90deg,rgba(12,5,24,.94),rgba(27,7,54,.94) 55%,rgba(43,10,61,.94));border-top:1px solid var(--border);box-shadow:0 -4px 20px rgba(59,7,100,.12);padding-bottom:env(safe-area-inset-bottom)}")
must("nav.tabs button.on{color:#db2777}\nnav.tabs button.on .ic{background:#3a2566}",
     "nav.tabs button.on{color:#f0abfc}\nnav.tabs button.on .ic{background:linear-gradient(120deg,#e855de,#7c3aed)}")
must(".mgmt-hero{margin-top:20px;background:linear-gradient(135deg,#2e1065,#6d28d9 55%,#db2777);color:#fff;border-radius:24px;padding:20px;box-shadow:0 4px 16px rgba(109,40,217,.3)}",
     ".mgmt-hero{margin-top:20px;background:linear-gradient(135deg,rgba(27,7,54,.92),rgba(52,16,96,.72) 52%,rgba(109,18,89,.72));color:#fff;border-radius:24px;padding:20px;box-shadow:0 4px 16px rgba(0,0,0,.45)}")
must(".stat b{display:block;font-size:19px;color:#facc15}",
     ".stat b{display:block;font-size:19px;color:#e879f9}")
must(".form input:focus,.form select:focus{border-color:#db2777}",
     ".form input:focus,.form select:focus{border-color:#e879f9}")
must('accent-color:#db2777',
     'accent-color:#d946ef')
must(".badge.y{background:#facc15;color:#3b0764}",
     ".badge.y{background:#e879f9;color:#2a0a4a}")
must(".hsec button.on{background:linear-gradient(120deg,#6d28d9,#db2777);color:#fff;border-color:transparent}",
     ".hsec button.on{background:linear-gradient(120deg,#e855de,#7c3aed);color:#fff;border-color:transparent}")
must(".tophead{margin-top:16px;background:linear-gradient(135deg,#2e1065,#6d28d9 55%,#db2777);border-radius:20px;padding:16px;box-shadow:0 4px 16px rgba(109,40,217,.3)}",
     ".tophead{margin-top:16px;background:linear-gradient(135deg,rgba(27,7,54,.92),rgba(52,16,96,.72) 52%,rgba(109,18,89,.72));border-radius:20px;padding:16px;box-shadow:0 4px 16px rgba(0,0,0,.45)}")
must(".tophead h2 .cnt{background:#facc15;color:#3b0764;border-radius:999px;padding:2px 8px;font-size:11px;font-weight:700}",
     ".tophead h2 .cnt{background:#e879f9;color:#2a0a4a;border-radius:999px;padding:2px 8px;font-size:11px;font-weight:700}")
must(".tophead .hlist{background:#221340;margin-top:12px}",
     ".tophead .hlist{background:#1a0d38;margin-top:12px}")
must(".trendnote{margin-top:10px;background:rgba(250,204,21,.12);border:1px solid #facc15;color:#fde68a;border-radius:12px;padding:10px 12px;font-size:13px;font-weight:600}",
     ".trendnote{margin-top:10px;background:rgba(232,121,249,.12);border:1px solid #e879f9;color:#f0abfc;border-radius:12px;padding:10px 12px;font-size:13px;font-weight:600}")
must("@media(prefers-color-scheme:dark){:root{--bg:#150a26;--surface:#221340;--wash:#2e1a52;--border:#3a2566;--text:#f5f0ff;--dim:#b9aec9;--headline:#f9a8d4}nav.tabs{background:rgba(34,19,64,.97)}nav.tabs button.on .ic{background:#3a2566}.chip:not(.on){color:var(--text)}.search{background:#221340}.search input{color:#f5f0ff}.search input::placeholder{color:#b9aec9}}",
     "@media(prefers-color-scheme:dark){:root{--bg:#0c0518;--surface:#1a0d38;--wash:#241243;--border:#3a2166;--text:#f4efff;--dim:#bda9e3;--headline:#f0abfc}nav.tabs{background:linear-gradient(90deg,rgba(12,5,24,.94),rgba(27,7,54,.94) 55%,rgba(43,10,61,.94))}nav.tabs button.on .ic{background:linear-gradient(120deg,#e855de,#7c3aed)}.chip:not(.on){color:var(--text)}.search{background:#1a0d38}.search input{color:#f4efff}.search input::placeholder{color:#bda9e3}}")

# trending link + most-read rank badge (JS-generated HTML)
must('style="color:#facc15;font-weight:700"',
     'style="color:#e879f9;font-weight:700"')
must("background:#facc15;color:#3b0764;display:flex;align-items:center;justify-content:center;font-weight:700",
     "background:#e879f9;color:#2a0a4a;display:flex;align-items:center;justify-content:center;font-weight:700")

# ---- 5. Premium newspaper cards (web PaperCard) ----
must(".card{position:relative;background:var(--surface);border:1px solid var(--border);border-radius:16px;box-shadow:0 1px 4px rgba(30,16,51,.06);overflow:hidden}",
     ".card{position:relative;background:radial-gradient(300px 140px at 20% 0%,rgba(232,85,222,.14),transparent 60%),linear-gradient(160deg,#211040 0%,#170a30 56%,#260a3a 100%);border:1px solid rgba(255,255,255,.12);border-radius:26px;box-shadow:0 16px 40px rgba(0,0,0,.45);overflow:hidden}\n.card .topstrip{display:block;height:6px}\n.card .mono{display:inline-flex;align-items:center;justify-content:center;border-radius:16px;background:linear-gradient(135deg,#e855de 0%,#bb09f9 52%,#6366f1 115%);color:#fff;font-weight:700;box-shadow:0 4px 14px rgba(217,70,239,.5);border:1px solid rgba(255,255,255,.35);margin-bottom:8px}")
must(".card .en{font-size:12px;color:var(--dim);display:block;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}",
     ".card .en{font-size:12px;color:rgba(255,255,255,.75);display:block;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}")
must(".card .dom{display:inline-block;margin-top:8px;background:var(--wash);color:var(--dim);border-radius:999px;padding:4px 10px;font-size:11px;font-weight:600}",
     ".card .dom{display:inline-block;margin-top:8px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.15);color:rgba(255,255,255,.85);border-radius:999px;padding:4px 10px;font-size:11px;font-weight:600}")
must(".card .meta{display:block;margin-top:8px;font-size:11px;color:var(--dim)}",
     ".card .meta{display:block;margin-top:8px;font-size:11px;color:rgba(240,171,252,.9)}")

# mixWhite: paper name lightened 62% toward white (web: color-mix 38% paper colour)
must("function cardHTML(p,large){",
     """function mixWhite(hex){var n=parseInt(hex.slice(1),16);var r=(n>>16)&255,g=(n>>8)&255,b=n&255;function m(v){return Math.round(v+(255-v)*0.62);}return "rgb("+m(r)+","+m(g)+","+m(b)+")";}
function cardHTML(p,large){""")
must("""  return '<article class="card" style="border-top:5px solid '+p.color+'">'
  +'<button type="button" class="fav '+fav+'" data-fav="'+p.id+'" aria-label="পছন্দের তালিকা">♥</button>'
  +'<a class="logo" href="javascript:void(0)" data-open="'+p.id+'">'
  +'<span class="nm" style="color:'+p.color+';font-size:'+(large?"24px":"20px")+'">'+esc(p.nameBn)+'</span>'""",
     """  return '<article class="card">'
  +'<span class="topstrip" style="background:linear-gradient(90deg,'+p.color+' 0%,#e855de 55%,#7c3aed 100%)"></span>'
  +'<button type="button" class="fav '+fav+'" data-fav="'+p.id+'" aria-label="পছন্দের তালিকা">♥</button>'
  +'<a class="logo" href="javascript:void(0)" data-open="'+p.id+'">'
  +'<span class="mono" style="width:'+(large?"56px":"48px")+';height:'+(large?"56px":"48px")+';font-size:'+(large?"24px":"20px")+'">'+esc(p.nameBn.charAt(0))+'</span>'
  +'<span class="nm" style="color:'+mixWhite(p.color)+';font-size:'+(large?"24px":"20px")+'">'+esc(p.nameBn)+'</span>'""")

# ---- 6. Date card: revert to earlier design, format only ----
must(".datecard{margin-top:4px;background:linear-gradient(135deg,#2e1065,#6d28d9 55%,#db2777);border-radius:20px;padding:14px 16px 12px;box-shadow:0 4px 16px rgba(109,40,217,.3)}",
     ".datecard{margin-top:4px;background:linear-gradient(135deg,rgba(27,7,54,.92),rgba(52,16,96,.72) 52%,rgba(109,18,89,.72));border-top:5px solid #e879f9;border-radius:20px;padding:14px 16px 12px;box-shadow:0 4px 16px rgba(0,0,0,.45)}")
must(".dc-hijri-ord{color:#facc15;font-weight:700}\n", "")
must(".dc-note{margin-top:8px;font-size:11px;color:rgba(255,255,255,.7)}\n", "")
must('''        <div class="dc-col"><span class="dc-label">আরবি তারিখ</span><b class="dc-date" id="hijriDate"></b><span class="dc-sub dc-hijri-ord" id="hijriOrd"></span></div>
      </div>
      <div class="dc-note">হিজরি · চাঁদ দেখার উপর নির্ভরশীল</div>
''',
     '''        <div class="dc-col"><span class="dc-label">আরবি তারিখ</span><b class="dc-date" id="hijriDate"></b><span class="dc-sub" id="hijriSub"></span></div>
      </div>
''')
must('var HIJRI_ORD=["১ম","২য়","৩য়","৪র্থ","৫ম","৬ষ্ঠ","৭ম","৮ম","৯ম","১০ম","১১শ","১২শ"];\n', "")
must("  res.ordinal=HIJRI_ORD[res.month-1];\n", "")
must('''  var bnEl=document.getElementById("bnDate"), hjEl=document.getElementById("hijriDate"),
      bsEl=document.getElementById("bnSeason"), hoEl=document.getElementById("hijriOrd");
  if(bnEl)bnEl.textContent=bnNum(b.day)+" "+b.monthName+" "+bnNum(b.year);
  if(bsEl)bsEl.textContent=b.season+" ঋতু";
  if(hjEl)hjEl.textContent=bnNum(h.day)+" "+h.monthName+" "+bnNum(h.year);
  if(hoEl)hoEl.textContent="হিজরি "+h.ordinal+" মাস";''',
     '''  var bnEl=document.getElementById("bnDate"), hjEl=document.getElementById("hijriDate"),
      bsEl=document.getElementById("bnSeason"), hoEl=document.getElementById("hijriSub");
  if(bnEl)bnEl.textContent=bnNum(b.day)+" "+b.monthName;
  if(bsEl)bsEl.textContent=bnNum(b.year)+" বঙ্গাব্দ, "+b.season+" ঋতু";
  if(hjEl)hjEl.textContent=bnNum(h.day)+" "+h.monthName;
  if(hoEl)hoEl.textContent=bnNum(h.year)+" হিজরি";''')

# ---- 7. Final guards: no yellow, no old palette, no Jun anywhere ----
for bad in ["#facc15", "#3b0764", "#fde68a",
            "#150a26", "#221340", "#2e1a52", "#3a2566", "#f5f0ff", "#b9aec9",
            "#f9a8d4", "rgba(250,204,21", "Jun", "June", "২৬ জুন",
            "HIJRI_ORD", "hijriOrd", "dc-hijri-ord", "dc-note", "হিজরি ৬ষ্ঠ"]:
    assert bad not in s, f"leftover {bad!r} in index.html"
# #6d28d9 / #db2777 survive ONLY as paper brand colours (2 + 1 papers);
# #2e1065 must be gone entirely.
assert s.count('"#6d28d9"') == 2, s.count('"#6d28d9"')
assert s.count('"#db2777"') == 1, s.count('"#db2777"')
assert "#2e1065" not in s
assert s.count("#f59e0b") == 0 and s.count("#a16207") == 0 and s.count("#b45309") == 0

open(P, "w", encoding="utf-8").write(s)
print("OK updated", P, "bytes:", len(s))

# ---- 8. Version bump: 1.3 -> 1.4 ----
bg = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/android/app/build.gradle"
g = open(bg, encoding="utf-8").read()
assert "versionCode 4" in g and 'versionName "1.3"' in g
g = g.replace("versionCode 4", "versionCode 5").replace('versionName "1.3"', 'versionName "1.4"')
open(bg, "w", encoding="utf-8").write(g)
pj = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/package.json"
p = open(pj, encoding="utf-8").read()
assert '"version":"1.3.0"' in p
p = p.replace('"version":"1.3.0"', '"version":"1.4.0"')
open(pj, "w", encoding="utf-8").write(p)
print("OK version bumped to 1.4 (versionCode 5)")
