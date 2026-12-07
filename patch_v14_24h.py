#!/usr/bin/env python3
"""v1.4 follow-up patch (applied on top of update_v14.py, which a parallel
run already executed): enforce the 24-hour headline rule at RUNTIME, not
just in the snapshot.
- prune24h(): drops headlines older than 24h (or undated) on load and
  after every refresh; keeps the old list if pruning would empty it.
- Headlines view note now says "শুধু শেষ ২৪ ঘণ্টার শিরোনাম".
- No palette/card/date changes here (already done by update_v14.py).
"""
P = "/home/hatch/workspace/online-newspaper-app-apk/capacitor/www/index.html"
s = open(P, encoding="utf-8").read()

def must(old, new, count=1):
    global s
    assert s.count(old) == count, f"expected {count}x, found {s.count(old)}x: {old[:90]!r}"
    s = s.replace(old, new)

assert "prune24h" not in s, "prune already present"

must("function loadState(){",
     "function prune24h(list){var cut=Date.now()-86400000;var kept=list.filter(function(x){return x.publishedAt&&new Date(x.publishedAt).getTime()>=cut;});return kept.length?kept:list;}\nfunction loadState(){")
must('if(s.headlines&&s.headlines.length&&!s.headlines[0].section){s.headlines=DEFAULT_HEADLINES.map(function(h){return{source:h[0],title:h[1],url:h[2],publishedAt:h[3],section:h[4]||"সর্বশেষ"};});s.headlinesFetchedAt="2026-12-07T13:57:23.849Z";}return s;}}catch(e){}',
     'if(s.headlines&&s.headlines.length&&!s.headlines[0].section){s.headlines=DEFAULT_HEADLINES.map(function(h){return{source:h[0],title:h[1],url:h[2],publishedAt:h[3],section:h[4]||"সর্বশেষ"};});s.headlinesFetchedAt="2026-12-07T13:57:23.849Z";}if(s.headlines)s.headlines=prune24h(s.headlines);return s;}}catch(e){}')
must("return{papers:DEFAULT_PAPERS.map(toPaper),favs:{},clicks:{},lastClicked:{},headlines:DEFAULT_HEADLINES.map(function(h,i){return{source:h[0],title:h[1],url:h[2],publishedAt:h[3],section:h[4]||\"সর্বশেষ\"}}),headlinesFetchedAt:\"2026-12-07T13:57:23.849Z\"};",
     "return{papers:DEFAULT_PAPERS.map(toPaper),favs:{},clicks:{},lastClicked:{},headlines:prune24h(DEFAULT_HEADLINES.map(function(h,i){return{source:h[0],title:h[1],url:h[2],publishedAt:h[3],section:h[4]||\"সর্বশেষ\"}})),headlinesFetchedAt:\"2026-12-07T13:57:23.849Z\"};")
must("    S.headlines=fresh.concat(kept);",
     "    S.headlines=prune24h(fresh.concat(kept));")
must("  if(S.headlinesFetchedAt)h+='<p class=\"note\">শেষ আপডেট: '+rel(S.headlinesFetchedAt)+' - শিরোনামে ক্লিক করলে মূল খবর খুলবে</p>';",
     "  if(S.headlinesFetchedAt)h+='<p class=\"note\">শেষ আপডেট: '+rel(S.headlinesFetchedAt)+' - শুধু শেষ ২৪ ঘণ্টার শিরোনাম · শিরোনামে ক্লিক করলে মূল খবর খুলবে</p>';")

# Guards: nothing else changed
assert "facc15" not in s and "yellow" not in s.lower() and "Jun" not in s
assert "হিজরি ৬ষ্ঠ" not in s and "HIJRI_ORD" not in s

open(P, "w", encoding="utf-8").write(s)
print("OK patched", P, "bytes:", len(s))
