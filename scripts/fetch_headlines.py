#!/usr/bin/env python3
"""Fetch the 8 RSS feeds SERVER-SIDE and write headlines.json.

Why this exists: the Android app (com.mojahid.onlinenewspaper) used to
fetch these RSS URLs directly from the phone. On a real Android WebView
those cross-origin RSS fetches are blocked / fail, so the app showed
"আপডেট করা যায়নি" even with internet. A server-side fetch has no CORS
problem, so GitHub Actions runs this script every 30 minutes and the app
fetches the resulting single JSON file instead.

Rules (same as the old in-app logic, v1.15):
  * up to 7 items per feed, newest first, max 54 headlines total
  * Daily Bangladesh sends Dhaka wall-clock mislabeled +0000, so it
    arrives ~6h in the future: shift it back 6h. Clamp ANY future
    publishedAt to now.
  * drop items older than 24h; drop items with no usable date
    (pubDate, dc:date, or a <time datetime="..."> inside the
    description, in that order).
  * dedupe by URL, keep the newest copy.

Output (repo root headlines.json):
  {"fetchedAt": "<ISO UTC>", "count": <n>,
   "headlines": [{"source","title","url","publishedAt"}],
   "feeds": [{"source","ok","items"}]}

Exit 0 only when at least 1 fresh headline was found, so the workflow
never overwrites a good headlines.json with an empty one.
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import requests
from lxml import etree

FEEDS = [
    ("প্রথম আলো", "https://www.prothomalo.com/feed"),
    ("Prothom Alo English", "https://en.prothomalo.com/feed"),
    ("বিবিসি বাংলা", "https://feeds.bbci.co.uk/bengali/rss.xml"),
    ("দ্য ডেইলি স্টার", "https://www.thedailystar.net/rss.xml"),
    ("দ্য বিজনেস স্ট্যান্ডার্ড", "https://www.tbsnews.net/rss.xml"),
    ("চ্যানেল আই", "https://www.channelionline.com/rss.xml"),
    ("এনটিভি", "https://www.ntvbd.com/rss.xml"),
    ("ডেইলি বাংলাদেশ", "https://www.daily-bangladesh.com/rss.xml"),
]

MAX_PER_FEED = 7
MAX_TOTAL = 54
MAX_AGE = timedelta(hours=24)
UA = {"User-Agent": "Mozilla/5.0 (OnlineNewspaperApp/1.16; headlines updater)"}
TIME_RE = re.compile(r'<time[^>]+datetime="([^"]+)"', re.I)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "headlines.json"


def parse_date(text):
    if not text:
        return None
    text = text.strip()
    if not text:
        return None
    try:
        dt = parsedate_to_datetime(text)
    except (TypeError, ValueError):
        try:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            return None
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def item_date(item, desc_text):
    for tag in ("pubDate", "{http://purl.org/dc/elements/1.1/}date"):
        el = item.find(tag)
        if el is not None and el.text:
            dt = parse_date(el.text)
            if dt:
                return dt
    m = TIME_RE.search(desc_text or "")
    if m:
        return parse_date(m.group(1))
    return None


def fix_date(dt, source, now):
    if source == "ডেইলি বাংলাদেশ":
        dt = dt - timedelta(hours=6)
    if dt > now:
        dt = now
    return dt


def fetch_feed(session, source, url, now):
    last_err = None
    for _ in range(2):
        try:
            r = session.get(url, headers=UA, timeout=25)
            r.raise_for_status()
            root = etree.fromstring(r.content, parser=etree.XMLParser(recover=True))
            break
        except Exception as e:  # noqa: BLE001 - report per-feed, keep going
            last_err = e
            root = None
    if root is None:
        print(f"FAIL {source}: {last_err}", file=sys.stderr)
        return [], False
    out = []
    for item in root.findall(".//item")[:MAX_PER_FEED]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not title or not link:
            continue
        desc = item.findtext("description") or ""
        dt = item_date(item, desc)
        if dt is None:
            continue
        dt = fix_date(dt, source, now)
        if now - dt > MAX_AGE:
            continue
        out.append({
            "source": source,
            "title": title,
            "url": link,
            "publishedAt": dt.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        })
    return out, True


def main():
    now = datetime.now(timezone.utc)
    session = requests.Session()
    all_items = []
    feeds_report = []
    for source, url in FEEDS:
        items, ok = fetch_feed(session, source, url, now)
        feeds_report.append({"source": source, "ok": ok, "items": len(items)})
        all_items.extend(items)
        print(f"{'OK  ' if ok else 'FAIL'} {source}: {len(items)} fresh")
    seen = {}
    for h in all_items:
        cur = seen.get(h["url"])
        if cur is None or h["publishedAt"] > cur["publishedAt"]:
            seen[h["url"]] = h
    fresh = sorted(seen.values(), key=lambda h: h["publishedAt"], reverse=True)[:MAX_TOTAL]
    data = {
        "fetchedAt": now.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
        "count": len(fresh),
        "headlines": fresh,
        "feeds": feeds_report,
    }
    if not fresh:
        print("ERROR: no fresh headlines from any feed, not writing file",
              file=sys.stderr)
        return 1
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    tmp.replace(OUT)
    print(f"WROTE {OUT} count={len(fresh)} fetchedAt={data['fetchedAt']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
