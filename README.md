# Online Newspaper App (অনলাইন পত্রিকা)

All Bangladeshi newspapers in one app — 87 newspapers in 6 categories
(national dailies, online portals, English, TV news, regional, e-paper).
Tap a newspaper's logo and its official website opens.

## Features

- **87 Bangladeshi newspapers**, with search, categories, most-read and
  recent reads, and favourites.
- **Latest headlines** — only the last 24 hours — in sections:
  Bangladesh, International, Sports, Entertainment, Business & Science,
  and Health, plus **Trending headlines** (10 Bangladesh + 10
  International, updated hourly, shown for 24 hours). Trending Bangladesh
  contains only Bangladeshi news — no Indian Bengali outlets.
- **Bengali + Hijri date card** at the top (e.g. ২২ অগ্রহায়ণ ১৪৩৩
  বঙ্গাব্দ, হেমন্ত ঋতু / ২৬ জমাদিউস সানি ১৪৪৮ হিজরি). Hijri month names
  come from a fixed Bengali month list inside the app, never from the
  device locale, so the month is always shown correctly.
- **Modern Card Style / Programming Hero colours** — deep dark-purple
  canvas, magenta-violet glow, glass cards, soft lavender text. No
  yellow accents, no white sections.
- **Management is separate** — the main app has only 3 tabs
  (পত্রিকা / শিরোনাম / পছন্দের). Management opens only through the
  deep link `onlinenewspaper://management`, never from inside the app.

## What is in this repo

This repo holds the **Android (Capacitor) snapshot** of the app, used to
build the installable APK. The live full-stack web app itself runs as a
Muse artifact and is not in this repo.

- `capacitor/www/index.html` — the whole app as a single-file web app
  (newspaper data, headlines, UI). This is the file the APK wraps.
- `capacitor/` — Capacitor project: `capacitor.config.json`,
  `package.json`, and the `android/` project (package
  `com.mojahid.onlinenewspaper`, deep link `onlinenewspaper://management`).
- `data-v12.json`, `data-v13.json`, `data-v14.json` — newspaper/headline
  data snapshots fetched from the web app.
- `update_v11.py`, `update_v12.py`, `update_v13.py`, `build_data_v14.py` —
  scripts that rebuild `capacitor/www/index.html` from fresh artifact data.
- `gradle-build.py` — builds the APK (Capacitor 7 / Gradle 8.11.1 / JDK 21).
- `make-icon.py` — generates the launcher icon from `icon-1024.png`.
- `BUILD_NOTES.md` — build notes for each APK version.

APK binaries (`.apk`) and binary image assets (`.png` launcher icons /
splash screens, `icon-1024.png`) are **not** committed to this repo.

## Build the APK

See `BUILD_NOTES.md`. In short, from this directory:

```sh
python3 gradle-build.py
```

Requires JDK 21, Gradle 8.11.1 and Android SDK (see `BUILD_NOTES.md`).
If the phone blocks an update install, uninstall the older version first
and allow "Install unknown apps" for the browser/file app.

## Snapshot note

This commit is a snapshot of the Capacitor project as of 7 December 2026:
the web snapshot in `capacitor/www/index.html` is the v1.3 app, together
with the v1.4 data scripts. The v1.4 APK build was still in progress when
this was pushed; its regenerated `www/index.html` will follow in a later
commit.
