#!/usr/bin/env python3
"""Build data-v16.json for the Online Newspaper APK v1.6.

Sources (2026-12-07, ~22:10 Dhaka / 16:10 UTC):
- Base: data-v15.json (RSS-merge, 159 headlines,
  fetchedAt 2026-12-07T15:14:37.000Z).
- Fresh সর্বশেষ items fetched directly from the same RSS feeds the
  APK's own refreshHeadlines() uses, via curl + XML parse:
  Prothom Alo (7 newest), Channel i (7 newest), Daily Bangladesh
  (7 newest), Prothom Alo English (5 newest) = 26 items.
  The other feeds did not contribute: BBC Bengali 302-redirected
  (blocked), TBS served stale cached items (2019/2021), NTV 403,
  Daily Star XML has an undefined entity (unparseable) - same as v14.
  NOTE: Daily Bangladesh labels Dhaka-local times as +0000; kept
  as-is, same convention as the v13/v14 snapshots.
- 24-hour rule: every headline older than 24h is dropped. Items with
  no publishedAt (BBC live blogs) are kept - they are live/current.
- Daily Bangladesh feed URL changed: /feed now times out (000);
  /rss.xml works (same 10 items). BBC feed (feeds.bbci.co.uk) is
  reachable again (11 items, newest 3h old) but not merged - the
  v15 pattern (PA 7, CI 7, DB 7, PAE 5) is kept. TBS still stale
  (2019/2021), NTV stale (Oct 2026), Daily Star unparseable.
- সর্বশেষ merge: fresh RSS items + kept v14 সর্বশেষ items, deduped
  by URL, sorted newest-first, capped at 54 (same cap as the APK's
  refreshHeadlines). Sectioned/trending items are kept as-is (minus
  the 24h filter).
- Paper colours: data-v14.json already has the 7 amber/yellow brand
  colours replaced with purple/pink; verified again here (0 left).
"""
import json
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from collections import Counter

BASE = "/home/hatch/workspace/online-newspaper-app-apk/data-v15.json"
OUT = "/home/hatch/workspace/online-newspaper-app-apk/data-v16.json"
NOW = datetime.now(timezone.utc)
print("build time (UTC):", NOW.isoformat())

d = json.load(open(BASE, encoding="utf-8"))
assert len(d["papers"]) == 87 and len(d["headlines"]) == 159

def feed_items(path, source, take):
    t = ET.parse(path)
    items = []
    for it in t.getroot().iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        pd = (it.findtext("pubDate") or "").strip()
        if not title or not link or not pd:
            continue
        dt = parsedate_to_datetime(pd)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        items.append((dt, title, link))
    items.sort(key=lambda x: x[0], reverse=True)
    picked = items[:take]
    print(f"{source}: {len(items)} in feed, picked {len(picked)}, "
          f"newest {picked[0][0].isoformat()}, oldest picked {picked[-1][0].isoformat()}")
    return [(source, title, link, dt.strftime("%Y-%m-%dT%H:%M:%S.000Z"))
            for dt, title, link in picked]

FRESH = []
FRESH += feed_items("/tmp/pa-feed.xml", "প্রথম আলো", 7)
FRESH += feed_items("/tmp/ci-feed.xml", "চ্যানেল আই", 7)
FRESH += feed_items("/tmp/db-feed.xml", "ডেইলি বাংলাদেশ", 7)
FRESH += feed_items("/tmp/pae-feed.xml", "Prothom Alo English", 5)
assert len(FRESH) == 26, len(FRESH)
for src, t, u, pa in FRESH:
    print("  FRESH", pa, src, "|", t[:70], "|", u)

def age_h(pa):
    if not pa:
        return None
    return (NOW - datetime.fromisoformat(pa.replace("Z", "+00:00"))).total_seconds() / 3600

# ---- 24-hour filter on the v14 snapshot ----
kept, dropped = [], []
for h in d["headlines"]:
    a = age_h(h.get("publishedAt"))
    if a is None or a <= 24:
        kept.append(h)
    else:
        dropped.append(h)
print("v15 kept:", len(kept), "dropped (>24h):", len(dropped),
      dict(Counter(h["section"] for h in dropped)))
assert all(age_h(h.get("publishedAt")) is None or age_h(h.get("publishedAt")) <= 24 for h in kept)

# ---- merge fresh সর্বশেষ (dedupe by URL, newest first, cap 54) ----
fresh = [{"id": 5000 + i, "publishedAt": pa, "section": "সর্বশেষ",
          "source": src, "title": t, "url": u}
         for i, (src, t, u, pa) in enumerate(FRESH)]
latest = [h for h in kept if h["section"] == "সর্বশেষ"]
seen = {h["url"] for h in fresh}
merged_latest = fresh + [h for h in latest if h["url"] not in seen]
merged_latest.sort(key=lambda h: h.get("publishedAt") or "", reverse=True)
merged_latest = merged_latest[:54]
print("fresh RSS items:", len(fresh), "| merged সর্বশেষ:", len(merged_latest),
      "| newest:", merged_latest[0]["publishedAt"],
      "| oldest kept in সর্বশেষ:", merged_latest[-1].get("publishedAt"))

out_headlines = merged_latest + [h for h in kept if h["section"] != "সর্বশেষ"]
counts = Counter(h["section"] for h in out_headlines)
print("section counts:", dict(counts), "total:", len(out_headlines))

# ---- Trending-Bangladesh safety check ----
BAD = ["আনন্দবাজার", "anandabazar", "abp", "thewall", "কলকাতা",
       "kolkata", "পশ্চিমবঙ্গ", "west bengal"]
for h in out_headlines:
    if h["section"] == "ট্রেন্ডিং-বাংলাদেশ":
        blob = (h["source"] + " " + h["title"]).lower()
        assert not any(b in blob for b in BAD), f"Indian item in Trending-BD: {h}"
print("Trending-BD sources:", [h["source"] for h in out_headlines if h["section"] == "ট্রেন্ডিং-বাংলাদেশ"])
print("Trending-INTL count:", counts.get("ট্রেন্ডিং-আন্তর্জাতিক"))

# ---- paper colours: data-v15.json already has the 7 amber/yellow
# brand colours replaced; verify again here (0 left) so data-v16.json
# matches www. ----
AMBER = {"#f59e0b", "#a16207", "#b45309"}
PER_PAPER = {17: "#d946ef", 69: "#7c3aed", 20: "#7c3aed", 28: "#c026d3",
             71: "#d946ef", 42: "#d946ef", 72: "#c026d3"}
changed = []
for p in d["papers"]:
    if p["color"].lower() in AMBER:
        assert p["id"] in PER_PAPER, p
        old = p["color"]
        p["color"] = PER_PAPER[p["id"]]
        changed.append((p["id"], p["nameBn"], old, p["color"]))
print("paper colours changed:", changed)
assert len(changed) == 0, changed  # v15 already fixed; expect no further changes
assert not any(p["color"].lower() in AMBER for p in d["papers"])
assert len(d["papers"]) == 87

fetched_at = NOW.strftime("%Y-%m-%dT%H:%M:%S.000Z")
out = {"categories": d["categories"], "headlinesSections": d.get("headlinesSections"),
       "headlineSections": d["headlineSections"],
       "headlines": out_headlines, "headlinesFetchedAt": fetched_at,
       "papers": d["papers"]}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE", OUT, "fetchedAt:", fetched_at, "headlines:", len(out_headlines))
