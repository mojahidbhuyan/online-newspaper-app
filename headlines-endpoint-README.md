# Headlines endpoint for the Online Newspaper app

The Android app (v1.16+, package `com.mojahid.onlinenewspaper`) no longer
fetches RSS directly from the phone. It fetches ONE file:

`https://raw.githubusercontent.com/mojahidbhuyan/online-newspaper-app/main/headlines.json`

That file is served by GitHub with `Access-Control-Allow-Origin: *`, so a
plain `fetch()` from the phone works. It is rebuilt server-side every 30
minutes by `.github/workflows/update-headlines.yml`, which runs
`scripts/fetch_headlines.py` (same 8 RSS feeds the app used before:
প্রথম আলো, Prothom Alo English, বিবিসি বাংলা, দ্য ডেইলি স্টার,
দ্য বিজনেস স্ট্যান্ডার্ড, চ্যানেল আই, এনটিভি, ডেইলি বাংলাদেশ).

`headlines.json` shape:

```json
{
  "fetchedAt": "2026-12-07T20:52:00.000Z",
  "count": 24,
  "headlines": [
    {"source": "প্রথম আলো", "title": "...", "url": "https://...",
     "publishedAt": "2026-12-07T20:32:35.000Z"}
  ],
  "feeds": [{"source": "প্রথম আলো", "ok": true, "items": 7}]
}
```

Rules in the script: up to 7 items per feed, max 54 headlines, only the
last 24 hours, Daily Bangladesh shifted back 6 hours (it sends Dhaka
wall-clock mislabeled +0000), any future date clamped to now, deduped
by URL. If every feed fails, the script exits non-zero and the old
`headlines.json` is left untouched.
