# Online Newspaper App - APK build notes

## v1.2 (2026-12-07)
- APK: ~/workspace/your_files/online-newspaper-app-apk/online-newspaper-app-v1.2.apk (4,280,839 bytes / 4.1 MB)
- SHA-256: 01b8f143532872292292317e165271ad1546c68fee31fcb595534458c6cecda8
- Verified: aapt2 badging (package com.mojahid.onlinenewspaper, versionCode 3, versionName 1.2, label "অনলাইন পত্রিকা", launchable MainActivity); bundled assets/public/index.html = 120,058 bytes, byte-identical to capacitor/www/index.html; deep-link intent-filter confirmed in built manifest (VIEW + BROWSABLE, scheme "onlinenewspaper").
- Fresh data via artifact getHome/refreshHeadlines 2026-12-07 18:10 Dhaka (162 headlines, fetchedAt 2026-12-07T12:10:23.166Z). Papers unchanged vs v1.1 (87, 0 diffs, 0 near-black).
- Changes vs v1.1:
  - Headline sections: সর্বশেষ 59, বাংলাদেশ 20, আন্তর্জাতিক 12, খেলাধুলা 13, বিনোদন 18, বিজনেস ও বিজ্ঞান 20. Headlines view has section chips for all 5 + 2 trending sections, Modern Card Style.
  - Trending: 10 Bangladesh + 10 International, 24-hour note, auto-refresh hourly (setInterval 1h + refresh on return to app after 1h). Trending-Bangladesh VERIFIED: 10/10 Bangladesh news, 0 Indian outlets (no Anandabazar/ABP/TheWall/Kolkata sources). Note: APK trending is the 2026-12-07 snapshot kept for 24h; the web app refreshes it hourly from the server, the APK has no server.
  - Refresh bug fix: cache-first (renders saved headlines immediately, never blocks), all 8 RSS feeds fetched in parallel with ONE retry for failed feeds, and the no-internet toast shows ONLY when navigator.onLine === false. The false "ইন্টারনেট সংযোগ নেই বা আপডেট করা যায়নি" toast is REMOVED from the code; online failure now says only "আপডেট করা যায়নি - আগের শিরোনাম দেখানো হচ্ছে।" Refresh replaces only সর্বশেষ items, keeping sectioned/trending items.
  - Headlines panel now directly under the top header on home (first thing in main, gradient panel with latest 6 + refresh + সব শিরোনাম + 🔥 ট্রেন্ডিং link); the duplicate bottom home headlines list was removed.
  - Category chips section now purple-to-pink gradient background (not white), yellow active chip, translucent white inactive chips.
  - Management stays SEPARATE (3 tabs only, no tab/button/mention; deep link onlinenewspaper://management only).
- Render tests (Node DOM-stub, /tmp/test_v12.js): 31/31 passed - 87 papers, 162 headlines, exact section counts, trending-BD clean, top panel, section chips, mgmt separate, offline toast only when offline, online-failure toast has no internet claim, retry-once recovers feeds, trending kept after refresh.
- Build: Capacitor 7, Gradle 8.11.1 / JDK 21, BUILD SUCCESSFUL in 2m 30s (135 tasks). Toolchain rebuilt under ~/workspace/android-toolchain/ (JDK 21 Temurin, Gradle 8.11.1, Android SDK 35 + build-tools 34.0.0/35.0.0) because /opt was wiped on VM restart. Gradle fetches deps through local proxy 127.0.0.1:18080 (~/workspace/supplybazar-app/logs/localproxy.py, must be running) and the Hatch egress CA was imported into the JDK cacerts. Rebuild: update www/index.html via ~/workspace/online-newspaper-app-apk/update_v12.py (data in data-v12.json), run `npx cap sync android` in capacitor/, then python3 ~/workspace/online-newspaper-app-apk/gradle-build.py.
- Install: uninstall v1.1 first if the phone blocks the update, allow "Install unknown apps" for the browser/file app when asked. Install still unconfirmed by the user.

## v1.1 (2026-12-07, updated)
- APK: ~/workspace/your_files/online-newspaper-app-apk/online-newspaper-app-v1.1.apk (4,278,209 bytes / 4.1 MB)
- SHA-256: 59b4ee1caaf11fa25f63d1f0d404dc4bf1352ee6cf10cca1fae7631c24255fb7
- Verified: aapt2 badging (package com.mojahid.onlinenewspaper, versionCode 2, versionName 1.1, label "অনলাইন পত্রিকা", launchable MainActivity); bundled assets/public/index.html (62,429 bytes); deep-link intent-filter confirmed in built manifest (VIEW + BROWSABLE, scheme "onlinenewspaper").
- Changes vs v1.0:
  - Headlines NO LONGER black: fresh getHome data (2026-12-07). 12 papers changed from near-black (#111827/#0f172a/#1f2937/#334155) to colorful, e.g. Kaler Kantho #7c3aed purple, Bangla Tribune #c026d3 pink, Daily Star #1d4ed8 blue, Manab Zamin #db2777 pink, Channel 24 #ea580c orange. Zero near-black colors remain in the 87 papers.
  - Headline/section headings now use --headline token: purple #6d28d9 in light mode, light pink #f9a8d4 in dark mode.
  - Fresh 56 headlines embedded (getHome ids 200-255, fetched 2026-12-07T11:31:28Z).
  - Management is SEPARATE, exactly like the web app: main app has only 3 bottom tabs (পত্রিকা / শিরোনাম / পছন্দের), no management tab/button/mention anywhere in the main app (empty-search text no longer mentions it). Management renders as a standalone screen only when the app is opened with #management; header and tab bar are hidden there, and it has an "← অ্যাপে ফিরুন" back button.
  - HOW TO OPEN MANAGEMENT in v1.1: tap/open the direct link `onlinenewspaper://management` (e.g. from a browser, note or chat on the phone) - the app opens straight to the separate Management screen. There is NO button for it inside the main app, by design. The link works via the intent-filter in AndroidManifest.xml + the App plugin appUrlOpen listener in www/index.html.
- Render tests (Node DOM-stub, /tmp/test_v11.js): 18/18 passed - home renders 103 cards (16 featured + 87 category), 56 headlines, 0 near-black, 3 tabs only; #management mode verified separately (hero, stats, add-paper button, back button all render, body.mgmt set).
- Build: Capacitor 7, Gradle 8.11.1 / JDK 21, BUILD SUCCESSFUL. Rebuild: update www/index.html via ~/workspace/online-newspaper-app-apk/update_v11.py (or edit directly), run `npx cap sync android` in capacitor/, then python3 ~/workspace/online-newspaper-app-apk/gradle-build.py. NOTE: edit AndroidManifest.xml AFTER cap sync if needed - sync preserved the deep-link filter in v1.1, but always re-check with aapt2 dump xmltree.
- Install: uninstall v1.0 first if the phone blocks the update, allow "Install unknown apps" for the browser/file app when asked. Install still unconfirmed by the user.

## v1.0 (2026-12-07)

- App: অনলাইন পত্রিকা (Online Newspaper App), v1.0, versionCode 1
- App ID: com.mojahid.onlinenewspaper
- APK: ~/workspace/your_files/online-newspaper-app-apk/online-newspaper-app-v1.0.apk (4,254,697 bytes / 4.1 MB)
- SHA-256: 26feab3a54ef7c019cbfbeb3762ae92310855444fc90ef7204380b0221ad0e9d
- Verified: aapt2 badging (package com.mojahid.onlinenewspaper, versionCode 1, versionName 1.0, label "অনলাইন পত্রিকা"); bundled assets/public/index.html (60,956 bytes) present; launcher icons present at all densities.
- Build: Capacitor 7, Gradle 8.11.1 / JDK 21, BUILD SUCCESSFUL in 3m 6s
- Source: ~/workspace/online-newspaper-app-apk/capacitor/ (capacitor.config.json, www/index.html, android/)
- Icon: ~/workspace/online-newspaper-app-apk/icon-1024.png (Modern Card Style: purple-to-pink gradient, white newspaper, yellow masthead); mipmap icons 48/72/96/144/192 + adaptive foreground 108/162/216/324/432, background #2e1065.

## What is inside (same as the web app, standalone + offline-capable)
- 87 Bangladeshi newspapers in 6 categories (জাতীয় দৈনিক 30, অনলাইন পোর্টাল 15, ইংরেজি পত্রিকা 10, টিভি নিউজ 11, আঞ্চলিক পত্রিকা 13, ই-পেপার 8), copied from the live web artifact via its getHome action on 2026-12-07.
- Modern Card Style: dark purple-to-pink gradient header, yellow accent, white cards with coloured top border.
- Logo/nameplate click opens the newspaper's official website in the phone browser (@capacitor/browser plugin).
- Search, category chips, featured (জনপ্রিয়), recent reads, latest headlines (54 embedded from 2026-12-07, with headline ticker), favorites, most-read ranking.
- Full management system in the app (same as web): stats dashboard, add/edit/delete/hide/move newspapers, restore defaults, clear click stats. All data (papers, favorites, clicks, headlines) stored in the phone's localStorage - works offline; opening a newspaper or refreshing headlines needs internet.
- Headline refresh button tries the working RSS feeds (Prothom Alo, BBC Bangla, Daily Star, TBS, Channel i, NTV, Daily Bangladesh); if offline or blocked it keeps the embedded headlines and says so.

## Notes / differences from the web app
- The web app is fullstack (server DB + daily cron headline refresh); the APK is a standalone build with the same directory + headline snapshot embedded, so management edits and favorites in the APK stay on the phone and do not sync with the web app.
- A second getHome call during the build showed the web app's per-paper accent colors change between loads for ~12 papers; the APK uses the first snapshot's colors.
- Rebuild: run python3 ~/workspace/online-newspaper-app-apk/gradle-build.py (JDK 21, local proxy on 127.0.0.1:18080 must be running - see ~/workspace/supplybazar-app/logs/localproxy.py). After changing www/, run `npx cap sync android` first.
- Install: allow "Install unknown apps" for the browser/file app when asked. No older version exists, so no uninstall needed. Install still unconfirmed by the user.

## v1.3 (2026-12-07)
- APK: ~/workspace/your_files/online-newspaper-app-apk/online-newspaper-app-v1.3.apk (4,288,848 bytes / 4.1 MB)
- SHA-256: f82f943290639c8b504d58061aeb912f6d0e25c014e9ea7bf9af0f51ee51c919
- Verified: aapt2 badging (package com.mojahid.onlinenewspaper, versionCode 4, versionName 1.3, label "অনলাইন পত্রিকা", launchable MainActivity); bundled assets/public/index.html byte-identical to capacitor/www/index.html (134,729 bytes); deep-link intent-filter confirmed in built manifest (VIEW + BROWSABLE, scheme "onlinenewspaper"); launcher icons present at all densities (mipmap-hdpi/mdpi/xhdpi, ic_launcher + round), icon-1024.png visually verified: purple-to-pink gradient rounded square, white newspaper with yellow masthead.
- Fresh data via artifact getHome/refreshHeadlines 2026-12-07 19:06 Dhaka (176 headlines, fetchedAt 2026-12-07T13:06:08.600Z). Papers unchanged vs v1.2 (87, 0 diffs, 0 near-black).
- Changes vs v1.2:
  - DATE CARD (core fix): v1.2 had NO Bangla/Hijri date at all, so the user still saw no correct Arabic date on his phone. A date card is now at the very top of the header, where the yellow English-date pill was (English yellow pill kept below it). It shows বাংলা তারিখ ২২ অগ্রহায়ণ ১৪৩৩ (হেমন্ত ঋতু) and আরবি তারিখ ২৬ জমাদিউস সানি ১৪৪৮ with "হিজরি ৬ষ্ঠ মাস" in yellow beneath it, the whole Hijri date on ONE line (nowrap). The Hijri month NAME comes ONLY from a hardcoded Bengali array (জমাদিউস সানি = 6th month), never from Intl, so it can NEVER render as "Jun"/"June"/"২৬ জুন" - verified: 0 occurrences of Latin "Jun" in the built www/index.html. Numeric month/day/year come from Intl islamic-umalqura (minus 1 day, Bangladesh moon-sighting convention, same as the web app) with a self-contained Kuwaiti tabular algorithm as fallback. Bangla date uses the 2019 revised calendar (lengths 31x6,30,30,30,30,29,30; Falgun 30 in leap years; year starts 14 April) - verified against BD newspapers: 2026-12-07 = 22 Agrahayan 1433, Hijri = 26 Jumada II 1448. Year numbers use digit conversion without grouping (১৪৩৩/১৪৪৮, not ১,৪৩৩).
  - স্বাস্থ্য headline section added (16 fresh items); sections now সর্বশেষ 58, বাংলাদেশ 20, আন্তর্জাতিক 9, খেলাধুলা 17, বিনোদন 18, বিজনেস ও বিজ্ঞান 19, স্বাস্থ্য 16, ট্রেন্ডিং-বাংলাদেশ 10, ট্রেন্ডিং-আন্তর্জাতিক 9 (176 total). Trending-Bangladesh VERIFIED: 10/10 Bangladesh news, 0 Indian outlets. NOTE: trending-INTL is 9 in this fresh snapshot (was 10 in v1.2) - the server returned 9; reported honestly, not topped up with stale items.
  - NO WHITE SECTIONS: light theme removed - all backgrounds are Modern Card Style dark purple-pink gradient / dark surfaces even in light mode (cards, headline list, search box, bottom tab bar, forms, trending note). Only white left is the white newspaper sheet inside the logo artwork.
  - TOP SAFE-AREA MARGIN: sticky category chips now stick at top:30px (was top:0) so they no longer slide under the phone status bar and hide the time while scrolling.
  - Management stays SEPARATE (3 tabs only, deep link onlinenewspaper://management only).
  - Launcher icon: gradient newspaper icon from icon-1024.png (Modern Card Style purple-to-pink gradient, white newspaper, yellow masthead), same as v1.0-v1.2. The web app's shell icon ended up a pink megaphone (artifact icon-pool limitation) - the APK does NOT use that; it keeps the gradient newspaper launcher icon.
- Render tests (Node DOM-stub, /tmp/test_v13.js): 46/46 passed - 87 papers, 176 headlines, exact section counts, trending-BD clean, date card renders "২২ অগ্রহায়ণ ১৪৩৩" + "২৬ জমাদিউস সানি ১৪৪৮" + "হিজরি ৬ষ্ঠ মাস" with no Jun/June, Hijri/Bangla unit checks for 5 reference dates, no white sections, chips top:30px, 3 tabs, management separate, offline/online refresh toasts, retry-once.
- Build: Capacitor 7, Gradle 8.11.1 / JDK 21. Rebuild: python3 update_v13.py, then `npx cap sync android` in capacitor/, then python3 gradle-build.py.
