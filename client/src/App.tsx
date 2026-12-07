import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { createPortal } from "react-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
ArrowDown,
ArrowUp,
CalendarDays,
ChevronRight,
Clapperboard,
Clock,
ExternalLink,
Flame,
FlaskConical,
Globe,
Eye,
EyeOff,
HeartPulse,
Home,
LayoutGrid,
Link2,
MapPin,
MoonStar,
Newspaper,
Pencil,
Plus,
RefreshCw,
RotateCcw,
Search,
Settings,
Star,
Trash2,
TrendingUp,
Trophy,
X,
} from "lucide-react";
import { actionFields } from "@hatch/space-sdk/fields" with { type: "macro" };
import type { Actions } from "../../server/src/actions";
import { api, type ApiResponse } from "./api";
import { LINK_LOGOS } from "./linkLogos";

const FIELDS = actionFields<typeof Actions>();

type HomeData = ApiResponse<typeof api, "getHome">;
type Paper = HomeData["papers"][number];
type Headline = HomeData["headlines"][number];
type View = "home" | "headlines" | "links";
type ImportantLink = HomeData["links"][number];

const bnNum = (n: number) => n.toLocaleString("bn-BD");

function domainOf(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return url;
  }
}

// Clock time in Asia/Dhaka with a Bengali day-part, e.g. রাত ১২:৪২.
// Numeric parts only, digits mapped by hand, so a phone WebView's
// localized names can never leak in (same guard as the Hijri date).
function clockBn(iso: string | null): string {
  if (!iso) return "";
  const parts = new Intl.DateTimeFormat("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
    timeZone: "Asia/Dhaka",
  }).formatToParts(new Date(iso));
  const get = (t: string) =>
    Number(parts.find((p) => p.type === t)?.value ?? 0);
  const hour24 = get("hour") % 24;
  const minute = get("minute");
  const part =
    hour24 < 4
      ? "রাত"
      : hour24 < 6
        ? "ভোর"
        : hour24 < 12
          ? "সকাল"
          : hour24 < 15
            ? "দুপুর"
            : hour24 < 18
              ? "বিকেল"
              : hour24 < 20
                ? "সন্ধ্যা"
                : "রাত";
  const bnDigits = (s: string) =>
    s.replace(/\d/g, (d) => "০১২৩৪৫৬৭৮৯"[Number(d)] ?? d);
  const hour12 = hour24 % 12 === 0 ? 12 : hour24 % 12;
  return `${part} ${bnDigits(String(hour12))}:${bnDigits(String(minute).padStart(2, "0"))}`;
}

function relativeBn(iso: string | null): string {
  if (!iso) return "";
  const diff = Date.now() - new Date(iso).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return "এইমাত্র";
  if (mins < 60) return `${bnNum(mins)} মিনিট আগে`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${bnNum(hours)} ঘণ্টা আগে`;
  const days = Math.floor(hours / 24);
  return `${bnNum(days)} দিন আগে`;
}

// App icon / logo: folded white newspaper with a pink accent sheet on the
// Modern Card Style purple-to-pink gradient. The same artwork is the
// browser-tab favicon (client/index.html).
function AppIcon({ size = 52 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 64 64"
      role="img"
      aria-label="অনলাইন পত্রিকা অ্যাপের লোগো"
      className="shrink-0 drop-shadow-lg"
    >
      <defs>
        <linearGradient id="appIconGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#341060" />
          <stop offset="45%" stopColor="#bb09f9" />
          <stop offset="100%" stopColor="#e855de" />
        </linearGradient>
      </defs>
      <rect width="64" height="64" rx="14" fill="url(#appIconGrad)" />
      {/* pink accent sheet peeking out behind the folded paper */}
      <rect
        x="19"
        y="12"
        width="34"
        height="38"
        rx="3"
        fill="#e879f9"
        transform="rotate(7 36 31)"
      />
      {/* white folded newspaper */}
      <rect x="13" y="15" width="36" height="36" rx="3" fill="#ffffff" />
      <path d="M13 18a3 3 0 0 1 3-3h3v36h-3a3 3 0 0 1-3-3z" fill="#ede9fe" />
      <rect x="22" y="20" width="22" height="5" rx="2.5" fill="#7c3aed" />
      <rect x="22" y="27.5" width="22" height="2.5" rx="1.25" fill="#e879f9" />
      <rect x="22" y="33" width="10" height="10" rx="1.5" fill="#f0abfc" />
      <rect x="35" y="33" width="9" height="2.4" rx="1.2" fill="#c4b5fd" />
      <rect x="35" y="37.8" width="9" height="2.4" rx="1.2" fill="#c4b5fd" />
      <rect x="35" y="42.6" width="6" height="2.4" rx="1.2" fill="#c4b5fd" />
      <rect x="22" y="46" width="14" height="2.4" rx="1.2" fill="#ddd6fe" />
      {/* folded corner */}
      <path d="M49 41v7a3 3 0 0 1-3 3h-7z" fill="#d946ef" />
    </svg>
  );
}

function todayBn(): string {
  return new Intl.DateTimeFormat("bn-BD", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
    timeZone: "Asia/Dhaka",
  }).format(new Date());
}

// Bangladesh Bengali calendar (revised): year starts 14 April
// (১ বৈশাখ); first six months 31 days, next five 30, ফাল্গুন 29
// (30 in a Gregorian leap year). Verified: 7 Dec 2026 = ২২ অগ্রহায়ণ ১৪৩৩.
const BN_MONTHS = [
  "বৈশাখ", "জ্যৈষ্ঠ", "আষাঢ়", "শ্রাবণ", "ভাদ্র", "আশ্বিন",
  "কার্তিক", "অগ্রহায়ণ", "পৌষ", "মাঘ", "ফাল্গুন", "চৈত্র",
];
const BN_SEASONS = [
  "গ্রীষ্ম", "গ্রীষ্ম", "বর্ষা", "বর্ষা", "শরৎ", "শরৎ",
  "হেমন্ত", "হেমন্ত", "শীত", "শীত", "বসন্ত", "বসন্ত",
];

function dhakaYmd(now: Date): { y: number; m: number; d: number } {
  const parts = new Intl.DateTimeFormat("en-CA", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    timeZone: "Asia/Dhaka",
  }).formatToParts(now);
  const get = (t: string) =>
    Number(parts.find((p) => p.type === t)?.value ?? 0);
  return { y: get("year"), m: get("month"), d: get("day") };
}

function banglaDateBn(now = new Date()): { main: string; sub: string } {
  const { y, m, d } = dhakaYmd(now);
  const afterNewYear = m > 4 || (m === 4 && d >= 14);
  const startYear = afterNewYear ? y : y - 1;
  const bnYear = startYear - 593;
  const start = Date.UTC(startYear, 3, 14);
  const today = Date.UTC(y, m - 1, d);
  let dayOfYear = Math.round((today - start) / 86400000);
  const leap =
    (startYear + 1) % 4 === 0 &&
    ((startYear + 1) % 100 !== 0 || (startYear + 1) % 400 === 0);
  const lengths = [31, 31, 31, 31, 31, 31, 30, 30, 30, 30, leap ? 30 : 29, 30];
  let monthIdx = 0;
  while (monthIdx < 11 && dayOfYear >= (lengths[monthIdx] ?? 30)) {
    dayOfYear -= lengths[monthIdx] ?? 30;
    monthIdx++;
  }
  return {
    main: `${bnNum(dayOfYear + 1)} ${BN_MONTHS[monthIdx]}`,
    sub: `${bnYear.toLocaleString("bn-BD", { useGrouping: false })} বঙ্গাব্দ, ${BN_SEASONS[monthIdx]} ঋতু`,
  };
}

// Hijri (Arabic) date for Bangladesh: Umm al-Qura calendar minus one
// day, matching Bangladesh moon-sighting practice (verified:
// 7 Dec 2026 = ২৬ জমাদিউস সানি ১৪৪৮ হিজরি in BD newspapers).
// The Arabic month name comes from this fixed list, never from the
// phone's localized month name: some phone WebViews return a wrong
// name there (the user saw "জুন" for the 6th Hijri month). Only the
// numeric day/month/year are read from Intl, then the month number
// is mapped to its Arabic name below, so জুন/Jun can never appear.
const HIJRI_MONTHS_BN = [
  "মহররম", "সফর", "রবিউল আউয়াল", "রবিউস সানি",
  "জমাদিউল আউয়াল", "জমাদিউস সানি", "রজব", "শাবান",
  "রমজান", "শাওয়াল", "জিলকদ", "জিলহজ",
];

function hijriDateBn(now = new Date()): { main: string; sub: string } {
  const shifted = new Date(now.getTime() - 24 * 60 * 60 * 1000);
  const parts = new Intl.DateTimeFormat("en-u-ca-islamic-umalqura", {
    day: "numeric",
    month: "numeric",
    year: "numeric",
    timeZone: "Asia/Dhaka",
  }).formatToParts(shifted);
  const get = (t: string) =>
    Number(parts.find((p) => p.type === t)?.value ?? 0);
  const monthName = HIJRI_MONTHS_BN[get("month") - 1] ?? "";
  const bnDigits = (n: number) =>
    String(n).replace(/\d/g, (d) => "০১২৩৪৫৬৭৮৯"[Number(d)] ?? d);
  return {
    main: `${bnDigits(get("day"))} ${monthName}`,
    sub: `${bnDigits(get("year"))} হিজরি।`,
  };
}

// Safe-area bar: fixed at the very top so page content (e.g. the
// আজকের পত্রিকা এক ক্লিকেই title) never slides up under the phone's
// status bar or gets cut off at the top edge while scrolling - the
// time and status icons always stay visible over this dark modern
// strip, with a clear margin below them. A spacer of the same height
// keeps the initial layout pushed down by that margin. Fixed (not
// sticky) so it holds in WebViews where sticky top bars slip.
function SafeAreaBar() {
  // Minimum height too: some WebViews report a 0 inset while the
  // status bar still overlays the page, so guarantee a clear margin
  // (at least 2.75rem, plus breathing room past a reported inset).
  const height =
    "max(calc(env(safe-area-inset-top, 0px) + 0.75rem), 2.75rem)";
  // The margin bar itself is portalled to <body> and position:fixed,
  // so it stays pinned at the top while scrolling and never scrolls
  // up/off - even if an ancestor (shell/WebView wrapper) would turn
  // a plain fixed element into a scrolling one. The in-flow spacer
  // only reserves the same margin at the top of the page.
  return (
    <>
      {createPortal(
        <div
          aria-hidden="true"
          style={{
            position: "fixed",
            top: 0,
            left: 0,
            right: 0,
            zIndex: 9999,
            pointerEvents: "none",
            height,
            background:
              "linear-gradient(90deg, #0c0518 0%, #1b0736 55%, #2b0a3d 100%)",
          }}
        />,
        document.body,
      )}
      <div aria-hidden="true" style={{ height }} />
    </>
  );
}

export function App() {
  const queryClient = useQueryClient();
  const [view, setView] = useState<View>("home");
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState<string>("সব পত্রিকা");
  const [headlineTab, setHeadlineTab] = useState<string>("ট্রেন্ডিং");
  const [refreshNotice, setRefreshNotice] = useState("");
  // Management is kept completely separate from the app: it is not shown
  // or mentioned anywhere in the app UI and opens only through its own
  // direct link (#management).
  const [isManagement, setIsManagement] = useState(
    () => window.location.hash === "#management",
  );
  useEffect(() => {
    const onHashChange = () =>
      setIsManagement(window.location.hash === "#management");
    window.addEventListener("hashchange", onHashChange);
    return () => window.removeEventListener("hashchange", onHashChange);
  }, []);

  const home = useQuery({
    queryKey: ["home"],
    queryFn: () => api.getHome({}),
    // The server refreshes headlines + categories every 30 minutes;
    // poll while the app stays open so those updates actually appear
    // without closing and reopening the app. Always pull the server's
    // newest copy on open, on focus/resume and on reconnect - never
    // sit on a cached snapshot (the APK showed ১৩৭টি / ৩৮ মিনিট আগে
    // while the server already had ১৩৯টি).
    staleTime: 0,
    refetchInterval: 5 * 60 * 1000,
    refetchOnMount: "always",
    refetchOnWindowFocus: "always",
    refetchOnReconnect: "always",
  });

  const invalidate = () =>
    queryClient.invalidateQueries({ queryKey: ["home"] });

  const clickMut = useMutation({
    mutationFn: (id: number) => api.recordClick({ id }),
    onSuccess: invalidate,
  });
  const linkClickMut = useMutation({
    mutationFn: (id: number) => api.recordLinkClick({ id }),
  });
  const refreshMut = useMutation({
    mutationFn: () => api.refreshHeadlines({}),
    // One automatic retry: a single slow request on mobile data must
    // not be reported as "no internet" when the connection is fine.
    retry: 1,
    onMutate: () => setRefreshNotice(""),
    onSuccess: (r) => {
      invalidate();
      if (r.count === 0) {
        setRefreshNotice(
          "নতুন শিরোনাম পাওয়া যায়নি - আগের শিরোনামই দেখানো হচ্ছে।",
        );
      }
    },
    onError: () => {
      setRefreshNotice(
        typeof navigator !== "undefined" && !navigator.onLine
          ? "ইন্টারনেট সংযোগ নেই - আগের শিরোনাম দেখানো হচ্ছে।"
          : "আপডেট করা যায়নি - আগের শিরোনাম দেখানো হচ্ছে। আবার রিফ্রেশ করুন।",
      );
    },
  });

  const data = home.data;
  const papers = useMemo(() => data?.papers ?? [], [data]);
  const visible = useMemo(() => papers.filter((p) => !p.hidden), [papers]);
  const headlines = data?.headlines ?? [];
  const headlineSections = data?.headlineSections ?? [
    "বাংলাদেশ",
    "আন্তর্জাতিক",
    "খেলাধুলা",
    "বিনোদন",
    "বিজনেস ও বিজ্ঞান",
    "স্বাস্থ্য",
  ];
  const banglaDate = banglaDateBn();
  const hijriDate = hijriDateBn();
  const latestHeadlines = headlines.filter((h) => h.section === "সর্বশেষ");
  const homeHeadlines = latestHeadlines.length > 0 ? latestHeadlines : headlines;
  const trendingBd = headlines.filter((h) => h.section === "ট্রেন্ডিং-বাংলাদেশ");
  const trendingIntl = headlines.filter(
    (h) => h.section === "ট্রেন্ডিং-আন্তর্জাতিক",
  );
  // সব শিরোনাম: every headline from every section together in one
  // list, deduped (the same story sits in সর্বশেষ, its category and
  // trending at once), newest first. A category copy wins over the
  // সর্বশেষ/ট্রেন্ডিং copy so the row can show its category.
  const allHeadlines = useMemo(() => {
    const byKey = new Map<string, Headline>();
    const norm = (h: Headline) =>
      h.title.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
    for (const h of headlines) {
      const key = norm(h) || h.url;
      const existing = byKey.get(key);
      if (!existing) {
        byKey.set(key, h);
      } else if (
        (existing.section === "সর্বশেষ" ||
          existing.section.startsWith("ট্রেন্ডিং")) &&
        h.section !== "সর্বশেষ" &&
        !h.section.startsWith("ট্রেন্ডিং")
      ) {
        byKey.set(key, h);
      }
    }
    return [...byKey.values()].sort(
      (a, b) =>
        new Date(b.publishedAt ?? 0).getTime() -
        new Date(a.publishedAt ?? 0).getTime(),
    );
  }, [headlines]);

  const categories = useMemo(() => {
    const base = data?.categories ?? [];
    const extra = [...new Set(papers.map((p) => p.category))].filter(
      (c) => !base.includes(c),
    );
    return [...base, ...extra];
  }, [data, papers]);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return visible.filter((p) => {
      if (category !== "সব পত্রিকা" && p.category !== category) return false;
      if (!q) return true;
      return (
        p.nameBn.toLowerCase().includes(q) ||
        p.nameEn.toLowerCase().includes(q) ||
        domainOf(p.url).toLowerCase().includes(q)
      );
    });
  }, [visible, search, category]);

  const featured = filtered.filter((p) => p.featured);
  const links = useMemo(() => data?.links ?? [], [data]);
  const visibleLinks = useMemo(() => links.filter((l) => !l.hidden), [links]);
  const recent = [...visible]
    .filter((p) => p.lastClickedAt)
    .sort(
      (a, b) =>
        new Date(b.lastClickedAt ?? 0).getTime() -
        new Date(a.lastClickedAt ?? 0).getTime(),
    )
    .slice(0, 8);

  const openPaper = (p: Paper) => clickMut.mutate(p.id);

  // Keep headlines fresh around the clock: when the cache is over
  // 30 minutes old (or trending is missing), refresh once in the background
  // after the page has loaded from cache.
  const autoRefreshKey = useRef("");
  const fetchedAt = data?.headlinesFetchedAt ?? null;
  useEffect(() => {
    if (!data || refreshMut.isPending) return;
    const stale =
      !fetchedAt || Date.now() - new Date(fetchedAt).getTime() > 30 * 60 * 1000;
    const missingTrending = trendingBd.length === 0 || trendingIntl.length === 0;
    const missingHealth = !headlines.some((h) => h.section === "স্বাস্থ্য");
    if (!stale && !missingTrending && !missingHealth) return;
    // Half-hour bucket in the key: if one automatic refresh fails,
    // the next 30-minute window tries again instead of never.
    const key = `${fetchedAt ?? "none"}-${trendingBd.length}-${trendingIntl.length}-${missingHealth}-${Math.floor(Date.now() / (30 * 60 * 1000))}`;
    if (autoRefreshKey.current === key) return;
    autoRefreshKey.current = key;
    refreshMut.mutate();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data, fetchedAt, trendingBd.length, trendingIntl.length]);

  // Tapping সব শিরোনাম or a category chip: pull the newest server
  // copy right away, and if headlines are over 30 minutes old,
  // refresh them (headlines + categories) in the background.
  const ensureFreshHeadlines = () => {
    invalidate();
    const stale =
      !fetchedAt || Date.now() - new Date(fetchedAt).getTime() > 30 * 60 * 1000;
    if (stale && !refreshMut.isPending) refreshMut.mutate();
  };

  // Bottom tab click: switch tab (active button turns pink/purple),
  // jump to the top so the new tab's content is right there, and pull
  // the server's newest headlines right away on every tab tap.
  const goToView = (next: View) => {
    setView(next);
    window.scrollTo({ top: 0, behavior: "auto" });
    ensureFreshHeadlines();
  };

  // Coming back to the app (focus, resume from background, pageshow)
  // pulls the server's newest headlines too. WebViews do not always
  // fire window focus on resume, so visibilitychange is covered as
  // well; a stale (>30 min) cache also refreshes in the background.
  useEffect(() => {
    const onVisible = () => {
      if (document.visibilityState === "visible") ensureFreshHeadlines();
    };
    const onFocus = () => ensureFreshHeadlines();
    document.addEventListener("visibilitychange", onVisible);
    window.addEventListener("focus", onFocus);
    window.addEventListener("pageshow", onFocus);
    return () => {
      document.removeEventListener("visibilitychange", onVisible);
      window.removeEventListener("focus", onFocus);
      window.removeEventListener("pageshow", onFocus);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [fetchedAt]);

  // Separate management screen - only reachable via the #management link,
  // with no app masthead, search, ticker or tab bar around it.
  if (isManagement) {
    return (
      <div
        className="min-h-screen text-[var(--text)]"
        style={{
          background:
            "radial-gradient(90% 42rem at 85% -6rem, rgba(187,9,249,0.20) 0%, transparent 60%), radial-gradient(80% 38rem at -10% 12rem, rgba(124,58,237,0.16) 0%, transparent 60%), linear-gradient(180deg, #0c0518 0%, #100622 55%, #160830 100%)",
        }}
      >
        <SafeAreaBar />
        <main className="mx-auto max-w-6xl px-4 pb-16 pt-3">
          <a
            href="#home"
            className="mt-4 inline-flex items-center gap-1 text-sm font-semibold text-[#d946ef]"
          >
            ← পত্রিকা অ্যাপে ফিরুন
          </a>
          {home.isPending && (
            <div className="py-16 text-center">
              <Newspaper
                size={40}
                className="mx-auto animate-pulse text-[#d946ef]"
              />
              <p className="mt-3 text-[var(--dim)]">লোড হচ্ছে…</p>
            </div>
          )}
          {home.error && (
            <div className="py-16 text-center">
              <p className="font-semibold">লোড করা যায়নি</p>
              <p className="mt-1 text-sm text-[var(--dim)]">
                আবার চেষ্টা করুন।
              </p>
              <button
                type="button"
                onClick={() => home.refetch()}
                className="mt-4 rounded-full bg-[#d946ef] px-5 py-2 font-semibold text-white"
              >
                আবার চেষ্টা করুন
              </button>
            </div>
          )}
          {data && (
            <Management
              papers={papers}
              categories={categories}
              links={links}
              linkCategories={data.linkCategories}
              headlinesCount={headlines.length}
              headlinesFetchedAt={data.headlinesFetchedAt}
              onRefreshHeadlines={() => refreshMut.mutate()}
              refreshing={refreshMut.isPending}
            />
          )}
        </main>
      </div>
    );
  }

  return (
    <div
      className="min-h-screen text-[var(--text)]"
      style={{
        background:
          "radial-gradient(90% 42rem at 85% -6rem, rgba(187,9,249,0.20) 0%, transparent 60%), radial-gradient(80% 38rem at -10% 12rem, rgba(124,58,237,0.16) 0%, transparent 60%), linear-gradient(180deg, #0c0518 0%, #100622 55%, #160830 100%)",
      }}
    >
      <SafeAreaBar />
      {/* Masthead - Modern Card Style gradient */}
      <header
        className="text-white"
        style={{
          background:
            "radial-gradient(70% 22rem at 88% -4rem, rgba(232,85,222,0.38) 0%, transparent 62%), radial-gradient(65% 20rem at 2% 0%, rgba(124,58,237,0.42) 0%, transparent 62%), linear-gradient(160deg, #150730 0%, #0c0518 58%, #1d0733 100%)",
          // No extra top padding here: the fixed SafeAreaBar spacer
          // above is the single top margin, so space is not doubled.
        }}
      >
        <div className="mx-auto max-w-6xl px-4 pb-5">
          {/* Date card at the very top, where the date pill was:
              Bangla month date + Arabic (Hijri) date, Modern Card Style */}
          <section
            aria-label="আজকের বাংলা ও আরবি তারিখ"
            className="overflow-hidden rounded-3xl shadow-[0_18px_45px_rgba(0,0,0,0.45)] ring-1 ring-white/15"
            style={{
              borderTop: "5px solid #e879f9",
              background:
                "linear-gradient(135deg, rgba(27,7,54,0.92) 0%, rgba(52,16,96,0.72) 52%, rgba(109,18,89,0.72) 100%)",
            }}
          >
            <div className="grid grid-cols-2 divide-x divide-white/20">
              <div className="flex flex-col items-center justify-center px-3 py-3 text-center sm:px-4">
                <p className="flex items-center justify-center gap-1.5 text-[11px] font-bold uppercase tracking-wide text-[#f0abfc]">
                  <CalendarDays size={14} /> বাংলা তারিখ
                </p>
                <p className="mt-1 whitespace-nowrap text-lg font-bold leading-snug text-white">
                  {banglaDate.main}
                </p>
                <p className="mt-0.5 text-[11px] text-white/75">
                  {banglaDate.sub}
                </p>
              </div>
              <div className="flex flex-col items-center justify-center px-3 py-3 text-center sm:px-4">
                <p className="flex items-center justify-center gap-1.5 text-[11px] font-bold uppercase tracking-wide text-[#f0abfc]">
                  <MoonStar size={14} /> আরবি তারিখ
                </p>
                <p className="mt-1 whitespace-nowrap text-lg font-bold leading-snug text-white">
                  {hijriDate.main}
                </p>
                <p className="mt-0.5 text-[11px] text-white/75">
                  {hijriDate.sub}
                </p>
              </div>
            </div>
            <div className="flex flex-wrap items-center justify-center gap-x-6 gap-y-2.5 border-t border-white/20 bg-black/25 px-3 py-3">
              <span className="rounded-full bg-[#e879f9] px-3 py-1 text-xs font-bold text-[#2a0a4a] shadow-[0_8px_22px_rgba(232,121,249,0.4)] ring-1 ring-white/50">
                {todayBn()}
              </span>
              <span
                className="rounded-full px-3.5 py-1 text-xs font-bold text-white shadow-[0_8px_22px_rgba(187,9,249,0.45)] ring-1 ring-white/40"
                style={{
                  background:
                    "linear-gradient(90deg, #6d28d9 0%, #bb09f9 55%, #e855de 100%)",
                }}
              >
                {bnNum(visible.length)}টি পত্রিকা একসাথে
              </span>
            </div>
          </section>

          {/* Latest headlines list inside this top section (mobile first) */}
          {view === "home" && (
            <section
              aria-label="সর্বশেষ শিরোনাম"
              className="mt-6 rounded-3xl bg-white/[0.055] p-4 shadow-[0_18px_45px_rgba(0,0,0,0.35)] ring-1 ring-white/12 backdrop-blur sm:p-5"
            >
              {/* সর্বশেষ শিরোনাম heading centered in the middle, per user request */}
              <div className="flex flex-col items-center gap-2.5 text-center">
                <h2
                  className="flex items-center justify-center gap-1.5 rounded-full px-4 py-1.5 text-base font-bold text-white shadow-[0_10px_26px_rgba(187,9,249,0.5)] ring-1 ring-white/40"
                  style={{
                    background:
                      "linear-gradient(90deg, #4c1d95 0%, #bb09f9 55%, #e855de 100%)",
                  }}
                >
                  <TrendingUp size={18} className="text-white" />
                  সর্বশেষ শিরোনাম
                  {homeHeadlines.length > 0 && (
                    <span className="rounded-full bg-white/25 px-2 py-0.5 text-[11px] font-bold text-white ring-1 ring-white/40">
                      {bnNum(homeHeadlines.length)}টি
                    </span>
                  )}
                </h2>
                <div className="flex flex-wrap items-center justify-center gap-2">
                <button
                  type="button"
                  aria-label="শিরোনাম রিফ্রেশ করুন"
                  onClick={() => refreshMut.mutate()}
                  disabled={refreshMut.isPending}
                  className="flex items-center gap-1.5 rounded-full bg-white/20 px-3 py-1.5 text-xs font-semibold text-white disabled:opacity-60"
                >
                  <RefreshCw
                    size={14}
                    className={refreshMut.isPending ? "animate-spin" : ""}
                  />
                  {refreshMut.isPending ? "আপডেট হচ্ছে…" : "রিফ্রেশ"}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setHeadlineTab("ট্রেন্ডিং");
                    goToView("headlines");
                  }}
                  className="flex items-center gap-1 rounded-full bg-[#e879f9] px-3 py-1.5 text-xs font-bold text-[#2a0a4a]"
                >
                  <Flame size={14} /> ট্রেন্ডিং শিরোনাম
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setHeadlineTab("সব");
                    goToView("headlines");
                  }}
                  className="flex items-center gap-1 rounded-full bg-white/20 px-3 py-1.5 text-xs font-semibold text-white"
                >
                  সব শিরোনাম <ChevronRight size={14} />
                </button>
                </div>
              </div>

              {home.isPending ? (
                <p className="mt-3 text-sm text-white/85">
                  শিরোনাম লোড হচ্ছে…
                </p>
              ) : homeHeadlines.length === 0 ? (
                <div className="mt-3 text-center">
                  <p className="text-sm font-semibold text-white">
                    এখনো শিরোনাম আসেনি
                  </p>
                  <button
                    type="button"
                    onClick={() => refreshMut.mutate()}
                    disabled={refreshMut.isPending}
                    className="mt-2 rounded-full bg-[#e879f9] px-4 py-2 text-sm font-bold text-[#2a0a4a] disabled:opacity-60"
                  >
                    {refreshMut.isPending ? "আপডেট হচ্ছে…" : "শিরোনাম আনুন"}
                  </button>
                </div>
              ) : (
                <ul className="mt-3.5 max-h-72 space-y-2.5 overflow-y-auto overscroll-contain">
                  {homeHeadlines.slice(0, 8).map((h) => (
                    <li key={h.id}>
                      <a
                        href={h.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        aria-label={`${h.source}: ${h.title}`}
                        className="block rounded-2xl bg-white/[0.05] px-3.5 py-3 ring-1 ring-white/10 transition hover:bg-white/[0.09]"
                      >
                        <span className="flex flex-wrap items-center gap-2 text-[11px]">
                          <span className="rounded-full bg-[#e879f9] px-2 py-0.5 font-bold text-[#2a0a4a]">
                            {h.source}
                          </span>
                          {h.publishedAt && (
                            <span className="text-white/75">
                              {relativeBn(h.publishedAt)}
                            </span>
                          )}
                        </span>
                        <span className="mt-1 block text-sm font-semibold leading-snug text-white">
                          {h.title}
                        </span>
                      </a>
                    </li>
                  ))}
                </ul>
              )}

              {data?.headlinesFetchedAt && (
                <p className="mt-2 text-[11px] text-white/75">
                  শিরোনাম আপডেট: {relativeBn(data.headlinesFetchedAt)}
                </p>
              )}
              {refreshNotice && (
                <p role="status" className="mt-1 text-[11px] font-semibold text-[#f0abfc]">
                  {refreshNotice}
                </p>
              )}
            </section>
          )}

          {/* Gap below the date card like the user's screenshot: on
              home the সর্বশেষ box sits there (mt-6 above), on other
              views the title follows the date card directly. */}
          <div
            className="mt-6 flex items-center gap-3"
          >
            <AppIcon size={64} />
            <h1 className="text-3xl font-bold leading-tight sm:text-4xl">
              আজকের পত্রিকা{" "}
              <span className="bg-gradient-to-r from-[#f0abfc] via-[#e855de] to-[#a78bfa] bg-clip-text text-transparent">এক ক্লিকেই</span>
            </h1>
          </div>
          <p className="mt-2 max-w-xl text-sm leading-relaxed text-white/80">
            জাতীয় দৈনিক, অনলাইন পোর্টাল, ইংরেজি পত্রিকা, টিভি নিউজ, আঞ্চলিক
            পত্রিকা ও ই-পেপার - লোগোতে ক্লিক করলেই সেই পত্রিকার অফিসিয়াল
            ওয়েবসাইট খুলবে।
          </p>

          <label className="mt-5 flex items-center gap-2 rounded-2xl bg-white/[0.06] px-4 py-1 shadow-[0_14px_35px_rgba(0,0,0,0.4)] ring-1 ring-white/15 backdrop-blur focus-within:ring-[#e879f9]/60">
            <Search size={20} className="shrink-0 text-[#f0abfc]" />
            <input
              aria-label="পত্রিকা খুঁজুন"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                if (view !== "home") setView("home");
              }}
              placeholder="পত্রিকার নাম লিখে খুঁজুন… যেমন: প্রথম আলো"
              className="w-full bg-transparent py-2.5 text-base text-white outline-none placeholder:text-white/60"
            />
            {search && (
              <button
                type="button"
                aria-label="খোঁজা মুছুন"
                onClick={() => setSearch("")}
                className="shrink-0 rounded-full p-1 text-white/70"
              >
                <X size={18} />
              </button>
            )}
          </label>
        </div>

        {/* Headline ticker */}
        {homeHeadlines.length > 0 && (
          <div className="overflow-hidden border-t border-white/10 bg-black/35 py-2.5">
            <div className="ticker-track flex w-max gap-10 whitespace-nowrap px-4 text-sm">
              {[...homeHeadlines.slice(0, 12), ...homeHeadlines.slice(0, 12)].map(
                (h, i) => (
                  <span
                    key={`${h.id}-${i}`}
                    className="flex items-center gap-2 text-white/95"
                  >
                    <span className="rounded bg-[#e879f9] px-1.5 py-0.5 text-[11px] font-bold text-[#2a0a4a]">
                      {h.source}
                    </span>
                    {h.title}
                  </span>
                ),
              )}
            </div>
          </div>
        )}
      </header>

      <main className="mx-auto max-w-6xl px-4 pb-32 sm:px-6">
        {home.isPending && (
          <div className="py-16 text-center">
            <Newspaper size={40} className="mx-auto animate-pulse text-[#d946ef]" />
            <p className="mt-3 text-[var(--dim)]">পত্রিকা লোড হচ্ছে…</p>
          </div>
        )}
        {home.error && (
          <div className="py-16 text-center">
            <p className="font-semibold">লোড করা যায়নি</p>
            <p className="mt-1 text-sm text-[var(--dim)]">
              আবার চেষ্টা করুন।
            </p>
            <button
              type="button"
              onClick={() => home.refetch()}
              className="mt-4 rounded-full bg-[#d946ef] px-5 py-2 font-semibold text-white"
            >
              আবার চেষ্টা করুন
            </button>
          </div>
        )}

        {data && view === "home" && (
          <>
            {/* Category chips - dark, calm Modern Card / Programming
                Hero panel (not light/bright pink), easy on the eyes */}
            <nav
              aria-label="পত্রিকার বিভাগ"
              className="mt-5 rounded-3xl p-4 shadow-[0_18px_45px_rgba(0,0,0,0.4)] ring-1 ring-white/12 sm:p-5"
              style={{
                background:
                  "radial-gradient(80% 12rem at 90% -3rem, rgba(187,9,249,0.14) 0%, transparent 65%), radial-gradient(70% 10rem at 0% 110%, rgba(124,58,237,0.12) 0%, transparent 65%), linear-gradient(150deg, #14082b 0%, #0c0518 58%, #1a0b31 100%)",
              }}
            >
              <div className="flex flex-wrap justify-center gap-2">
                {["সব পত্রিকা", ...categories].map((c) => {
                  const count =
                    c === "সব পত্রিকা"
                      ? visible.length
                      : visible.filter((p) => p.category === c).length;
                  const active = category === c;
                  return (
                    <button
                      key={c}
                      type="button"
                      aria-pressed={active}
                      onClick={() => setCategory(c)}
                      className={`rounded-full px-4 py-2 text-sm font-semibold transition ${
                        active
                          ? "bg-[linear-gradient(120deg,#bb09f9,#6d28d9)] text-white shadow-[0_8px_24px_rgba(187,9,249,0.35)]"
                          : "bg-white/[0.05] text-[#e9e2ff] ring-1 ring-white/10 hover:bg-white/[0.09]"
                      }`}
                    >
                      {c}{" "}
                      <span
                        className={`ml-1 rounded-full px-1.5 text-xs ${
                          active
                            ? "bg-black/30 font-bold text-white"
                            : "text-white/75"
                        }`}
                      >
                        {bnNum(count)}
                      </span>
                    </button>
                  );
                })}
              </div>

            </nav>

            {search && (
              <p className="mt-2 text-sm text-[var(--dim)]">
                “{search}” খুঁজে {bnNum(filtered.length)}টি পত্রিকা পাওয়া গেছে
              </p>
            )}

            {filtered.length === 0 && (
              <div className="py-14 text-center">
                <Search size={36} className="mx-auto text-[var(--dim)]" />
                <p className="mt-3 font-semibold">কোনো পত্রিকা পাওয়া যায়নি</p>
                <p className="mt-1 text-sm text-[var(--dim)]">
                  অন্য নামে খুঁজুন।
                </p>
              </div>
            )}

            {category === "সব পত্রিকা" && !search && featured.length > 0 && (
              <section aria-label="জনপ্রিয় পত্রিকা" className="mt-7">
                <SectionTitle
                  icon={<Star size={20} className="text-[#d946ef]" />}
                  title="জনপ্রিয় পত্রিকা"
                />
                <div className="mt-3 grid grid-cols-2 gap-3.5 sm:grid-cols-3 sm:gap-4 lg:grid-cols-4">
                  {featured.map((p) => (
                    <PaperCard
                      key={p.id}
                      paper={p}
                      large
                      onOpen={openPaper}
                    />
                  ))}
                </div>
              </section>
            )}

            {category === "সব পত্রিকা" && !search && recent.length > 0 && (
              <section aria-label="সাম্প্রতিক পড়া" className="mt-10">
                <SectionTitle
                  icon={<Clock size={20} className="text-[#7c3aed]" />}
                  title="সাম্প্রতিক পড়া"
                />
                <div className="mt-3 flex flex-wrap gap-2">
                  {recent.map((p) => (
                    <a
                      key={p.id}
                      href={p.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      onClick={() => openPaper(p)}
                      aria-label={`${p.nameBn} অফিসিয়াল ওয়েবসাইট খুলুন`}
                      className="flex items-center gap-2 rounded-full border border-[var(--border)] bg-[var(--surface)] py-1.5 pl-2 pr-3 text-sm font-semibold shadow-sm"
                    >
                      <span
                        className="flex h-7 w-7 items-center justify-center rounded-full text-sm font-bold text-white"
                        style={{ background: p.color }}
                      >
                        {p.nameBn.charAt(0)}
                      </span>
                      {p.nameBn}
                      <ExternalLink size={13} className="text-[var(--dim)]" />
                    </a>
                  ))}
                </div>
              </section>
            )}

            {(category === "সব পত্রিকা" ? categories : [category]).map((cat) => {
              const inCat = filtered.filter((p) => p.category === cat);
              if (inCat.length === 0) return null;
              return (
                <section key={cat} aria-label={cat} className="mt-10">
                  <SectionTitle
                    icon={<LayoutGrid size={20} className="text-[#d946ef]" />}
                    title={cat}
                    count={inCat.length}
                  />
                  <div className="mt-3 grid grid-cols-2 gap-3.5 sm:grid-cols-3 sm:gap-4 lg:grid-cols-4">
                    {inCat.map((p) => (
                      <PaperCard
                        key={p.id}
                        paper={p}
                        onOpen={openPaper}
                      />
                    ))}
                  </div>
                </section>
              );
            })}

          </>
        )}

        {data && view === "headlines" && (
          <section aria-label="শিরোনাম" className="mt-5">
            <div className="flex flex-wrap items-center gap-3">
              <SectionTitle
                icon={<Newspaper size={22} className="text-[#d946ef]" />}
                title="শিরোনাম"
              />
              <button
                type="button"
                onClick={() => refreshMut.mutate()}
                disabled={refreshMut.isPending}
                className="ml-auto flex items-center gap-1.5 rounded-full px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
                style={{
                  background: "linear-gradient(120deg,#e855de,#7c3aed)",
                }}
              >
                <RefreshCw
                  size={15}
                  className={refreshMut.isPending ? "animate-spin" : ""}
                />
                {refreshMut.isPending ? "আপডেট হচ্ছে…" : "রিফ্রেশ করুন"}
              </button>
            </div>
            {data.headlinesFetchedAt && (
              <p className="mt-1 text-xs text-[var(--dim)]">
                শেষ আপডেট: {clockBn(data.headlinesFetchedAt)} (
                {relativeBn(data.headlinesFetchedAt)}) - শুধু শেষ ২৪ ঘণ্টার
                শিরোনাম, ক্লিক করলে মূল খবর খুলবে
              </p>
            )}
            {refreshNotice && (
              <p
                role="status"
                className="mt-2 rounded-2xl border border-[var(--border)] bg-[var(--surface)] px-4 py-2.5 text-sm font-semibold"
                style={{ borderTop: "4px solid #e879f9" }}
              >
                {refreshNotice}
              </p>
            )}

            {/* Headline sections - Modern Card Style gradient panel */}
            <nav
              aria-label="শিরোনামের সেকশন"
              className="mt-4 rounded-3xl p-4 shadow-[0_18px_45px_rgba(0,0,0,0.4)] ring-1 ring-white/12 sm:p-5"
              style={{
                background:
                  "radial-gradient(80% 12rem at 90% -3rem, rgba(232,85,222,0.30) 0%, transparent 65%), linear-gradient(150deg, #1e0b3d 0%, #150830 60%, #240a38 100%)",
              }}
            >
              <div className="flex flex-wrap justify-center gap-2">
                {["সব", "ট্রেন্ডিং", "সর্বশেষ", ...headlineSections].map((tab) => {
                  const count =
                    tab === "সব"
                      ? allHeadlines.length
                      : tab === "ট্রেন্ডিং"
                        ? trendingBd.length + trendingIntl.length
                        : headlines.filter((h) => h.section === tab).length;
                  const active = headlineTab === tab;
                  const Icon = HEADLINE_TAB_ICONS[tab] ?? Newspaper;
                  return (
                    <button
                      key={tab}
                      type="button"
                      aria-pressed={active}
                      aria-label={`${tab} শিরোনাম`}
                      onClick={() => {
                        setHeadlineTab(tab);
                        ensureFreshHeadlines();
                      }}
                      className={`flex items-center gap-1.5 rounded-full px-4 py-2 text-sm font-semibold transition ${
                        active
                          ? "bg-[linear-gradient(120deg,#e855de,#7c3aed)] text-white shadow-[0_8px_24px_rgba(217,70,239,0.45)]"
                          : "bg-white/[0.07] text-white/90 ring-1 ring-white/15 hover:bg-white/[0.13]"
                      }`}
                    >
                      <Icon size={15} />
                      {tab}
                      <span
                        className={`rounded-full px-1.5 text-xs ${
                          active
                            ? "bg-black/30 font-bold text-white"
                            : "text-white/75"
                        }`}
                      >
                        {bnNum(count)}
                      </span>
                    </button>
                  );
                })}
              </div>
            </nav>

            {headlineTab === "ট্রেন্ডিং" ? (
              <div className="mt-4 space-y-4">
                <p className="flex items-center gap-1.5 text-sm font-semibold text-[var(--dim)]">
                  <Flame size={16} className="text-[#d946ef]" />
                  বাংলাদেশ ও আন্তর্জাতিক ট্রেন্ডিং খবর বাংলায় - শুধু শেষ ২৪
                  ঘণ্টার শিরোনাম, প্রতি আধা ঘণ্টায় আপডেট হয়
                </p>
                <TrendingCard
                  title="বাংলাদেশের ট্রেন্ডিং"
                  description="আজকের সবচেয়ে আলোচিত খবর। ২৪ ঘণ্টা থাকবে, প্রতি আধা ঘণ্টায় আপডেট হয়। শুধু বাংলাদেশের খবর।"
                  icon={<MapPin size={20} className="text-[#d946ef]" />}
                  items={trendingBd}
                  accent="#d946ef"
                  onRefresh={() => refreshMut.mutate()}
                  refreshing={refreshMut.isPending}
                />
                <TrendingCard
                  title="আন্তর্জাতিক ট্রেন্ডিং"
                  description="আজকের সবচেয়ে আলোচিত খবর। ২৪ ঘণ্টা থাকবে, প্রতি আধা ঘণ্টায় আপডেট হয়। শুধু আন্তর্জাতিক খবর।"
                  icon={<Globe size={20} className="text-[#7c3aed]" />}
                  items={trendingIntl}
                  accent="#7c3aed"
                  onRefresh={() => refreshMut.mutate()}
                  refreshing={refreshMut.isPending}
                />
              </div>
            ) : (
              (() => {
                const items =
                  headlineTab === "সব"
                    ? allHeadlines
                    : headlines.filter((h) => h.section === headlineTab);
                const Icon = HEADLINE_TAB_ICONS[headlineTab] ?? Newspaper;
                return (
                  <div
                    className="mt-5 overflow-hidden rounded-3xl border border-white/10 shadow-[0_18px_45px_rgba(0,0,0,0.4)]"
                    style={{
                      borderTop: "5px solid #d946ef",
                      background:
                        "radial-gradient(75% 14rem at 92% -3rem, rgba(232,85,222,0.18) 0%, transparent 65%), linear-gradient(155deg, #1e0b3d 0%, #150830 58%, #220a36 100%)",
                    }}
                  >
                    <h3
                      className="flex items-center gap-2 px-4 pt-4 text-lg font-bold"
                      style={{ color: "var(--headline)" }}
                    >
                      <Icon size={20} className="text-[#d946ef]" />
                      {headlineTab} শিরোনাম
                      <span className="rounded-full bg-[#e879f9] px-2 py-0.5 text-xs font-bold text-[#2a0a4a]">
                        {bnNum(items.length)}টি
                      </span>
                    </h3>
                    {items.length === 0 ? (
                      <div className="px-4 py-10 text-center">
                        <Newspaper
                          size={32}
                          className="mx-auto text-[var(--dim)]"
                        />
                        <p className="mt-2 font-semibold">
                          এই সেকশনে এখনো শিরোনাম আসেনি
                        </p>
                        <button
                          type="button"
                          onClick={() => refreshMut.mutate()}
                          disabled={refreshMut.isPending}
                          className="mt-3 rounded-full px-5 py-2 font-semibold text-white disabled:opacity-60"
                          style={{
                            background:
                              "linear-gradient(120deg,#e855de,#7c3aed)",
                          }}
                        >
                          {refreshMut.isPending
                            ? "আপডেট হচ্ছে…"
                            : "শিরোনাম আনুন"}
                        </button>
                      </div>
                    ) : (
                      <HeadlineList
                        items={items}
                        numbered
                        showSection={headlineTab === "সব"}
                      />
                    )}
                  </div>
                );
              })()
            )}
          </section>
        )}

        {data && view === "links" && (
          <ImportantLinksView
            links={visibleLinks}
            categories={data.linkCategories}
            onOpen={(id) => linkClickMut.mutate(id)}
          />
        )}

      </main>

      {/* Bottom tab bar */}
      <nav
        aria-label="প্রধান মেনু"
        className="pb-safe fixed inset-x-0 bottom-0 z-30 border-t border-[var(--border)] shadow-[0_-4px_20px_rgba(0,0,0,0.45)]"
        style={{
          // Fully opaque: scrolled content must never show through
          // or merge with the bottom buttons.
          background:
            "linear-gradient(90deg, #0c0518, #1b0736 55%, #2b0a3d)",
        }}
      >
        <div className="mx-auto grid max-w-6xl grid-cols-3">
          {(
            [
              { key: "home", label: "পত্রিকা", icon: Home },
              { key: "headlines", label: "শিরোনাম", icon: Newspaper },
              { key: "links", label: "গুরুত্বপূর্ণ লিংক", icon: Link2 },
            ] as const
          ).map((tab) => {
            const Icon = tab.icon;
            const active = view === tab.key;
            return (
              <button
                key={tab.key}
                type="button"
                aria-pressed={active}
                aria-label={tab.label}
                onClick={() => {
                  // শিরোনাম tab always opens on ট্রেন্ডিং first, like
                  // the user's screenshot, so the trending option is
                  // never missing when entering from the bottom bar.
                  if (tab.key === "headlines") {
                    setHeadlineTab("ট্রেন্ডিং");
                  }
                  goToView(tab.key);
                }}
                className={`flex flex-col items-center gap-0.5 py-2.5 text-xs font-semibold ${
                  active ? "text-[#f0abfc]" : "text-[var(--dim)]"
                }`}
              >
                <span
                  className={`rounded-full px-4 py-1 ${
                    active
                      ? "bg-gradient-to-r from-[#e855de] to-[#7c3aed] text-white shadow-[0_8px_24px_rgba(217,70,239,0.45)]"
                      : ""
                  }`}
                >
                  <Icon size={20} />
                </span>
                {tab.label}
                {tab.key === "links" && visibleLinks.length > 0 && (
                  <span className="sr-only">
                    {bnNum(visibleLinks.length)}টি গুরুত্বপূর্ণ লিংক
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </nav>
    </div>
  );
}

// Important links (গুরুত্বপূর্ণ লিংক): Bangladesh's important websites
// stacked one below another like the newspaper logo cards - same
// Programming Hero colours and Modern Card Style premium design as the
// rest of the app. Clicking a logo/card opens that website directly.
function ImportantLinksView({
  links,
  categories,
  onOpen,
}: {
  links: ImportantLink[];
  categories: string[];
  onOpen: (id: number) => void;
}) {
  const [linkSearch, setLinkSearch] = useState("");
  const [linkCategory, setLinkCategory] = useState<string>("সবগুলো");

  const presentCategories = useMemo(() => {
    const counts = new Map<string, number>();
    for (const l of links) counts.set(l.category, (counts.get(l.category) ?? 0) + 1);
    const ordered = categories.filter((c) => counts.has(c));
    const extra = [...counts.keys()].filter((c) => !ordered.includes(c));
    return [...ordered, ...extra]
      .map((c) => ({ name: c, count: counts.get(c) ?? 0 }))
      .sort((a, b) => b.count - a.count);
  }, [links, categories]);

  const filtered = useMemo(() => {
    const q = linkSearch.trim().toLowerCase();
    return links.filter((l) => {
      if (linkCategory !== "সবগুলো" && l.category !== linkCategory) return false;
      if (!q) return true;
      return (
        l.title.toLowerCase().includes(q) ||
        l.description.toLowerCase().includes(q) ||
        l.category.toLowerCase().includes(q) ||
        domainOf(l.url).toLowerCase().includes(q)
      );
    });
  }, [links, linkSearch, linkCategory]);

  const grouped = linkCategory === "সবগুলো" && !linkSearch.trim();

  return (
    <section aria-label="গুরুত্বপূর্ণ লিংক" className="mt-5">
      <div
        className="rounded-3xl p-5 shadow-[0_18px_45px_rgba(0,0,0,0.45)] ring-1 ring-white/12"
        style={{
          background:
            "radial-gradient(70% 14rem at 90% -3rem, rgba(232,85,222,0.35) 0%, transparent 65%), linear-gradient(150deg,#1e0b3d,#0c0518 60%,#240a38)",
        }}
      >
        <h2 className="flex flex-wrap items-center gap-2 text-2xl font-bold text-white">
          <span
            className="flex h-10 w-10 items-center justify-center rounded-2xl text-white shadow-[0_10px_28px_rgba(217,70,239,0.5)] ring-1 ring-white/35"
            style={{
              background:
                "linear-gradient(135deg, #e855de 0%, #bb09f9 52%, #6366f1 115%)",
            }}
          >
            <Link2 size={20} />
          </span>
          গুরুত্বপূর্ণ লিংক
          <span className="rounded-full bg-[#e879f9] px-2.5 py-0.5 text-xs font-bold text-[#2a0a4a]">
            {bnNum(links.length)}টি
          </span>
        </h2>
        <p className="mt-2 text-sm leading-relaxed text-white/80">
          বাংলাদেশের গুরুত্বপূর্ণ ওয়েবসাইটের লিংক একসাথে - লোগোতে ক্লিক
          করলেই সরাসরি সেই ওয়েবসাইটে ঢুকে যাবেন।
        </p>
        <label className="mt-4 flex items-center gap-2 rounded-2xl bg-white/[0.06] px-4 py-1 shadow-[0_14px_35px_rgba(0,0,0,0.4)] ring-1 ring-white/15 backdrop-blur focus-within:ring-[#e879f9]/60">
          <Search size={20} className="shrink-0 text-[#f0abfc]" />
          <input
            aria-label="গুরুত্বপূর্ণ লিংক খুঁজুন"
            value={linkSearch}
            onChange={(e) => setLinkSearch(e.target.value)}
            placeholder="লিংকের নাম লিখে খুঁজুন… যেমন: পাসপোর্ট"
            className="w-full bg-transparent py-2.5 text-base text-white outline-none placeholder:text-white/60"
          />
          {linkSearch && (
            <button
              type="button"
              aria-label="খোঁজা মুছুন"
              onClick={() => setLinkSearch("")}
              className="shrink-0 rounded-full p-1 text-white/70"
            >
              <X size={18} />
            </button>
          )}
        </label>
      </div>

      {/* Link category chips - same Modern Card Style panel as papers */}
      <nav
        aria-label="গুরুত্বপূর্ণ লিংকের বিভাগ"
        className="mt-4 rounded-3xl p-4 shadow-[0_18px_45px_rgba(0,0,0,0.4)] ring-1 ring-white/12 sm:p-5"
        style={{
          background:
            "radial-gradient(80% 12rem at 90% -3rem, rgba(232,85,222,0.30) 0%, transparent 65%), linear-gradient(150deg, #1e0b3d 0%, #150830 60%, #240a38 100%)",
        }}
      >
        <div className="flex flex-wrap justify-center gap-2">
          {[
            { name: "সবগুলো", count: links.length },
            ...presentCategories,
          ].map((c) => {
            const active = linkCategory === c.name;
            return (
              <button
                key={c.name}
                type="button"
                aria-pressed={active}
                aria-label={`${c.name} লিংক`}
                onClick={() => setLinkCategory(c.name)}
                className={`rounded-full px-4 py-2 text-sm font-semibold transition ${
                  active
                    ? "bg-[linear-gradient(120deg,#e855de,#7c3aed)] text-white shadow-[0_8px_24px_rgba(217,70,239,0.45)]"
                    : "bg-white/[0.07] text-white/90 ring-1 ring-white/15 hover:bg-white/[0.13]"
                }`}
              >
                {c.name}{" "}
                <span
                  className={`ml-1 rounded-full px-1.5 text-xs ${
                    active ? "bg-black/30 font-bold text-white" : "text-white/75"
                  }`}
                >
                  {bnNum(c.count)}
                </span>
              </button>
            );
          })}
        </div>
      </nav>

      {linkSearch.trim() && (
        <p className="mt-3 text-sm text-[var(--dim)]">
          “{linkSearch.trim()}” খুঁজে {bnNum(filtered.length)}টি লিংক পাওয়া
          গেছে
        </p>
      )}

      {filtered.length === 0 ? (
        <div className="py-14 text-center">
          <Link2 size={36} className="mx-auto text-[var(--dim)]" />
          <p className="mt-3 font-semibold">কোনো লিংক পাওয়া যায়নি</p>
          <p className="mt-1 text-sm text-[var(--dim)]">অন্য নামে খুঁজুন।</p>
        </div>
      ) : grouped ? (
        presentCategories.map((cat) => {
          const inCat = filtered.filter((l) => l.category === cat.name);
          if (inCat.length === 0) return null;
          return (
            <section key={cat.name} aria-label={cat.name} className="mt-9">
              <SectionTitle
                icon={<Link2 size={20} className="text-[#d946ef]" />}
                title={cat.name}
                count={inCat.length}
              />
              <div className="mt-3.5 flex flex-col gap-3.5 lg:grid lg:grid-cols-2">
                {inCat.map((l) => (
                  <ImportantLinkCard key={l.id} link={l} onOpen={onOpen} />
                ))}
              </div>
            </section>
          );
        })
      ) : (
        <div className="mt-5 flex flex-col gap-3.5 lg:grid lg:grid-cols-2">
          {filtered.map((l) => (
            <ImportantLinkCard key={l.id} link={l} onOpen={onOpen} />
          ))}
        </div>
      )}
    </section>
  );
}

function ImportantLinkCard({
  link,
  onOpen,
}: {
  link: ImportantLink;
  onOpen: (id: number) => void;
}) {
  const logo = link.logoFile ? LINK_LOGOS[link.logoFile] : undefined;
  return (
    <article
      className="group relative overflow-hidden rounded-[1.6rem] shadow-[0_16px_40px_rgba(0,0,0,0.45)] ring-1 ring-white/12 transition duration-300 hover:-translate-y-0.5 hover:shadow-[0_22px_50px_rgba(187,9,249,0.28)] hover:ring-[#e879f9]/40"
      style={{
        background:
          "radial-gradient(120% 90% at 88% -12%, rgba(217,70,239,0.30) 0%, transparent 56%), radial-gradient(90% 70% at -10% 110%, rgba(124,58,237,0.28) 0%, transparent 60%), linear-gradient(160deg, #211040 0%, #170a30 56%, #260a3a 100%)",
      }}
    >
      {/* Modern Card Style top accent, like the newspaper cards */}
      <span
        aria-hidden="true"
        className="block h-1.5"
        style={{
          background:
            "linear-gradient(90deg, #e855de 0%, #bb09f9 55%, #7c3aed 100%)",
        }}
      />
      {/* Logo - click opens the website directly */}
      <a
        href={link.url}
        target="_blank"
        rel="noopener noreferrer"
        onClick={() => onOpen(link.id)}
        aria-label={`${link.title} লোগো - ওয়েবসাইট খুলুন`}
        className="flex items-center gap-4 px-4 py-4 sm:px-5"
      >
        {logo ? (
          <span className="flex h-16 w-16 shrink-0 items-center justify-center overflow-hidden rounded-2xl bg-white p-1.5 shadow-[0_10px_28px_rgba(217,70,239,0.35)] ring-1 ring-white/35">
            <img
              src={logo}
              alt={`${link.title} লোগো`}
              loading="lazy"
              className="max-h-full max-w-full object-contain"
            />
          </span>
        ) : (
          <span
            aria-hidden="true"
            className="flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl text-2xl font-bold text-white shadow-[0_10px_28px_rgba(217,70,239,0.5)] ring-1 ring-white/35"
            style={{
              background:
                "linear-gradient(135deg, #e855de 0%, #bb09f9 52%, #6366f1 115%)",
            }}
          >
            {link.title.charAt(0)}
          </span>
        )}
        <span className="min-w-0 flex-1">
          <span className="block text-lg font-bold leading-snug tracking-tight text-white">
            {link.title}
          </span>
          {link.description && (
            <span className="mt-0.5 line-clamp-2 block text-sm leading-relaxed text-white/75">
              {link.description}
            </span>
          )}
          <span className="mt-2 flex flex-wrap items-center gap-2">
            <span className="rounded-full bg-[#e879f9]/15 px-2.5 py-0.5 text-[11px] font-bold text-[#f0abfc] ring-1 ring-[#e879f9]/30">
              {link.category}
            </span>
            <span className="inline-flex max-w-full items-center gap-1 truncate rounded-full bg-white/[0.08] px-2.5 py-0.5 text-[11px] font-semibold text-white/90 ring-1 ring-white/15">
              <span className="truncate">{domainOf(link.url)}</span>
              <ExternalLink size={11} className="shrink-0 text-[#f0abfc]" />
            </span>
          </span>
        </span>
        <ChevronRight
          size={20}
          className="shrink-0 text-[#f0abfc]/80 transition group-hover:translate-x-0.5"
        />
      </a>
    </article>
  );
}

function SectionTitle({
  icon,
  title,
  count,
}: {
  icon: ReactNode;
  title: string;
  count?: number;
}) {
  return (
    <div>
      <h2
        className="flex items-center gap-2 text-xl font-bold tracking-tight"
        style={{ color: "var(--headline)" }}
      >
        {icon}
        {title}
        {count !== undefined && (
          <span className="rounded-full bg-[#e879f9] px-2 py-0.5 text-xs font-bold text-[#2a0a4a]">
            {bnNum(count)}টি
          </span>
        )}
      </h2>
      <span
        aria-hidden="true"
        className="mt-2 block h-1 w-14 rounded-full"
        style={{
          background: "linear-gradient(90deg, #e855de, #7c3aed)",
        }}
      />
    </div>
  );
}

function PaperCard({
  paper,
  large,
  onOpen,
}: {
  paper: Paper;
  large?: boolean;
  onOpen: (p: Paper) => void;
}) {
  return (
    <article
      className="group relative overflow-hidden rounded-[1.6rem] shadow-[0_16px_40px_rgba(0,0,0,0.45)] ring-1 ring-white/12 transition duration-300 hover:-translate-y-0.5 hover:shadow-[0_22px_50px_rgba(187,9,249,0.28)] hover:ring-[#e879f9]/40"
      style={{
        background: `radial-gradient(120% 90% at 88% -12%, color-mix(in srgb, ${paper.color} 42%, transparent) 0%, transparent 56%), radial-gradient(90% 70% at -10% 110%, rgba(124,58,237,0.28) 0%, transparent 60%), linear-gradient(160deg, #211040 0%, #170a30 56%, #260a3a 100%)`,
      }}
    >
      {/* Modern Card Style top accent: paper colour into pink */}
      <span
        aria-hidden="true"
        className="block h-1.5"
        style={{
          background: `linear-gradient(90deg, ${paper.color} 0%, #e855de 55%, #7c3aed 100%)`,
        }}
      />
      {/* Logo / nameplate - click opens the official website */}
      <a
        href={paper.url}
        target="_blank"
        rel="noopener noreferrer"
        onClick={() => onOpen(paper)}
        aria-label={`${paper.nameBn} লোগো - অফিসিয়াল ওয়েবসাইট খুলুন`}
        className="block px-3.5 pb-5 pt-5 text-center"
      >
        <span
          aria-hidden="true"
          className={`mx-auto flex items-center justify-center rounded-2xl font-bold text-white shadow-[0_10px_28px_rgba(217,70,239,0.5)] ring-1 ring-white/35 ${
            large ? "h-14 w-14 text-2xl" : "h-12 w-12 text-xl"
          }`}
          style={{
            background:
              "linear-gradient(135deg, #e855de 0%, #bb09f9 52%, #6366f1 115%)",
          }}
        >
          {paper.nameBn.charAt(0)}
        </span>
        <span
          className={`mt-2.5 block font-bold leading-snug tracking-tight ${
            large ? "text-2xl" : "text-xl"
          }`}
          style={{
            color: `color-mix(in srgb, ${paper.color} 38%, white)`,
            textShadow: "0 2px 10px rgba(0,0,0,0.45)",
          }}
        >
          {paper.nameBn}
        </span>
        <span className="mt-0.5 block truncate text-xs font-medium text-white/75">
          {paper.nameEn}
        </span>
        <span className="mt-3 inline-flex max-w-full items-center gap-1 truncate rounded-full bg-white/[0.08] px-2.5 py-1 text-[11px] font-semibold text-white/90 ring-1 ring-white/15">
          <span className="truncate">{domainOf(paper.url)}</span>
          <ExternalLink size={11} className="shrink-0 text-[#f0abfc]" />
        </span>
        <span className="mt-3 block text-[11px] font-semibold tracking-wide text-[#f0abfc]/90">
          {paper.category} · {paper.language}
          {paper.clickCount > 0 &&
            ` · ${bnNum(paper.clickCount)} বার পড়েছেন`}
        </span>
      </a>
    </article>
  );
}

const HEADLINE_TAB_ICONS: Record<string, typeof Newspaper> = {
  সব: Newspaper,
  ট্রেন্ডিং: Flame,
  সর্বশেষ: Clock,
  বাংলাদেশ: MapPin,
  আন্তর্জাতিক: Globe,
  খেলাধুলা: Trophy,
  বিনোদন: Clapperboard,
  "বিজনেস ও বিজ্ঞান": FlaskConical,
  স্বাস্থ্য: HeartPulse,
};

function HeadlineList({
  items,
  numbered,
  showSection,
}: {
  items: Headline[];
  numbered?: boolean;
  showSection?: boolean;
}) {
  return (
    <ul className="mt-2 divide-y divide-white/[0.07]">
      {items.map((h, i) => (
        <li key={h.id}>
          <a
            href={h.url}
            target="_blank"
            rel="noopener noreferrer"
            aria-label={`${h.source}: ${h.title}`}
            className="flex items-start gap-3 px-4 py-3.5 transition hover:bg-white/[0.05] sm:px-5"
          >
            {numbered && (
              <span className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-[#e879f9] text-sm font-bold text-[#2a0a4a]">
                {bnNum(i + 1)}
              </span>
            )}
            <span className="min-w-0">
              <span className="flex flex-wrap items-center gap-2 text-xs">
                <span
                  className="rounded-full px-2 py-0.5 font-bold text-white"
                  style={{
                    background: "linear-gradient(120deg,#e855de,#7c3aed)",
                  }}
                >
                  {h.source}
                </span>
                {showSection && (
                  <span className="rounded-full bg-white/[0.08] px-2 py-0.5 font-semibold text-white/85 ring-1 ring-white/15">
                    {h.section}
                  </span>
                )}
                {h.publishedAt && (
                  <span className="text-[var(--dim)]">
                    {relativeBn(h.publishedAt)}
                  </span>
                )}
              </span>
              <span className="mt-1.5 block text-base font-semibold leading-relaxed text-white/95">
                {h.title}
              </span>
            </span>
          </a>
        </li>
      ))}
    </ul>
  );
}

// Trending headlines card - Modern Card Style: dark purple-to-pink
// gradient card, coloured top border, pink number badges.
function TrendingCard({
  title,
  description,
  icon,
  items,
  accent,
  onRefresh,
  refreshing,
}: {
  title: string;
  description: string;
  icon: ReactNode;
  items: Headline[];
  accent: string;
  onRefresh: () => void;
  refreshing: boolean;
}) {
  return (
    <section
      aria-label={title}
      className="overflow-hidden rounded-3xl border border-white/10 shadow-[0_18px_45px_rgba(0,0,0,0.4)]"
      style={{
        borderTop: `5px solid ${accent}`,
        background:
          "radial-gradient(75% 14rem at 92% -3rem, rgba(232,85,222,0.18) 0%, transparent 65%), linear-gradient(155deg, #1e0b3d 0%, #150830 58%, #220a36 100%)",
      }}
    >
      <h3
        className="flex items-center gap-2 px-4 pt-4 text-lg font-bold"
        style={{ color: "var(--headline)" }}
      >
        <Flame size={20} className="text-[#d946ef]" />
        {icon}
        {title}
        <span className="rounded-full bg-[#e879f9] px-2 py-0.5 text-xs font-bold text-[#2a0a4a]">
          {bnNum(items.length)}টি
        </span>
      </h3>
      <p className="px-4 pt-1.5 text-sm font-semibold leading-relaxed text-[#f0abfc]/90">
        {description}
      </p>
      {items.length === 0 ? (
        <div className="px-4 py-10 text-center">
          <Flame size={32} className="mx-auto text-[var(--dim)]" />
          <p className="mt-2 font-semibold">ট্রেন্ডিং শিরোনাম এখনো আসেনি</p>
          <button
            type="button"
            onClick={onRefresh}
            disabled={refreshing}
            className="mt-3 rounded-full px-5 py-2 font-semibold text-white disabled:opacity-60"
            style={{ background: "linear-gradient(120deg,#e855de,#7c3aed)" }}
          >
            {refreshing ? "আপডেট হচ্ছে…" : "ট্রেন্ডিং শিরোনাম আনুন"}
          </button>
        </div>
      ) : (
        <HeadlineList items={items} numbered />
      )}
    </section>
  );
}

type PaperForm = {
  id: number | null;
  nameBn: string;
  nameEn: string;
  url: string;
  category: string;
  language: string;
  color: string;
  featured: boolean;
};

const emptyForm: PaperForm = {
  id: null,
  nameBn: "",
  nameEn: "",
  url: "",
  category: "জাতীয় দৈনিক",
  language: "বাংলা",
  color: "#7c3aed",
  featured: false,
};

function Management({
  papers,
  categories,
  links,
  linkCategories,
  headlinesCount,
  headlinesFetchedAt,
  onRefreshHeadlines,
  refreshing,
}: {
  papers: Paper[];
  categories: string[];
  links: ImportantLink[];
  linkCategories: string[];
  headlinesCount: number;
  headlinesFetchedAt: string | null;
  onRefreshHeadlines: () => void;
  refreshing: boolean;
}) {
  const queryClient = useQueryClient();
  const invalidate = () =>
    queryClient.invalidateQueries({ queryKey: ["home"] });
  const [form, setForm] = useState<PaperForm | null>(null);
  const [formError, setFormError] = useState("");
  const [notice, setNotice] = useState("");
  const [mgmtSearch, setMgmtSearch] = useState("");
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null);
  const [confirmClear, setConfirmClear] = useState(false);

  const saveMut = useMutation({
    mutationFn: (f: PaperForm) => api.saveNewspaper(f),
    onSuccess: () => {
      invalidate();
      setNotice(form?.id ? "পত্রিকা আপডেট হয়েছে।" : "নতুন পত্রিকা যোগ হয়েছে।");
      setForm(null);
      setFormError("");
    },
    onError: () => setFormError("সংরক্ষণ করা যায়নি। তথ্য যাচাই করে আবার চেষ্টা করুন।"),
  });
  const deleteMut = useMutation({
    mutationFn: (id: number) => api.deleteNewspaper({ id }),
    onSuccess: () => {
      invalidate();
      setConfirmDeleteId(null);
      setNotice("পত্রিকা মুছে ফেলা হয়েছে।");
    },
  });
  const hideMut = useMutation({
    mutationFn: (args: { id: number; hidden: boolean }) =>
      api.setHidden(args),
    onSuccess: invalidate,
  });
  const moveMut = useMutation({
    mutationFn: (args: { id: number; direction: "up" | "down" }) =>
      api.moveNewspaper(args),
    onSuccess: invalidate,
  });
  const restoreMut = useMutation({
    mutationFn: () => api.restoreDefaults({}),
    onSuccess: (r) => {
      invalidate();
      setNotice(
        r.added > 0
          ? `${bnNum(r.added)}টি ডিফল্ট পত্রিকা ফিরিয়ে আনা হয়েছে।`
          : "সব ডিফল্ট পত্রিকা ইতিমধ্যে আছে।",
      );
    },
  });
  const clearMut = useMutation({
    mutationFn: () => api.clearClickStats({}),
    onSuccess: () => {
      invalidate();
      setConfirmClear(false);
      setNotice("পড়ার হিসাব মুছে ফেলা হয়েছে।");
    },
  });

  const totalClicks = papers.reduce((s, p) => s + p.clickCount, 0);
  const hiddenCount = papers.filter((p) => p.hidden).length;

  const q = mgmtSearch.trim().toLowerCase();
  const list = papers.filter(
    (p) =>
      !q ||
      p.nameBn.toLowerCase().includes(q) ||
      p.nameEn.toLowerCase().includes(q) ||
      p.category.toLowerCase().includes(q),
  );

  const submitForm = () => {
    if (!form) return;
    if (!form.nameBn.trim()) {
      setFormError("পত্রিকার বাংলা নাম লিখুন।");
      return;
    }
    if (!form.nameEn.trim()) {
      setFormError("পত্রিকার ইংরেজি নাম লিখুন।");
      return;
    }
    if (!form.url.trim() || !form.url.includes(".")) {
      setFormError("সঠিক ওয়েবসাইট লিংক লিখুন। যেমন: example.com");
      return;
    }
    if (!form.category.trim()) {
      setFormError("বিভাগ লিখুন বা বেছে নিন।");
      return;
    }
    setFormError("");
    saveMut.mutate(form);
  };

  const stats: { label: string; value: string }[] = [
    { label: "মোট পত্রিকা", value: bnNum(papers.length) },
    { label: "দেখানো হচ্ছে", value: bnNum(papers.length - hiddenCount) },
    { label: "লুকানো", value: bnNum(hiddenCount) },
    { label: "গুরুত্বপূর্ণ লিংক", value: bnNum(links.length) },
    { label: "মোট ক্লিক", value: bnNum(totalClicks) },
    { label: "শিরোনাম", value: bnNum(headlinesCount) },
  ];

  return (
    <section aria-label="ম্যানেজমেন্ট সিস্টেম" className="mt-5">
      <div
        className="rounded-3xl p-5 text-white shadow-[0_18px_45px_rgba(0,0,0,0.45)] ring-1 ring-white/12"
        style={{
          background:
            "radial-gradient(70% 14rem at 90% -3rem, rgba(232,85,222,0.35) 0%, transparent 65%), linear-gradient(150deg,#1e0b3d,#0c0518 60%,#240a38)",
        }}
      >
        <h2 className="flex items-center gap-2 text-2xl font-bold">
          <Settings size={24} className="text-[#f0abfc]" />
          ম্যানেজমেন্ট সিস্টেম
        </h2>
        <p className="mt-1 text-sm text-white/85">
          পত্রিকা ও গুরুত্বপূর্ণ লিংক যোগ, সম্পাদনা, লুকানো, সাজানো ও হিসাব - সব এখান থেকে
          নিয়ন্ত্রণ করুন।
        </p>
        <div className="mt-4 grid grid-cols-3 gap-2 sm:grid-cols-6">
          {stats.map((s) => (
            <div
              key={s.label}
              className="rounded-2xl bg-white/15 px-3 py-2.5 text-center"
            >
              <div className="text-xl font-bold text-[#f0abfc]">{s.value}</div>
              <div className="text-[11px] font-medium text-white/85">
                {s.label}
              </div>
            </div>
          ))}
        </div>
      </div>

      {notice && (
        <p
          role="status"
          className="mt-3 rounded-2xl border border-green-800 bg-green-950 px-4 py-2.5 text-sm font-semibold text-green-200"
        >
          {notice}
        </p>
      )}

      <div className="mt-4 flex flex-wrap gap-2">
        <button
          type="button"
          onClick={() => {
            setForm({ ...emptyForm });
            setFormError("");
          }}
          className="flex items-center gap-1.5 rounded-full px-4 py-2.5 font-semibold text-white shadow"
          style={{ background: "linear-gradient(120deg,#e855de,#7c3aed)" }}
        >
          <Plus size={17} /> নতুন পত্রিকা যোগ করুন
        </button>
        <button
          type="button"
          onClick={onRefreshHeadlines}
          disabled={refreshing}
          className="flex items-center gap-1.5 rounded-full bg-[var(--wash)] px-4 py-2.5 font-semibold disabled:opacity-60"
        >
          <RefreshCw size={16} className={refreshing ? "animate-spin" : ""} />
          শিরোনাম রিফ্রেশ
          {headlinesFetchedAt && (
            <span className="text-xs text-[var(--dim)]">
              ({relativeBn(headlinesFetchedAt)})
            </span>
          )}
        </button>
        <button
          type="button"
          onClick={() => restoreMut.mutate()}
          disabled={restoreMut.isPending}
          className="flex items-center gap-1.5 rounded-full bg-[var(--wash)] px-4 py-2.5 font-semibold disabled:opacity-60"
        >
          <RotateCcw size={16} /> ডিফল্ট পত্রিকা ফিরিয়ে আনুন
        </button>
        {confirmClear ? (
          <span className="flex items-center gap-2 rounded-full bg-red-950 px-3 py-1.5">
            <span className="text-sm font-semibold text-red-300">
              হিসাব মুছবেন?
            </span>
            <button
              type="button"
              onClick={() => clearMut.mutate()}
              className="rounded-full bg-red-600 px-3 py-1.5 text-sm font-bold text-white"
            >
              হ্যাঁ, মুছুন
            </button>
            <button
              type="button"
              onClick={() => setConfirmClear(false)}
              className="rounded-full bg-[var(--wash)] px-3 py-1.5 text-sm font-semibold"
            >
              বাতিল
            </button>
          </span>
        ) : (
          <button
            type="button"
            onClick={() => setConfirmClear(true)}
            className="flex items-center gap-1.5 rounded-full bg-[var(--wash)] px-4 py-2.5 font-semibold"
          >
            <Trash2 size={16} /> পড়ার হিসাব মুছুন
          </button>
        )}
      </div>

      {form && (
        <form
          className="mt-4 rounded-3xl border border-[var(--border)] bg-[var(--surface)] p-5 shadow-md"
          style={{ borderTop: `5px solid ${form.color}` }}
          onSubmit={(e) => {
            e.preventDefault();
            submitForm();
          }}
        >
          <h3 className="text-lg font-bold">
            {form.id ? "পত্রিকা সম্পাদনা করুন" : "নতুন পত্রিকা যোগ করুন"}
          </h3>
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            <label className="block">
              <span className="text-sm font-semibold">বাংলা নাম *</span>
              <input
                aria-label="পত্রিকার বাংলা নাম"
                value={form.nameBn}
                {...FIELDS.saveNewspaper.nameBn}
                onChange={(e) => setForm({ ...form, nameBn: e.target.value })}
                placeholder="যেমন: প্রথম আলো"
                className="mt-1 w-full rounded-xl border border-[var(--border)] bg-[var(--bg)] px-3 py-2.5 text-[var(--text)] outline-none placeholder:text-[var(--dim)] focus:border-[#d946ef]"
              />
            </label>
            <label className="block">
              <span className="text-sm font-semibold">ইংরেজি নাম *</span>
              <input
                aria-label="পত্রিকার ইংরেজি নাম"
                value={form.nameEn}
                {...FIELDS.saveNewspaper.nameEn}
                onChange={(e) => setForm({ ...form, nameEn: e.target.value })}
                placeholder="যেমন: Prothom Alo"
                className="mt-1 w-full rounded-xl border border-[var(--border)] bg-[var(--bg)] px-3 py-2.5 text-[var(--text)] outline-none placeholder:text-[var(--dim)] focus:border-[#d946ef]"
              />
            </label>
            <label className="block sm:col-span-2">
              <span className="text-sm font-semibold">
                অফিসিয়াল ওয়েবসাইট লিংক *
              </span>
              <input
                aria-label="অফিসিয়াল ওয়েবসাইট লিংক"
                value={form.url}
                {...FIELDS.saveNewspaper.url}
                onChange={(e) => setForm({ ...form, url: e.target.value })}
                placeholder="যেমন: https://www.example.com"
                className="mt-1 w-full rounded-xl border border-[var(--border)] bg-[var(--bg)] px-3 py-2.5 text-[var(--text)] outline-none placeholder:text-[var(--dim)] focus:border-[#d946ef]"
              />
            </label>
            <label className="block">
              <span className="text-sm font-semibold">বিভাগ *</span>
              <input
                aria-label="পত্রিকার বিভাগ"
                value={form.category}
                {...FIELDS.saveNewspaper.category}
                list="paper-categories"
                onChange={(e) =>
                  setForm({ ...form, category: e.target.value })
                }
                className="mt-1 w-full rounded-xl border border-[var(--border)] bg-[var(--bg)] px-3 py-2.5 text-[var(--text)] outline-none placeholder:text-[var(--dim)] focus:border-[#d946ef]"
              />
              <datalist id="paper-categories">
                {categories.map((c) => (
                  <option key={c} value={c} />
                ))}
              </datalist>
            </label>
            <label className="block">
              <span className="text-sm font-semibold">ভাষা</span>
              <select
                aria-label="পত্রিকার ভাষা"
                value={form.language}
                onChange={(e) =>
                  setForm({ ...form, language: e.target.value })
                }
                className="mt-1 w-full rounded-xl border border-[var(--border)] bg-[var(--bg)] px-3 py-2.5 text-[var(--text)] outline-none placeholder:text-[var(--dim)] focus:border-[#d946ef]"
              >
                <option value="বাংলা">বাংলা</option>
                <option value="English">English</option>
                <option value="বাংলা + English">বাংলা + English</option>
              </select>
            </label>
            <label className="flex items-center gap-3">
              <span className="text-sm font-semibold">লোগোর রঙ</span>
              <input
                aria-label="লোগোর রঙ বেছে নিন"
                type="color"
                value={form.color}
                onChange={(e) => setForm({ ...form, color: e.target.value })}
                className="h-10 w-14 cursor-pointer rounded-lg border border-[var(--border)] bg-transparent"
              />
              <span
                className="text-xl font-bold"
                style={{
                  color: `color-mix(in srgb, ${form.color} 45%, white)`,
                }}
              >
                {form.nameBn || "পত্রিকার নাম"}
              </span>
            </label>
            <label className="flex cursor-pointer items-center gap-2.5 py-2">
              <input
                type="checkbox"
                aria-label="জনপ্রিয় পত্রিকা হিসেবে উপরে দেখান"
                checked={form.featured}
                onChange={(e) =>
                  setForm({ ...form, featured: e.target.checked })
                }
                className="h-5 w-5 accent-[#d946ef]"
              />
              <span className="text-sm font-semibold">
                জনপ্রিয় পত্রিকা হিসেবে উপরে দেখান
              </span>
            </label>
          </div>
          {formError && (
            <p role="alert" className="mt-3 text-sm font-semibold text-red-300">
              {formError}
            </p>
          )}
          <div className="mt-4 flex gap-2">
            <button
              type="submit"
              disabled={saveMut.isPending}
              className="rounded-full px-6 py-2.5 font-bold text-white disabled:opacity-60"
              style={{
                background: "linear-gradient(120deg,#e855de,#7c3aed)",
              }}
            >
              {saveMut.isPending ? "সংরক্ষণ হচ্ছে…" : "সংরক্ষণ করুন"}
            </button>
            <button
              type="button"
              onClick={() => setForm(null)}
              className="rounded-full bg-[var(--wash)] px-6 py-2.5 font-semibold"
            >
              বাতিল
            </button>
          </div>
        </form>
      )}

      <label className="mt-5 flex items-center gap-2 rounded-2xl border border-[var(--border)] bg-[var(--surface)] px-4 shadow-sm">
        <Search size={18} className="shrink-0 text-[var(--dim)]" />
        <input
          aria-label="ম্যানেজমেন্টে পত্রিকা খুঁজুন"
          value={mgmtSearch}
          onChange={(e) => setMgmtSearch(e.target.value)}
          placeholder="ম্যানেজমেন্টে পত্রিকা খুঁজুন…"
          className="w-full bg-transparent py-3 text-[var(--text)] outline-none placeholder:text-[var(--dim)]"
        />
      </label>

      <p className="mt-3 text-sm text-[var(--dim)]">
        {bnNum(list.length)}টি পত্রিকা
        {mgmtSearch && ` (“${mgmtSearch}” অনুযায়ী)`}
      </p>

      <ul className="mt-2 space-y-2">
        {list.map((p) => (
          <li
            key={p.id}
            className={`rounded-2xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3 shadow-sm ${
              p.hidden ? "opacity-55" : ""
            }`}
            style={{ borderTop: `4px solid ${p.color}` }}
          >
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
              <a
                href={p.url}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={`${p.nameBn} অফিসিয়াল ওয়েবসাইট খুলুন`}
                className="text-lg font-bold"
                style={{
                  color: `color-mix(in srgb, ${p.color} 45%, white)`,
                }}
              >
                {p.nameBn}
              </a>
              {p.featured && (
                <span className="rounded-full bg-[#e879f9] px-2 py-0.5 text-[11px] font-bold text-[#2a0a4a]">
                  জনপ্রিয়
                </span>
              )}
              {p.hidden && (
                <span className="rounded-full bg-[var(--wash)] px-2 py-0.5 text-[11px] font-bold text-[var(--dim)]">
                  লুকানো
                </span>
              )}
              <span className="text-xs text-[var(--dim)]">
                {p.category} · {domainOf(p.url)} · {bnNum(p.clickCount)} ক্লিক
              </span>
            </div>
            {confirmDeleteId === p.id ? (
              <div className="mt-2.5 flex flex-wrap items-center gap-2">
                <span className="text-sm font-semibold text-red-300">
                  “{p.nameBn}” মুছে ফেলবেন?
                </span>
                <button
                  type="button"
                  onClick={() => deleteMut.mutate(p.id)}
                  disabled={deleteMut.isPending}
                  className="rounded-full bg-red-600 px-4 py-1.5 text-sm font-bold text-white disabled:opacity-60"
                >
                  হ্যাঁ, মুছুন
                </button>
                <button
                  type="button"
                  onClick={() => setConfirmDeleteId(null)}
                  className="rounded-full bg-[var(--wash)] px-4 py-1.5 text-sm font-semibold"
                >
                  বাতিল
                </button>
              </div>
            ) : (
              <div className="mt-2.5 flex flex-wrap gap-1.5">
                <button
                  type="button"
                  aria-label={`${p.nameBn} সম্পাদনা করুন`}
                  onClick={() => {
                    setForm({
                      id: p.id,
                      nameBn: p.nameBn,
                      nameEn: p.nameEn,
                      url: p.url,
                      category: p.category,
                      language: p.language,
                      color: p.color,
                      featured: p.featured,
                    });
                    setFormError("");
                    window.scrollTo({ top: 0, behavior: "smooth" });
                  }}
                  className="flex items-center gap-1 rounded-full bg-[var(--wash)] px-3 py-1.5 text-sm font-semibold"
                >
                  <Pencil size={14} /> সম্পাদনা
                </button>
                <button
                  type="button"
                  aria-label={
                    p.hidden ? `${p.nameBn} দেখান` : `${p.nameBn} লুকান`
                  }
                  onClick={() =>
                    hideMut.mutate({ id: p.id, hidden: !p.hidden })
                  }
                  className="flex items-center gap-1 rounded-full bg-[var(--wash)] px-3 py-1.5 text-sm font-semibold"
                >
                  {p.hidden ? <Eye size={14} /> : <EyeOff size={14} />}
                  {p.hidden ? "দেখান" : "লুকান"}
                </button>
                <button
                  type="button"
                  aria-label={`${p.nameBn} উপরে নিন`}
                  onClick={() =>
                    moveMut.mutate({ id: p.id, direction: "up" })
                  }
                  className="flex items-center gap-1 rounded-full bg-[var(--wash)] px-3 py-1.5 text-sm font-semibold"
                >
                  <ArrowUp size={14} /> উপরে
                </button>
                <button
                  type="button"
                  aria-label={`${p.nameBn} নিচে নিন`}
                  onClick={() =>
                    moveMut.mutate({ id: p.id, direction: "down" })
                  }
                  className="flex items-center gap-1 rounded-full bg-[var(--wash)] px-3 py-1.5 text-sm font-semibold"
                >
                  <ArrowDown size={14} /> নিচে
                </button>
                <button
                  type="button"
                  aria-label={`${p.nameBn} মুছুন`}
                  onClick={() => setConfirmDeleteId(p.id)}
                  className="flex items-center gap-1 rounded-full bg-red-950 px-3 py-1.5 text-sm font-semibold text-red-300"
                >
                  <Trash2 size={14} /> মুছুন
                </button>
              </div>
            )}
          </li>
        ))}
      </ul>
      {list.length === 0 && (
        <p className="py-10 text-center text-[var(--dim)]">
          এই নামে কোনো পত্রিকা নেই।
        </p>
      )}

      <LinkManagement links={links} categories={linkCategories} />
    </section>
  );
}


// Management for important links: add, edit, hide, reorder, delete -
// same controls as newspaper management, in the separate #management
// screen only.
type LinkForm = {
  id: number | null;
  title: string;
  description: string;
  category: string;
  url: string;
  logoFile: string;
};

function LinkManagement({
  links,
  categories,
}: {
  links: ImportantLink[];
  categories: string[];
}) {
  const queryClient = useQueryClient();
  const invalidate = () =>
    queryClient.invalidateQueries({ queryKey: ["home"] });
  const [form, setForm] = useState<LinkForm | null>(null);
  const [formError, setFormError] = useState("");
  const [notice, setNotice] = useState("");
  const [search, setSearch] = useState("");
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null);

  const saveMut = useMutation({
    mutationFn: (f: LinkForm) => api.saveImportantLink(f),
    onSuccess: () => {
      invalidate();
      setNotice(form?.id ? "লিংক আপডেট হয়েছে।" : "নতুন লিংক যোগ হয়েছে।");
      setForm(null);
      setFormError("");
    },
    onError: () =>
      setFormError("সংরক্ষণ করা যায়নি। তথ্য যাচাই করে আবার চেষ্টা করুন।"),
  });
  const deleteMut = useMutation({
    mutationFn: (id: number) => api.deleteImportantLink({ id }),
    onSuccess: () => {
      invalidate();
      setConfirmDeleteId(null);
      setNotice("লিংক মুছে ফেলা হয়েছে।");
    },
  });
  const hideMut = useMutation({
    mutationFn: (args: { id: number; hidden: boolean }) =>
      api.setLinkHidden(args),
    onSuccess: invalidate,
  });
  const moveMut = useMutation({
    mutationFn: (args: { id: number; direction: "up" | "down" }) =>
      api.moveImportantLink(args),
    onSuccess: invalidate,
  });

  const q = search.trim().toLowerCase();
  const list = links.filter(
    (l) =>
      !q ||
      l.title.toLowerCase().includes(q) ||
      l.category.toLowerCase().includes(q) ||
      domainOf(l.url).toLowerCase().includes(q),
  );
  const totalClicks = links.reduce((sum, l) => sum + l.clickCount, 0);

  const submitForm = () => {
    if (!form) return;
    if (!form.title.trim()) {
      setFormError("লিংকের নাম লিখুন।");
      return;
    }
    if (!form.url.trim() || !form.url.includes(".")) {
      setFormError("সঠিক ওয়েবসাইট লিংক লিখুন। যেমন: example.com");
      return;
    }
    if (!form.category.trim()) {
      setFormError("বিভাগ লিখুন বা বেছে নিন।");
      return;
    }
    setFormError("");
    saveMut.mutate(form);
  };

  const inputClass =
    "mt-1 w-full rounded-xl border border-[var(--border)] bg-[var(--bg)] px-3 py-2.5 text-[var(--text)] outline-none placeholder:text-[var(--dim)] focus:border-[#d946ef]";

  return (
    <div className="mt-12">
      <SectionTitle
        icon={<Link2 size={22} className="text-[#d946ef]" />}
        title="গুরুত্বপূর্ণ লিংক ম্যানেজমেন্ট"
        count={links.length}
      />
      <p className="mt-1 text-sm text-[var(--dim)]">
        মোট {bnNum(totalClicks)} বার লিংকে ক্লিক হয়েছে। লিংক যোগ, সম্পাদনা,
        লুকানো ও সাজানো এখান থেকে করুন।
      </p>

      {notice && (
        <p
          role="status"
          className="mt-3 rounded-2xl border border-green-800 bg-green-950 px-4 py-2.5 text-sm font-semibold text-green-200"
        >
          {notice}
        </p>
      )}

      <button
        type="button"
        onClick={() => {
          setForm({
            id: null,
            title: "",
            description: "",
            category: categories[0] ?? "সাধারণ",
            url: "",
            logoFile: "",
          });
          setFormError("");
        }}
        className="mt-4 flex items-center gap-1.5 rounded-full px-4 py-2.5 font-semibold text-white shadow"
        style={{ background: "linear-gradient(120deg,#e855de,#7c3aed)" }}
      >
        <Plus size={17} /> নতুন লিংক যোগ করুন
      </button>

      {form && (
        <form
          className="mt-4 rounded-3xl border border-[var(--border)] bg-[var(--surface)] p-5 shadow-md"
          style={{ borderTop: "5px solid #d946ef" }}
          onSubmit={(e) => {
            e.preventDefault();
            submitForm();
          }}
        >
          <h3 className="text-lg font-bold">
            {form.id ? "লিংক সম্পাদনা করুন" : "নতুন লিংক যোগ করুন"}
          </h3>
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            <label className="block">
              <span className="text-sm font-semibold">নাম *</span>
              <input
                aria-label="লিংকের নাম"
                value={form.title}
                {...FIELDS.saveImportantLink.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                placeholder="যেমন: পাসপোর্টের আবেদন"
                className={inputClass}
              />
            </label>
            <label className="block">
              <span className="text-sm font-semibold">বিভাগ *</span>
              <input
                aria-label="লিংকের বিভাগ"
                value={form.category}
                {...FIELDS.saveImportantLink.category}
                list="link-categories"
                onChange={(e) =>
                  setForm({ ...form, category: e.target.value })
                }
                className={inputClass}
              />
              <datalist id="link-categories">
                {categories.map((c) => (
                  <option key={c} value={c} />
                ))}
              </datalist>
            </label>
            <label className="block sm:col-span-2">
              <span className="text-sm font-semibold">ওয়েবসাইট লিংক *</span>
              <input
                aria-label="লিংকের ওয়েবসাইট ঠিকানা"
                value={form.url}
                {...FIELDS.saveImportantLink.url}
                onChange={(e) => setForm({ ...form, url: e.target.value })}
                placeholder="যেমন: https://www.example.gov.bd"
                className={inputClass}
              />
            </label>
            <label className="block sm:col-span-2">
              <span className="text-sm font-semibold">বর্ণনা</span>
              <input
                aria-label="লিংকের বর্ণনা"
                value={form.description}
                {...FIELDS.saveImportantLink.description}
                onChange={(e) =>
                  setForm({ ...form, description: e.target.value })
                }
                placeholder="ছোট করে লিখুন এই লিংকে কী হয়"
                className={inputClass}
              />
            </label>
            <label className="block">
              <span className="text-sm font-semibold">লোগো</span>
              <select
                aria-label="লিংকের লোগো বেছে নিন"
                value={form.logoFile}
                onChange={(e) =>
                  setForm({ ...form, logoFile: e.target.value })
                }
                className={inputClass}
              >
                <option value="">লোগো নেই - নামের অক্ষর দেখাবে</option>
                {Object.keys(LINK_LOGOS).map((f) => (
                  <option key={f} value={f}>
                    {f}
                  </option>
                ))}
              </select>
            </label>
            <div className="flex items-end gap-3 pb-1">
              {form.logoFile && LINK_LOGOS[form.logoFile] ? (
                <span className="flex h-14 w-14 items-center justify-center overflow-hidden rounded-2xl bg-white p-1.5 ring-1 ring-white/35">
                  <img
                    src={LINK_LOGOS[form.logoFile]}
                    alt="বেছে নেওয়া লোগো"
                    className="max-h-full max-w-full object-contain"
                  />
                </span>
              ) : (
                <span
                  aria-hidden="true"
                  className="flex h-14 w-14 items-center justify-center rounded-2xl text-xl font-bold text-white ring-1 ring-white/35"
                  style={{
                    background:
                      "linear-gradient(135deg, #e855de 0%, #bb09f9 52%, #6366f1 115%)",
                  }}
                >
                  {(form.title || "ল").charAt(0)}
                </span>
              )}
              <span className="text-sm font-semibold text-[var(--dim)]">
                লোগোর প্রিভিউ
              </span>
            </div>
          </div>
          {formError && (
            <p role="alert" className="mt-3 text-sm font-semibold text-red-300">
              {formError}
            </p>
          )}
          <div className="mt-4 flex gap-2">
            <button
              type="submit"
              disabled={saveMut.isPending}
              className="rounded-full px-6 py-2.5 font-bold text-white disabled:opacity-60"
              style={{ background: "linear-gradient(120deg,#e855de,#7c3aed)" }}
            >
              {saveMut.isPending ? "সংরক্ষণ হচ্ছে…" : "সংরক্ষণ করুন"}
            </button>
            <button
              type="button"
              onClick={() => setForm(null)}
              className="rounded-full bg-[var(--wash)] px-6 py-2.5 font-semibold"
            >
              বাতিল
            </button>
          </div>
        </form>
      )}

      <label className="mt-5 flex items-center gap-2 rounded-2xl border border-[var(--border)] bg-[var(--surface)] px-4 shadow-sm">
        <Search size={18} className="shrink-0 text-[var(--dim)]" />
        <input
          aria-label="ম্যানেজমেন্টে লিংক খুঁজুন"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="ম্যানেজমেন্টে লিংক খুঁজুন…"
          className="w-full bg-transparent py-3 text-[var(--text)] outline-none placeholder:text-[var(--dim)]"
        />
      </label>
      <p className="mt-3 text-sm text-[var(--dim)]">
        {bnNum(list.length)}টি লিংক{search && ` (“${search}” অনুযায়ী)`}
      </p>

      <ul className="mt-2 space-y-2">
        {list.map((l) => (
          <li
            key={l.id}
            className={`rounded-2xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3 shadow-sm ${
              l.hidden ? "opacity-55" : ""
            }`}
            style={{ borderTop: "4px solid #d946ef" }}
          >
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
              {l.logoFile && LINK_LOGOS[l.logoFile] && (
                <span className="flex h-9 w-9 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-white p-1">
                  <img
                    src={LINK_LOGOS[l.logoFile]}
                    alt=""
                    loading="lazy"
                    className="max-h-full max-w-full object-contain"
                  />
                </span>
              )}
              <a
                href={l.url}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={`${l.title} ওয়েবসাইট খুলুন`}
                className="text-base font-bold text-white"
              >
                {l.title}
              </a>
              {l.hidden && (
                <span className="rounded-full bg-[var(--wash)] px-2 py-0.5 text-[11px] font-bold text-[var(--dim)]">
                  লুকানো
                </span>
              )}
              <span className="text-xs text-[var(--dim)]">
                {l.category} · {domainOf(l.url)} · {bnNum(l.clickCount)} ক্লিক
              </span>
            </div>
            {confirmDeleteId === l.id ? (
              <div className="mt-2.5 flex flex-wrap items-center gap-2">
                <span className="text-sm font-semibold text-red-300">
                  “{l.title}” মুছে ফেলবেন?
                </span>
                <button
                  type="button"
                  onClick={() => deleteMut.mutate(l.id)}
                  disabled={deleteMut.isPending}
                  className="rounded-full bg-red-600 px-4 py-1.5 text-sm font-bold text-white disabled:opacity-60"
                >
                  হ্যাঁ, মুছুন
                </button>
                <button
                  type="button"
                  onClick={() => setConfirmDeleteId(null)}
                  className="rounded-full bg-[var(--wash)] px-4 py-1.5 text-sm font-semibold"
                >
                  বাতিল
                </button>
              </div>
            ) : (
              <div className="mt-2.5 flex flex-wrap gap-1.5">
                <button
                  type="button"
                  aria-label={`${l.title} সম্পাদনা করুন`}
                  onClick={() => {
                    setForm({
                      id: l.id,
                      title: l.title,
                      description: l.description,
                      category: l.category,
                      url: l.url,
                      logoFile: l.logoFile,
                    });
                    setFormError("");
                  }}
                  className="flex items-center gap-1 rounded-full bg-[var(--wash)] px-3 py-1.5 text-sm font-semibold"
                >
                  <Pencil size={14} /> সম্পাদনা
                </button>
                <button
                  type="button"
                  aria-label={l.hidden ? `${l.title} দেখান` : `${l.title} লুকান`}
                  onClick={() => hideMut.mutate({ id: l.id, hidden: !l.hidden })}
                  className="flex items-center gap-1 rounded-full bg-[var(--wash)] px-3 py-1.5 text-sm font-semibold"
                >
                  {l.hidden ? <Eye size={14} /> : <EyeOff size={14} />}
                  {l.hidden ? "দেখান" : "লুকান"}
                </button>
                <button
                  type="button"
                  aria-label={`${l.title} উপরে নিন`}
                  onClick={() => moveMut.mutate({ id: l.id, direction: "up" })}
                  className="flex items-center gap-1 rounded-full bg-[var(--wash)] px-3 py-1.5 text-sm font-semibold"
                >
                  <ArrowUp size={14} /> উপরে
                </button>
                <button
                  type="button"
                  aria-label={`${l.title} নিচে নিন`}
                  onClick={() =>
                    moveMut.mutate({ id: l.id, direction: "down" })
                  }
                  className="flex items-center gap-1 rounded-full bg-[var(--wash)] px-3 py-1.5 text-sm font-semibold"
                >
                  <ArrowDown size={14} /> নিচে
                </button>
                <button
                  type="button"
                  aria-label={`${l.title} মুছুন`}
                  onClick={() => setConfirmDeleteId(l.id)}
                  className="flex items-center gap-1 rounded-full bg-red-950 px-3 py-1.5 text-sm font-semibold text-red-300"
                >
                  <Trash2 size={14} /> মুছুন
                </button>
              </div>
            )}
          </li>
        ))}
      </ul>
      {list.length === 0 && (
        <p className="py-10 text-center text-[var(--dim)]">
          এই নামে কোনো লিংক নেই।
        </p>
      )}
    </div>
  );
}
