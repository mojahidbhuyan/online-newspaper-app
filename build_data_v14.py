#!/usr/bin/env python3
"""NOTE (2026-12-07 13:57:54 UTC): this script's output data-v14.json
(157 headlines, RSS-merge) was overwritten on disk by a fresh getHome
server snapshot (158 headlines, fetchedAt 2026-12-07T13:57:23.849Z,
ids 2719-2876), which update_v14.py actually used. This script is
kept only as a record of the independent RSS cross-check (its 26
fresh items match the snapshot's newest items).

Build data-v14.json for the Online Newspaper APK v1.4.

Sources (2026-12-07, ~19:55 Dhaka):
- Base: data-v13.json (artifact getHome/refreshHeadlines snapshot,
  176 headlines, fetchedAt 2026-12-07T13:06:08.600Z).
- Fresh সর্বশেষ items fetched directly from the same 8 RSS feeds the
  APK's own refreshHeadlines() uses. 4 feeds returned fresh items:
  Prothom Alo (7), Channel i (7), Daily Bangladesh (7), Prothom Alo
  English (5) = 26 items. The other 4 feeds did not contribute:
  BBC Bengali is blocked by the browser-fetch policy, TBS and NTV
  served stale cached feeds (2021 / Jan 2025 items), Daily Star
  returned flattened article bodies instead of an item list.
  NOTE: the artifact getHome/refreshHeadlines actions could not be
  invoked from this build session (no invoke_action tool available to
  the builder), so the sectioned lists come from the v13 server
  snapshot below, and only সর্বশেষ was refreshed from RSS.
- 24-hour rule: every headline older than 24h is dropped (20 items
  dropped, mostly স্বাস্থ্য items from 2026-12-03..05). Items with no
  publishedAt (BBC live blogs) are kept - they are live/current.
- সর্বশেষ merge: fresh RSS items + kept v13 সর্বশেষ items, deduped
  by URL, sorted newest-first, capped at 54 (same cap as the APK's
  refreshHeadlines). Sectioned/trending items are kept as-is.
- Paper colours: the 7 amber/yellow brand colours are replaced with
  purple/pink so no yellow vibe remains on any card:
  #f59e0b (সময়ের আলো, সুপ্রভাত বাংলাদেশ), #a16207 (সময়ের
  কণ্ঠস্বর, সোনার দেশ), #b45309 (সংবাদ, গণকণ্ঠ, সোনালী সংবাদ).
  Orange #ea580c is kept - it is orange, not yellow.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/online-newspaper-app-apk/data-v13.json"
OUT = "/home/hatch/workspace/online-newspaper-app-apk/data-v14.json"
NOW = datetime.now(timezone.utc)
print("build time (UTC):", NOW.isoformat())

d = json.load(open(BASE, encoding="utf-8"))
assert len(d["papers"]) == 87 and len(d["headlines"]) == 176

FRESH = [
    # Prothom Alo (https://www.prothomalo.com/feed, crawled 2026-12-07 13:52 UTC)
    ("প্রথম আলো", "ছাত্রদলের পরিচয়ে চাঁদা চাইতে গিয়ে ছাত্রদল নেতার হাতেই আটক",
     "https://www.prothomalo.com/bangladesh/district/6bek9j6qyl", "2026-12-07T13:43:56.000Z"),
    ("প্রথম আলো", "হিজাব পরার শর্তে মোটরসাইকেলের লাইসেন্স পাবেন ইরানি নারীরা",
     "https://www.prothomalo.com/video/international/9jnoef4a5h", "2026-12-07T13:40:59.000Z"),
    ("প্রথম আলো", "হিজাব পরার শর্তে মোটরসাইকেলের লাইসেন্স পাবেন ইরানি নারীরা",
     "https://www.prothomalo.com/video/international/otnna95xwv", "2026-12-07T13:40:48.000Z"),
    ("প্রথম আলো", "হুম্মাম কাদেরকে ছাড়তে হাসিনাকে দুবার অনুরোধ করেছিলেন সাবেক ডিজিএফআইপ্রধান",
     "https://www.prothomalo.com/video/bangladesh/phfcwv2p6n", "2026-12-07T13:36:08.000Z"),
    ("প্রথম আলো", "নাঈমের ফিফটি, বাংলাদেশ বিপদেই আছে",
     "https://www.prothomalo.com/sports/cricket/dfp74p3w10", "2026-12-07T10:54:58.000Z"),
    ("প্রথম আলো", "কেএনএফের দায় নেবেন না বমরা, তিন জিম্মির মুক্তির আলোচনায় কমিটি গঠন",
     "https://www.prothomalo.com/bangladesh/district/hul4gvvfq8", "2026-12-07T13:35:38.000Z"),
    ("প্রথম আলো", "চিকিৎসা, ভ্রমণ, হোটেল বুকিং, শিক্ষাসহ নানা খাতে বিদেশে লেনদেনে ৩০০ ডলারের সীমা থাকছে না",
     "https://www.prothomalo.com/business/bank/hf3x1ab78t", "2026-12-07T13:26:54.000Z"),
    # Channel i (https://www.channelionline.com/rss.xml, crawled 2026-12-07 13:53 UTC)
    ("চ্যানেল আই", "আধিপত্যবাদ ও ফ্যাসিবাদ মোকাবেলায় শর্তহীন জাতীয় ঐক্যের আহ্বান রাশেদ খাঁনের",
     "https://www.channelionline.com/rashed-khan-calls-unconditional-national-unity-counter-hegemonism/", "2026-12-07T13:52:53.000Z"),
    ("চ্যানেল আই", "বুফনের চোখে পেনাল্টিতে কে সেরা",
     "https://www.channelionline.com/gianluigi-buffon-cristiano-ronaldo-lead-sports/", "2026-12-07T13:44:22.000Z"),
    ("চ্যানেল আই", "১০ থেকে ১৫ ডিসেম্বর জাতীয় স্মৃতিসৌধে সর্বসাধারণের প্রবেশ নিষেধ",
     "https://www.channelionline.com/december-10-15-national-memorial-closed/", "2026-12-07T13:40:58.000Z"),
    ("চ্যানেল আই", "আফ্রিকার জঙ্গলে অ্যাকশন দৃশ্যে জয়া, নতুন সিনেমার ইঙ্গিত?",
     "https://www.channelionline.com/jaya-africa-jungle-action-scene/", "2026-12-07T13:40:48.000Z"),
    ("চ্যানেল আই", "শিশুবান্ধব সেবা নিশ্চিতে কক্সবাজারে পুলিশ কর্মকর্তাদের কর্মশালা",
     "https://www.channelionline.com/cox-bazar-police-workshop-child-friendly-service/", "2026-12-07T13:39:48.000Z"),
    ("চ্যানেল আই", "নগর স্বাস্থ্যসেবা মানে হাসপাতালবহুল শহর নয়",
     "https://www.channelionline.com/city-health-service-not-hospital-filled/", "2026-12-07T13:36:20.000Z"),
    ("চ্যানেল আই", "ময়মনসিংহে গুরু নানকের ৫৫৭তম জন্মজয়ন্তী উদযাপন",
     "https://www.channelionline.com/guru-nanak-557th-birth-anniversary-celebration/", "2026-12-07T13:30:28.000Z"),
    # Daily Bangladesh (https://www.daily-bangladesh.com/rss.xml, crawled 2026-12-07 13:54 UTC;
    # feed labels Dhaka-local times as +0000 - same convention as the v13 snapshot)
    ("ডেইলি বাংলাদেশ", "বিশ্বে ১৫ পেশার চাহিদা বাড়বে, বিলুপ্তির ঝুঁকিতে ১৫টি",
     "https://daily-bangladesh.com/job-corner/544358", "2026-12-07T19:39:00.000Z"),
    ("ডেইলি বাংলাদেশ", "মদনে বিনামূল্যে বীজ-সার পেয়ে হাসি ফুটলো কৃষকের মুখে",
     "https://daily-bangladesh.com/country/544357", "2026-12-07T19:30:00.000Z"),
    ("ডেইলি বাংলাদেশ", "শীতের আগমনে লেপ তোষক তৈরিতে ব্যাস্ত কেন্দুয়ার কারিগররা",
     "https://daily-bangladesh.com/country/544356", "2026-12-07T19:28:00.000Z"),
    ("ডেইলি বাংলাদেশ", "আট শতাংশের নিচে নামল মূল্যস্ফীতি",
     "https://daily-bangladesh.com/economy/544354", "2026-12-07T19:10:00.000Z"),
    ("ডেইলি বাংলাদেশ", "প্রাথমিকে ৫০ হাজার শিক্ষক নিয়োগের পরিকল্পনা",
     "https://daily-bangladesh.com/national/544353", "2026-12-07T18:45:00.000Z"),
    ("ডেইলি বাংলাদেশ", "বাংলাদেশ-চীনের তিস্তা পরিকল্পনা নস্যাৎ করতে ভারতের উদ্যোগ",
     "https://daily-bangladesh.com/national/544351", "2026-12-07T18:18:00.000Z"),
    ("ডেইলি বাংলাদেশ", "পোষ্য কোটা বাতিল না হলে ভর্তি পরীক্ষা হতে দেবেন না চবি শিক্ষার্থীরা",
     "https://daily-bangladesh.com/campus/544350", "2026-12-07T18:15:00.000Z"),
    # Prothom Alo English (https://en.prothomalo.com/feed, crawled 2026-12-07 13:55 UTC)
    ("Prothom Alo English", "HC directs removal of suckermouth catfish from rivers, water bodies",
     "https://en.prothomalo.com/bangladesh/ep1jnr4f1a", "2026-12-07T13:28:02.000Z"),
    ("Prothom Alo English", "Ganges water sharing: India responds to Bangladesh's letter on meeting to renew treaty",
     "https://en.prothomalo.com/bangladesh/cdofwx0ep6", "2026-12-07T13:03:14.000Z"),
    ("Prothom Alo English", "Israel's Eisenkot announces new government, set to unseat Netanyahu",
     "https://en.prothomalo.com/international/middle-east/4qtu3hvqfl", "2026-12-07T13:00:27.000Z"),
    ("Prothom Alo English", "\u201cReturn our people or face the consequences\u201d: Foreign affairs state minister warns KNF",
     "https://en.prothomalo.com/bangladesh/ptqusjbtde", "2026-12-07T12:54:33.000Z"),
    ("Prothom Alo English", "GDP figures high, but what does inequality data tell us?",
     "https://en.prothomalo.com/opinion/op-ed/lt5ssur1sl", "2026-12-07T12:14:47.000Z"),
]
assert len(FRESH) == 26, len(FRESH)

def age_h(pa):
    if not pa:
        return None
    return (NOW - datetime.fromisoformat(pa.replace("Z", "+00:00"))).total_seconds() / 3600

# ---- 24-hour filter on the v13 snapshot ----
kept, dropped = [], []
for h in d["headlines"]:
    a = age_h(h.get("publishedAt"))
    if a is None or a <= 24:
        kept.append(h)
    else:
        dropped.append(h)
from collections import Counter
print("v13 kept:", len(kept), "dropped (>24h):", len(dropped), dict(Counter(h["section"] for h in dropped)))
assert len(kept) == 156 and len(dropped) == 20, (len(kept), len(dropped))
assert all(age_h(h.get("publishedAt")) is None or age_h(h.get("publishedAt")) <= 24 for h in kept)

# ---- merge fresh সর্বশেষ (dedupe by URL, newest first, cap 54) ----
fresh = [{"id": 3000 + i, "publishedAt": pa, "section": "সর্বশেষ",
          "source": src, "title": t, "url": u}
         for i, (src, t, u, pa) in enumerate(FRESH)]
latest = [h for h in kept if h["section"] == "সর্বশেষ"]
seen = {h["url"] for h in fresh}
merged_latest = fresh + [h for h in latest if h["url"] not in seen]
merged_latest.sort(key=lambda h: h.get("publishedAt") or "", reverse=True)
merged_latest = merged_latest[:54]
print("fresh RSS items:", len(fresh), "| merged সর্বশেষ:", len(merged_latest),
      "| newest:", merged_latest[0]["publishedAt"], "| oldest kept in সর্বশেষ:", merged_latest[-1].get("publishedAt"))
assert merged_latest[0]["publishedAt"] >= "2026-12-07T13:52:00", merged_latest[0]

out_headlines = merged_latest + [h for h in kept if h["section"] != "সর্বশেষ"]
counts = Counter(h["section"] for h in out_headlines)
print("section counts:", dict(counts), "total:", len(out_headlines))
assert counts["ট্রেন্ডিং-বাংলাদেশ"] == 10 and counts["ট্রেন্ডিং-আন্তর্জাতিক"] == 9
assert counts["স্বাস্থ্য"] == 5

# ---- Trending-Bangladesh safety check ----
BAD = ["আনন্দবাজার", "anandabazar", "abp", "thewall", "কলকাতা",
       "kolkata", "পশ্চিমবঙ্গ", "west bengal"]
for h in out_headlines:
    if h["section"] == "ট্রেন্ডিং-বাংলাদেশ":
        blob = (h["source"] + " " + h["title"]).lower()
        assert not any(b in blob for b in BAD), f"Indian item in Trending-BD: {h}"
print("Trending-BD sources:", [h["source"] for h in out_headlines if h["section"] == "ট্রেন্ডিং-বাংলাদেশ"])

# ---- paper colours: replace amber/yellow with purple/pink ----
FIX = {"#f59e0b": "#d946ef", "#a16207": "#c026d3", "#b45309": "#7c3aed"}
# per-paper variety so the three #b45309 papers do not all land on one colour
PER_PAPER = {17: "#d946ef", 69: "#7c3aed", 20: "#7c3aed", 28: "#c026d3",
             71: "#d946ef", 42: "#d946ef", 72: "#c026d3"}
changed = []
for p in d["papers"]:
    if p["color"].lower() in FIX:
        assert p["id"] in PER_PAPER, p
        old = p["color"]
        p["color"] = PER_PAPER[p["id"]]
        changed.append((p["id"], p["nameBn"], old, p["color"]))
print("paper colours changed:", changed)
assert len(changed) == 7, changed
assert not any(p["color"].lower() in FIX for p in d["papers"])
assert len(d["papers"]) == 87

fetched_at = NOW.strftime("%Y-%m-%dT%H:%M:%S.000Z")
out = {"categories": d["categories"], "headlineSections": d["headlineSections"],
       "headlines": out_headlines, "headlinesFetchedAt": fetched_at,
       "papers": d["papers"]}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE", OUT, "fetchedAt:", fetched_at, "headlines:", len(out_headlines))
