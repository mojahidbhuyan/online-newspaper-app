import { defineAction, z, type ActionsModule, type Ctx } from "@hatch/space-sdk";
import { and, asc, eq, isNull, lt, or, sql } from "drizzle-orm";
import * as schema from "./schema";
import { IMPORTANT_LINKS_SEED, LINK_CATEGORIES } from "./importantLinksSeed";

// Categories in display order. Management can add custom categories too.
export const CATEGORIES = [
  "জাতীয় দৈনিক",
  "অনলাইন পোর্টাল",
  "ইংরেজি পত্রিকা",
  "টিভি নিউজ",
  "আঞ্চলিক পত্রিকা",
  "ই-পেপার",
] as const;

type SeedPaper = {
  nameBn: string;
  nameEn: string;
  url: string;
  category: string;
  language: string;
  color: string;
  featured?: boolean;
};

// Official websites verified against published directory listings
// (Wikipedia list of newspapers in Bangladesh and BD newspaper directories)
// during the build. Seeded once; afterwards fully user-managed.
const SEED: SeedPaper[] = [
  // জাতীয় দৈনিক
  { nameBn: "প্রথম আলো", nameEn: "Prothom Alo", url: "https://www.prothomalo.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#d9232d", featured: true },
  { nameBn: "বাংলাদেশ প্রতিদিন", nameEn: "Bangladesh Pratidin", url: "https://www.bd-pratidin.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#c8102e", featured: true },
  { nameBn: "যুগান্তর", nameEn: "Jugantor", url: "https://www.jugantor.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#b91c1c", featured: true },
  { nameBn: "কালের কণ্ঠ", nameEn: "Kaler Kantho", url: "https://www.kalerkantho.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#7c3aed", featured: true },
  { nameBn: "ইত্তেফাক", nameEn: "The Daily Ittefaq", url: "https://www.ittefaq.com.bd", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#047857", featured: true },
  { nameBn: "সমকাল", nameEn: "Samakal", url: "https://samakal.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#dc2626", featured: true },
  { nameBn: "জনকণ্ঠ", nameEn: "Janakantha", url: "https://www.dailyjanakantha.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#991b1b" },
  { nameBn: "মানবজমিন", nameEn: "Manab Zamin", url: "https://mzamin.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#db2777" },
  { nameBn: "নয়া দিগন্ত", nameEn: "Daily Naya Diganta", url: "https://www.dailynayadiganta.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#15803d" },
  { nameBn: "বণিক বার্তা", nameEn: "Bonik Barta", url: "https://bonikbarta.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#0369a1" },
  { nameBn: "আজকের পত্রিকা", nameEn: "Ajker Patrika", url: "https://www.ajkerpatrika.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#1d4ed8" },
  { nameBn: "কালবেলা", nameEn: "Kalbela", url: "https://www.kalbela.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#e11d48" },
  { nameBn: "আমার দেশ", nameEn: "Amar Desh", url: "https://dailyamardesh.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#7f1d1d" },
  { nameBn: "দেশ রূপান্তর", nameEn: "Desh Rupantor", url: "https://www.deshrupantor.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#7c3aed" },
  { nameBn: "দৈনিক বাংলা", nameEn: "Dainik Bangla", url: "https://dainikbangla.com.bd", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#b91c1c" },
  { nameBn: "আমার সংবাদ", nameEn: "Amar Sangbad", url: "https://www.amarsangbad.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#ea580c" },
  { nameBn: "সময়ের আলো", nameEn: "Shomoyer Alo", url: "https://www.shomoyeralo.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#f59e0b" },
  { nameBn: "ভোরের কাগজ", nameEn: "Bhorer Kagoj", url: "https://www.bhorerkagoj.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#0891b2" },
  { nameBn: "ইনকিলাব", nameEn: "Daily Inqilab", url: "https://www.dailyinqilab.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#166534" },
  { nameBn: "সংবাদ", nameEn: "The Sangbad", url: "https://sangbad.net.bd", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#b45309" },
  { nameBn: "যায়যায়দিন", nameEn: "Jai Jai Din", url: "https://www.jaijaidinbd.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#dc2626" },
  { nameBn: "আমাদের সময়", nameEn: "Amader Shomoy", url: "https://www.dainikamadershomoy.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#c2410c" },
  { nameBn: "আলোকিত বাংলাদেশ", nameEn: "Alokito Bangladesh", url: "https://www.alokitobangladesh.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#0369a1" },
  { nameBn: "সংগ্রাম", nameEn: "Daily Sangram", url: "https://www.dailysangram.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#14532d" },
  { nameBn: "মানবকণ্ঠ", nameEn: "Manob Kantha", url: "https://manobkantha.com.bd", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#be123c" },
  { nameBn: "দিনকাল", nameEn: "Daily Dinkal", url: "https://www.dailydinkal.net", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#9f1239" },
  { nameBn: "খোলা কাগজ", nameEn: "Khola Kagoj", url: "https://kholakagojbd.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#0e7490" },
  { nameBn: "গণকণ্ঠ", nameEn: "Gonokantho", url: "https://www.gonokantho.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#b45309" },
  { nameBn: "বাংলাদেশের খবর", nameEn: "Bangladesher Khabor", url: "https://www.bangladesherkhabor.net", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#065f46" },
  { nameBn: "প্রতিদিনের সংবাদ", nameEn: "Protidiner Sangbad", url: "https://www.protidinersangbad.com", category: "জাতীয় দৈনিক", language: "বাংলা", color: "#6d28d9" },
  // অনলাইন পোর্টাল
  { nameBn: "বিডিনিউজ২৪", nameEn: "bdnews24.com", url: "https://bangla.bdnews24.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#b91c1c", featured: true },
  { nameBn: "বাংলানিউজ২৪", nameEn: "Banglanews24", url: "https://www.banglanews24.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#15803d", featured: true },
  { nameBn: "জাগোনিউজ২৪", nameEn: "Jagonews24", url: "https://www.jagonews24.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#ea580c", featured: true },
  { nameBn: "বাংলা ট্রিবিউন", nameEn: "Bangla Tribune", url: "https://www.banglatribune.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#c026d3", featured: true },
  { nameBn: "ঢাকা পোস্ট", nameEn: "Dhaka Post", url: "https://www.dhakapost.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#1e40af", featured: true },
  { nameBn: "রাইজিংবিডি", nameEn: "RisingBD", url: "https://www.risingbd.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#0891b2" },
  { nameBn: "বার্তা২৪", nameEn: "Barta24", url: "https://www.barta24.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#dc2626" },
  { nameBn: "বিডি২৪লাইভ", nameEn: "BD24Live", url: "https://www.bd24live.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#7c2d12" },
  { nameBn: "ডেইলি বাংলাদেশ", nameEn: "Daily Bangladesh", url: "https://www.daily-bangladesh.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#166534" },
  { nameBn: "এশিয়া পোস্ট", nameEn: "Asia Post", url: "https://www.asia-post.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#9a3412" },
  { nameBn: "নিউজবাংলা২৪", nameEn: "NewsBangla24", url: "https://www.newsbangla24.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#0f766e" },
  { nameBn: "সময়ের কণ্ঠস্বর", nameEn: "Somoyer Konthosor", url: "https://www.somoyerkonthosor.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#a16207" },
  { nameBn: "ঢাকা মেইল", nameEn: "Dhaka Mail", url: "https://dhakamail.com", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#3730a3" },
  { nameBn: "সারাবাংলা", nameEn: "Sarabangla", url: "https://www.sarabangla.net", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#be185d" },
  { nameBn: "বিবিসি বাংলা", nameEn: "BBC Bangla", url: "https://www.bbc.com/bengali", category: "অনলাইন পোর্টাল", language: "বাংলা", color: "#b80000" },
  // ইংরেজি পত্রিকা
  { nameBn: "দ্য ডেইলি স্টার", nameEn: "The Daily Star", url: "https://www.thedailystar.net", category: "ইংরেজি পত্রিকা", language: "English", color: "#1d4ed8", featured: true },
  { nameBn: "ঢাকা ট্রিবিউন", nameEn: "Dhaka Tribune", url: "https://www.dhakatribune.com", category: "ইংরেজি পত্রিকা", language: "English", color: "#c2410c", featured: true },
  { nameBn: "দ্য বিজনেস স্ট্যান্ডার্ড", nameEn: "The Business Standard", url: "https://www.tbsnews.net", category: "ইংরেজি পত্রিকা", language: "English", color: "#0f766e" },
  { nameBn: "নিউ এজ", nameEn: "New Age", url: "https://www.newagebd.net", category: "ইংরেজি পত্রিকা", language: "English", color: "#0f766e" },
  { nameBn: "ফিন্যান্সিয়াল এক্সপ্রেস", nameEn: "The Financial Express", url: "https://thefinancialexpress.com.bd", category: "ইংরেজি পত্রিকা", language: "English", color: "#1e3a8a" },
  { nameBn: "ডেইলি সান", nameEn: "Daily Sun", url: "https://www.daily-sun.com", category: "ইংরেজি পত্রিকা", language: "English", color: "#ea580c" },
  { nameBn: "ডেইলি অবজারভার", nameEn: "The Daily Observer", url: "https://observerbd.com", category: "ইংরেজি পত্রিকা", language: "English", color: "#0369a1" },
  { nameBn: "দ্য ইন্ডিপেনডেন্ট", nameEn: "The Independent", url: "https://www.theindependentbd.com", category: "ইংরেজি পত্রিকা", language: "English", color: "#991b1b" },
  { nameBn: "প্রথম আলো ইংরেজি", nameEn: "Prothom Alo English", url: "https://en.prothomalo.com", category: "ইংরেজি পত্রিকা", language: "English", color: "#d9232d" },
  { nameBn: "বিএসএস নিউজ", nameEn: "BSS News", url: "https://www.bssnews.net", category: "ইংরেজি পত্রিকা", language: "English", color: "#065f46" },
  // টিভি নিউজ
  { nameBn: "সময় টিভি", nameEn: "Somoy TV", url: "https://www.somoynews.tv", category: "টিভি নিউজ", language: "বাংলা", color: "#dc2626", featured: true },
  { nameBn: "যমুনা টিভি", nameEn: "Jamuna TV", url: "https://www.jamuna.tv", category: "টিভি নিউজ", language: "বাংলা", color: "#1d4ed8", featured: true },
  { nameBn: "একাত্তর টিভি", nameEn: "Ekattor TV", url: "https://www.ekattor.tv", category: "টিভি নিউজ", language: "বাংলা", color: "#b91c1c" },
  { nameBn: "চ্যানেল ২৪", nameEn: "Channel 24", url: "https://www.channel24bd.tv", category: "টিভি নিউজ", language: "বাংলা", color: "#ea580c" },
  { nameBn: "ইন্ডিপেনডেন্ট টেলিভিশন", nameEn: "Independent Television", url: "https://www.itvbd.com", category: "টিভি নিউজ", language: "বাংলা", color: "#c8102e" },
  { nameBn: "এটিএন নিউজ", nameEn: "ATN News", url: "https://www.atnnewstv.com", category: "টিভি নিউজ", language: "বাংলা", color: "#7c2d12" },
  { nameBn: "নিউজ২৪", nameEn: "News24", url: "https://www.news24bd.tv", category: "টিভি নিউজ", language: "বাংলা", color: "#ea580c" },
  { nameBn: "ডিবিসি নিউজ", nameEn: "DBC News", url: "https://www.dbcnews.tv", category: "টিভি নিউজ", language: "বাংলা", color: "#0e7490" },
  { nameBn: "চ্যানেল আই", nameEn: "Channel i", url: "https://www.channelionline.com", category: "টিভি নিউজ", language: "বাংলা", color: "#15803d" },
  { nameBn: "এনটিভি", nameEn: "NTV", url: "https://www.ntvbd.com", category: "টিভি নিউজ", language: "বাংলা", color: "#166534" },
  { nameBn: "বাংলাভিশন", nameEn: "Banglavision", url: "https://www.bvnews24.com", category: "টিভি নিউজ", language: "বাংলা", color: "#6d28d9" },
  // আঞ্চলিক পত্রিকা
  { nameBn: "দৈনিক আজাদী", nameEn: "Dainik Azadi (Chattogram)", url: "https://dainikazadi.net", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#991b1b" },
  { nameBn: "দৈনিক পূর্বকোণ", nameEn: "Dainik Purbokone (Chattogram)", url: "https://dainikpurbokone.net", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#1e40af" },
  { nameBn: "সুপ্রভাত বাংলাদেশ", nameEn: "Suprobhat Bangladesh (Chattogram)", url: "https://www.suprobhat.com", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#f59e0b" },
  { nameBn: "চট্টগ্রাম প্রতিদিন", nameEn: "Chattogram Pratidin", url: "https://www.ctgpratidin.com", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#0f766e" },
  { nameBn: "সোনালী সংবাদ", nameEn: "Sonali Sangbad (Rajshahi)", url: "https://www.sonalisangbad.com", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#b45309" },
  { nameBn: "সোনার দেশ", nameEn: "Sonar Desh (Rajshahi)", url: "https://www.sonardesh.com", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#a16207" },
  { nameBn: "দৈনিক করতোয়া", nameEn: "Daily Karatoa (Bogura)", url: "https://www.dailykaratoa.com", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#0369a1" },
  { nameBn: "দৈনিক পূর্বাঞ্চল", nameEn: "Daily Purbanchal (Khulna)", url: "https://www.purbanchal.com", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#065f46" },
  { nameBn: "সিলেটের ডাক", nameEn: "Sylheter Dak (Sylhet)", url: "https://www.sylheterdak.com.bd", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#15803d" },
  { nameBn: "ডেইলি কক্সবাজার", nameEn: "Daily Cox's Bazar", url: "https://www.dailycoxsbazar.com", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#0891b2" },
  { nameBn: "একুশে পত্রিকা", nameEn: "Ekushey Patrika (Chattogram)", url: "https://ekushey-patrika.com", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#be123c" },
  { nameBn: "পদ্মা টাইমস২৪", nameEn: "Padma Times24 (Rajshahi)", url: "https://padmatimes24.com", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#3730a3" },
  { nameBn: "দৈনিক স্পন্দন", nameEn: "Daily Spandan (Jashore)", url: "https://www.dailyspandan.com", category: "আঞ্চলিক পত্রিকা", language: "বাংলা", color: "#9f1239" },
  // ই-পেপার
  { nameBn: "ই-প্রথম আলো", nameEn: "E-Prothom Alo", url: "https://epaper.prothomalo.com", category: "ই-পেপার", language: "বাংলা", color: "#d9232d", featured: true },
  { nameBn: "ই-যুগান্তর", nameEn: "E-Jugantor", url: "https://epaper.jugantor.com", category: "ই-পেপার", language: "বাংলা", color: "#b91c1c" },
  { nameBn: "ই-সমকাল", nameEn: "E-Samakal", url: "https://epaper.samakal.com", category: "ই-পেপার", language: "বাংলা", color: "#dc2626" },
  { nameBn: "ই-ইত্তেফাক", nameEn: "E-Ittefaq", url: "https://epaper.ittefaq.com.bd", category: "ই-পেপার", language: "বাংলা", color: "#047857" },
  { nameBn: "ই-কালের কণ্ঠ", nameEn: "E-Kaler Kantho", url: "https://www.kalerkantho.com/epaper", category: "ই-পেপার", language: "বাংলা", color: "#7c3aed" },
  { nameBn: "ই-নয়া দিগন্ত", nameEn: "E-Naya Diganta", url: "https://enayadiganta.com", category: "ই-পেপার", language: "বাংলা", color: "#15803d" },
  { nameBn: "ই-বণিক বার্তা", nameEn: "E-Bonik Barta", url: "https://epaper.bonikbarta.net", category: "ই-পেপার", language: "বাংলা", color: "#0369a1" },
  { nameBn: "ডেইলি স্টার ই-পেপার", nameEn: "Daily Star ePaper", url: "https://epaper.thedailystar.net", category: "ই-পেপার", language: "English", color: "#1d4ed8" },
];

// Headline sections shown in the শিরোনাম feature, in display order.
export const HEADLINE_SECTIONS = [
  "বাংলাদেশ",
  "আন্তর্জাতিক",
  "খেলাধুলা",
  "বিনোদন",
  "বিজনেস ও বিজ্ঞান",
  "স্বাস্থ্য",
] as const;

const LATEST = "সর্বশেষ";
const TRENDING_BD = "ট্রেন্ডিং-বাংলাদেশ";
const TRENDING_INTL = "ট্রেন্ডিং-আন্তর্জাতিক";

// Headlines stay updated for at most the last 24 hours: anything older
// (or undated, so its age cannot be proven) is never stored or shown.
const HEADLINE_MAX_AGE_MS = 24 * 60 * 60 * 1000;
const within24h = (d: Date | null) =>
  !!d && d.getTime() >= Date.now() - HEADLINE_MAX_AGE_MS;

// Publisher RSS feeds proven reachable during build probes (others are
// bot-blocked). Items are classified into headline sections by article
// URL path and feed category tags.
const FEEDS: { source: string; url: string; limit?: number; defaultSection?: string }[] = [
  { source: "প্রথম আলো", url: "https://www.prothomalo.com/feed", limit: 60 },
  { source: "বিবিসি বাংলা", url: "https://feeds.bbci.co.uk/bengali/rss.xml" },
  { source: "ডেইলি স্টার বাংলা", url: "https://bangla.thedailystar.net/rss.xml" },
  { source: "চ্যানেল আই", url: "https://www.channelionline.com/rss.xml" },
  { source: "এনটিভি", url: "https://www.ntvbd.com/rss.xml" },
  { source: "ডেইলি বাংলাদেশ", url: "https://www.daily-bangladesh.com/rss.xml" },
  { source: "The Daily Star", url: "https://www.thedailystar.net/rss.xml" },
  { source: "The Business Standard", url: "https://www.tbsnews.net/rss.xml", defaultSection: "বিজনেস ও বিজ্ঞান" },
  { source: "Prothom Alo English", url: "https://en.prothomalo.com/feed" },
  // DW Bengali service - Bengali international news.
  { source: "DW বাংলা", url: "https://rss.dw.com/rdf/rss-ben-all", defaultSection: "আন্তর্জাতিক" },
];

// Google News (Bengali, Bangladesh edition) topic feeds, probed live:
// top stories = বাংলাদেশ trending; WORLD topic = আন্তর্জাতিক trending
// in Bengali. Fetched sequentially with a gap to avoid rate limits;
// on failure the previous cache for that group is kept, so trending
// headlines stay available around the clock.
const GOOGLE_FEEDS: { section: string; url: string; limit: number }[] = [
  { section: TRENDING_BD, url: "https://news.google.com/rss?hl=bn&gl=BD&ceid=BD:bn", limit: 10 },
  { section: "বাংলাদেশ", url: "https://news.google.com/rss/headlines/section/topic/NATION?hl=bn&gl=BD&ceid=BD:bn", limit: 15 },
  { section: "আন্তর্জাতিক", url: "https://news.google.com/rss/headlines/section/topic/WORLD?hl=bn&gl=BD&ceid=BD:bn", limit: 15 },
  { section: "খেলাধুলা", url: "https://news.google.com/rss/headlines/section/topic/SPORTS?hl=bn&gl=BD&ceid=BD:bn", limit: 15 },
  { section: "বিনোদন", url: "https://news.google.com/rss/headlines/section/topic/ENTERTAINMENT?hl=bn&gl=BD&ceid=BD:bn", limit: 15 },
  { section: "বিজনেস ও বিজ্ঞান", url: "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=bn&gl=BD&ceid=BD:bn", limit: 10 },
  { section: "বিজনেস ও বিজ্ঞান", url: "https://news.google.com/rss/headlines/section/topic/SCIENCE?hl=bn&gl=BD&ceid=BD:bn", limit: 8 },
  { section: "স্বাস্থ্য", url: "https://news.google.com/rss/headlines/section/topic/HEALTH?hl=bn&gl=BD&ceid=BD:bn", limit: 15 },
];

async function ensureSeed(ctx: Ctx) {
  const db = ctx.db<typeof schema>();
  const flag = await db
    .select()
    .from(schema.settings)
    .where(eq(schema.settings.key, "seeded_v1"))
    .limit(1);
  if (flag.length === 0) {
    const now = new Date();
    await db.insert(schema.newspapers).values(
      SEED.map((p, i) => ({
        nameBn: p.nameBn,
        nameEn: p.nameEn,
        url: p.url,
        category: p.category,
        language: p.language,
        color: p.color,
        featured: p.featured ? 1 : 0,
        hidden: 0,
        sortOrder: i,
        clickCount: 0,
        createdAt: now,
      })),
    );
    await db.insert(schema.settings).values({ key: "seeded_v1", value: "1" });
  }
  // One-time: black nameplates become colorful (user request). Runs once,
  // so later color choices in Management are never overwritten.
  const colorFlag = await db
    .select()
    .from(schema.settings)
    .where(eq(schema.settings.key, "headline_colors_v1"))
    .limit(1);
  if (colorFlag.length === 0) {
    const seedColorByUrl = new Map(SEED.map((p) => [p.url, p.color]));
    const rows = await db.select().from(schema.newspapers);
    for (const row of rows) {
      const next = seedColorByUrl.get(row.url);
      if (next && next !== row.color && /^#(111827|1f2937|0f172a|334155)$/i.test(row.color)) {
        await db
          .update(schema.newspapers)
          .set({ color: next })
          .where(eq(schema.newspapers.id, row.id));
      }
    }
    await db
      .insert(schema.settings)
      .values({ key: "headline_colors_v1", value: "1" });
  }
  // Important links: seed the user's supplied 115-link list once, then
  // Management edits persist and are never overwritten.
  const linksFlag = await db
    .select()
    .from(schema.settings)
    .where(eq(schema.settings.key, "important_links_seeded_v1"))
    .limit(1);
  if (linksFlag.length === 0) {
    const now = new Date();
    await db.insert(schema.importantLinks).values(
      IMPORTANT_LINKS_SEED.map((l, i) => ({
        title: l.title,
        description: l.description,
        category: l.category,
        url: l.url,
        logoFile: l.logoFile,
        hidden: 0,
        sortOrder: i,
        clickCount: 0,
        createdAt: now,
      })),
    );
    await db
      .insert(schema.settings)
      .values({ key: "important_links_seeded_v1", value: "1" });
  }
  // Daily Bangladesh timezone backfill (2026-12-08): its RSS stamps
  // Dhaka wall-clock time as +0000, so stored published_at values ran
  // ~6 hours into the future. Shift existing rows back 6 hours once
  // (clamped to fetched_at); new fetches parse the feed as Asia/Dhaka.
  const tzFlag = await db
    .select()
    .from(schema.settings)
    .where(eq(schema.settings.key, "daily_bangladesh_tz_backfill_v1"))
    .limit(1);
  if (tzFlag.length === 0) {
    await db.run(
      sql`UPDATE headlines SET published_at = min(published_at - 21600000, fetched_at) WHERE source = 'ডেইলি বাংলাদেশ' AND published_at IS NOT NULL`,
    );
    await db
      .insert(schema.settings)
      .values({ key: "daily_bangladesh_tz_backfill_v1", value: "1" });
  }
  // Logo update (2026-12-07): fill the real site logo on seeded links
  // that had none (monogram tile), matched by URL. Only empty logo
  // fields are touched, so Management edits are never overwritten.
  const logosFlag = await db
    .select()
    .from(schema.settings)
    .where(eq(schema.settings.key, "important_links_logos_v2"))
    .limit(1);
  if (logosFlag.length === 0) {
    for (const l of IMPORTANT_LINKS_SEED) {
      if (!l.logoFile) continue;
      await db
        .update(schema.importantLinks)
        .set({ logoFile: l.logoFile })
        .where(
          and(
            eq(schema.importantLinks.url, l.url),
            eq(schema.importantLinks.logoFile, ""),
          ),
        );
    }
    await db
      .insert(schema.settings)
      .values({ key: "important_links_logos_v2", value: "1" });
  }
}

function decodeEntities(s: string): string {
  return s
    .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#0?39;/g, "'")
    .replace(/&apos;/g, "'")
    .replace(/&#(\d+);/g, (_, n: string) => String.fromCodePoint(Number(n)))
    .replace(/<[^>]+>/g, "")
    .trim();
}

// Daily Bangladesh's RSS writes Dhaka wall-clock time but labels it
// +0000 (verified 2026-12-08: at 01:14 Dhaka its newest item read
// "Tue, 08 Dec 2026 00:33:00 +0000"), so parsing it literally stored
// times ~6 hours in the future. For that feed, a zero-offset stamp is
// read as Asia/Dhaka time instead. Other feeds keep their own offset.
const DHAKA_OFFSET_MS = 6 * 60 * 60 * 1000;
function parsePublishedAt(raw: string, feedSource: string): Date | null {
  const text = decodeEntities(raw);
  const d = new Date(text);
  if (Number.isNaN(d.getTime())) return null;
  if (
    feedSource === "ডেইলি বাংলাদেশ" &&
    /(?:\+00:?00|GMT|UTC|Z)\s*$/i.test(text)
  ) {
    return new Date(d.getTime() - DHAKA_OFFSET_MS);
  }
  return d;
}

type ParsedItem = {
  source: string;
  title: string;
  url: string;
  publishedAt: Date | null;
  categories: string[];
};

async function fetchFeed(
  feed: { source: string; url: string; limit?: number },
): Promise<ParsedItem[]> {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 6000);
  try {
    const res = await fetch(feed.url, {
      signal: ctrl.signal,
      headers: { "User-Agent": "Mozilla/5.0 (compatible; OnlinePatrikaApp/1.0)" },
    });
    if (!res.ok) return [];
    const xml = await res.text();
    if (!xml.includes("<item")) return [];
    const items: ParsedItem[] = [];
    const blocks = xml.split(/<item[\s>]/).slice(1, (feed.limit ?? 12) + 1);
    for (const block of blocks) {
      const titleM = block.match(/<title>([\s\S]*?)<\/title>/);
      const linkM = block.match(/<link>([\s\S]*?)<\/link>/);
      const dateM =
        block.match(/<pubDate>([\s\S]*?)<\/pubDate>/) ??
        block.match(/<dc:date>([\s\S]*?)<\/dc:date>/);
      const sourceM = block.match(/<source[^>]*>([\s\S]*?)<\/source>/);
      if (!titleM?.[1] || !linkM?.[1]) continue;
      let title = decodeEntities(titleM[1]);
      const url = decodeEntities(linkM[1]);
      if (!title || !url.startsWith("http")) continue;
      // Google News items carry their real publisher in <source> and
      // repeat it as a " - Publisher" title suffix.
      const source = sourceM?.[1] ? decodeEntities(sourceM[1]) : feed.source;
      if (source && title.endsWith(` - ${source}`)) {
        title = title.slice(0, -(` - ${source}`.length)).trim();
      }
      const categories = [...block.matchAll(/<category[^>]*>([\s\S]*?)<\/category>/g)]
        .map((m) => decodeEntities(m[1] ?? ""))
        .filter(Boolean);
      const publishedAt = dateM?.[1]
        ? parsePublishedAt(dateM[1], feed.source)
        : null;
      items.push({ source, title, url, publishedAt, categories });
    }
    return items;
  } catch {
    return [];
  } finally {
    clearTimeout(timer);
  }
}

// Classify a publisher item into a headline section from its article
// URL path and feed categories. Returns null when unclear (the item
// still appears under সর্বশেষ).
function classify(item: ParsedItem, defaultSection?: string): string | null {
  let path = "";
  try {
    path = new URL(item.url).pathname.toLowerCase();
  } catch {
    path = item.url.toLowerCase();
  }
  const cats = item.categories.join(" ").toLowerCase();
  const has = (...keys: string[]) =>
    keys.some((k) => path.includes(k) || cats.includes(k));
  if (has("/world/", "/international/", "বিশ্ব", "আন্তর্জাতিক")) return "আন্তর্জাতিক";
  if (has("/sports/", "/sport/", "/cricket/", "/football/", "খেলা")) return "খেলাধুলা";
  if (has("/entertainment/", "/art-and-culture/", "বিনোদন")) return "বিনোদন";
  if (
    has(
      "/health", "/medical", "/wellness", "স্বাস্থ্য", "চিকিৎসা",
      "হাসপাতাল", "রোগ",
    )
  )
    return "স্বাস্থ্য";
  if (
    has(
      "/business/", "/economy/", "/economics/", "/technology/",
      "/science/", "/tech/", "অর্থনীতি", "বাণিজ্য", "প্রযুক্তি", "বিজ্ঞান",
    )
  )
    return "বিজনেস ও বিজ্ঞান";
  if (
    has(
      "/bangladesh/", "/national/", "/country/", "/politics/",
      "/district/", "বাংলাদেশ", "জাতীয়", "জেলা", "রাজনীতি",
    )
  )
    return "বাংলাদেশ";
  if (defaultSection === "আন্তর্জাতিক" && item.title.includes("বাংলাদেশ"))
    return "বাংলাদেশ";
  return defaultSection ?? null;
}

// Indian Bengali outlets that Google News (bn) mixes into Bangladesh /
// world rankings; the app's sections and trending stay Bangladesh and
// international focused, so these are left out of those pools.
const EXCLUDED_SOURCES = [
  "abp", "anandabazar", "tv9", "thewall", "news18", "ei samay",
  "jagaran", "indian express", "zee", "bartaman", "aajkaal",
  "sangbad pratidin", "hindustan times", "republic bangla", "vietnam.vn",
];
const isExcludedSource = (source: string) =>
  EXCLUDED_SOURCES.some((k) => source.toLowerCase().includes(k));

const normKey = (i: ParsedItem) =>
  i.title.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();

function dedupe(items: ParsedItem[], cap: number): ParsedItem[] {
  const seen = new Set<string>();
  const out: ParsedItem[] = [];
  for (const i of items) {
    const k = normKey(i);
    if (!k || seen.has(k) || seen.has(i.url)) continue;
    seen.add(k);
    seen.add(i.url);
    out.push(i);
    if (out.length >= cap) break;
  }
  return out;
}

async function refreshHeadlinesInternal(
  ctx: Ctx,
): Promise<{ count: number; fetchedAt: string }> {
  const db = ctx.db<typeof schema>();
  const fetchedAt = new Date();
  await db
    .insert(schema.settings)
    .values({ key: "headlines_attempt_at", value: fetchedAt.toISOString() })
    .onConflictDoUpdate({
      target: schema.settings.key,
      set: { value: fetchedAt.toISOString() },
    });

  const freshCutoff = Date.now() - HEADLINE_MAX_AGE_MS;
  // A published_at in the future (feed clock/offset mistakes) is
  // clamped to fetched_at, so no headline ever shows a future time
  // or jumps above genuinely newer news.
  const fresh = (items: ParsedItem[]) =>
    items
      .map((i) =>
        i.publishedAt && i.publishedAt.getTime() > fetchedAt.getTime()
          ? { ...i, publishedAt: fetchedAt }
          : i,
      )
      .filter((i) => within24h(i.publishedAt));

  // Publisher feeds in parallel; Google News feeds sequentially with a
  // small gap so the topic endpoints do not rate-limit the refresh.
  const publisherResults = await Promise.all(
    FEEDS.map(async (f) => ({ feed: f, items: fresh(await fetchFeed(f)) })),
  );
  const googleBySection = new Map<string, ParsedItem[]>();
  const googleResults = await Promise.all(
    GOOGLE_FEEDS.map(async (gf, i) => {
      // Stagger starts to avoid a rate-limit burst, but run in parallel
      // so the whole refresh finishes in a few seconds on the phone.
      await new Promise((r) => setTimeout(r, i * 350));
      const items = fresh(
        await fetchFeed({ source: "Google News", url: gf.url, limit: gf.limit }),
      ).filter((item) => !isExcludedSource(item.source));
      return { section: gf.section, items };
    }),
  );
  for (const { section, items } of googleResults) {
    const arr = googleBySection.get(section) ?? [];
    arr.push(...items);
    googleBySection.set(section, arr);
  }

  // সর্বশেষ: newest publisher items interleaved across sources.
  const bySource = publisherResults.map(({ items }) =>
    [...items]
      .sort((a, b) => (b.publishedAt?.getTime() ?? 0) - (a.publishedAt?.getTime() ?? 0))
      .slice(0, 12),
  );
  const interleaved: ParsedItem[] = [];
  for (let round = 0; round < 12; round++) {
    for (const arr of bySource) {
      const item = arr[round];
      if (item) interleaved.push(item);
    }
  }
  const groups = new Map<string, ParsedItem[]>();
  groups.set(LATEST, dedupe(interleaved, 60));

  // Five sections: Google News topic ranking first (multi-source,
  // Bengali), then classified publisher items newest-first.
  for (const section of HEADLINE_SECTIONS) {
    const classified: ParsedItem[] = [];
    for (const { feed, items } of publisherResults) {
      for (const item of items) {
        if (classify(item, feed.defaultSection) === section) classified.push(item);
      }
    }
    classified.sort(
      (a, b) => (b.publishedAt?.getTime() ?? 0) - (a.publishedAt?.getTime() ?? 0),
    );
    groups.set(
      section,
      dedupe([...(googleBySection.get(section) ?? []), ...classified], 20),
    );
  }

  // Trending: 10 বাংলাদেশ (Google News top stories, Bengali) and 10
  // আন্তর্জাতিক (top of the Bengali world section), like the daily
  // trending update. Fall back to the section pools when a feed fails.
  const trendingBd = dedupe(
    [
      ...(googleBySection.get(TRENDING_BD) ?? []),
      ...(groups.get("বাংলাদেশ") ?? []),
    ],
    10,
  );
  const trendingIntl = dedupe(groups.get("আন্তর্জাতিক") ?? [], 10);
  groups.set(TRENDING_BD, trendingBd);
  groups.set(TRENDING_INTL, trendingIntl);

  // Replace each group only when fresh items arrived; a failed feed
  // keeps its previous headlines while they are still within 24 hours.
  let total = 0;
  for (const [section, items] of groups) {
    if (items.length === 0) continue;
    await db.delete(schema.headlines).where(eq(schema.headlines.section, section));
    await db.insert(schema.headlines).values(
      items.map((i) => ({
        section,
        source: i.source,
        title: i.title,
        url: i.url,
        publishedAt: i.publishedAt,
        fetchedAt,
      })),
    );
    total += items.length;
  }
  // Prune anything past the 24-hour limit, including groups whose feed
  // failed this round and kept their previous cache.
  await db
    .delete(schema.headlines)
    .where(
      or(
        isNull(schema.headlines.publishedAt),
        lt(schema.headlines.publishedAt, new Date(freshCutoff)),
      ),
    );
  if (total > 0) ctx.invalidateQueries();
  return { count: total, fetchedAt: fetchedAt.toISOString() };
}

const paperOut = z.object({
  id: z.number(),
  nameBn: z.string(),
  nameEn: z.string(),
  url: z.string(),
  category: z.string(),
  language: z.string(),
  color: z.string(),
  featured: z.boolean(),
  hidden: z.boolean(),
  sortOrder: z.number(),
  clickCount: z.number(),
  lastClickedAt: z.string().nullable(),
  isFavorite: z.boolean(),
});

const headlineOut = z.object({
  id: z.number(),
  section: z.string(),
  source: z.string(),
  title: z.string(),
  url: z.string(),
  publishedAt: z.string().nullable(),
});

async function loadHome(ctx: Ctx) {
  await ensureSeed(ctx);
  const db = ctx.db<typeof schema>();
  const loadRows = () =>
    db.select().from(schema.headlines).orderBy(asc(schema.headlines.id)).limit(400);
  let headlineRows = await loadRows();
  // Only headlines from the last 24 hours are ever shown.
  let freshRows = headlineRows.filter((h) => within24h(h.publishedAt));
  const maxFetched = headlineRows.reduce<number>(
    (m, h) => Math.max(m, h.fetchedAt.getTime()),
    0,
  );
  const hasTrending =
    freshRows.some((h) => h.section === TRENDING_BD) &&
    freshRows.some((h) => h.section === TRENDING_INTL);
  const attempt = await db
    .select()
    .from(schema.settings)
    .where(eq(schema.settings.key, "headlines_attempt_at"))
    .limit(1);
  const lastAttempt = attempt[0] ? new Date(attempt[0].value).getTime() : 0;
  // Refresh on open when headlines are over 30 minutes old (or trending
  // is missing), but at most one automatic attempt per 30 minutes.
  // (Previously this only ran when the cache was completely empty, so
  // a stale cache was served as-is and categories looked frozen.)
  const stale = !maxFetched || Date.now() - maxFetched > 30 * 60 * 1000 || !hasTrending;
  if (stale && Date.now() - lastAttempt > 30 * 60 * 1000) {
    await refreshHeadlinesInternal(ctx);
    headlineRows = await loadRows();
    freshRows = headlineRows.filter((h) => within24h(h.publishedAt));
  }
  const papers = await db
    .select()
    .from(schema.newspapers)
    .orderBy(asc(schema.newspapers.sortOrder), asc(schema.newspapers.id));
  const favs = await db.select().from(schema.favorites);
  const favSet = new Set(favs.map((f) => f.newspaperId));
  const linkRows = await db
    .select()
    .from(schema.importantLinks)
    .orderBy(asc(schema.importantLinks.sortOrder), asc(schema.importantLinks.id));
  const fetchedMs = headlineRows.reduce<number>(
    (m, h) => Math.max(m, h.fetchedAt.getTime()),
    0,
  );
  return {
    papers: papers.map((p) => ({
      id: p.id,
      nameBn: p.nameBn,
      nameEn: p.nameEn,
      url: p.url,
      category: p.category,
      language: p.language,
      color: p.color,
      featured: p.featured === 1,
      hidden: p.hidden === 1,
      sortOrder: p.sortOrder,
      clickCount: p.clickCount,
      lastClickedAt: p.lastClickedAt ? p.lastClickedAt.toISOString() : null,
      isFavorite: favSet.has(p.id),
    })),
    headlines: freshRows.map((h) => ({
      id: h.id,
      section: h.section,
      source: h.source,
      title: h.title,
      url: h.url,
      // Never hand the client a future published_at: clamp to the
      // moment the row was fetched.
      publishedAt: h.publishedAt
        ? new Date(
            Math.min(h.publishedAt.getTime(), h.fetchedAt.getTime()),
          ).toISOString()
        : null,
    })),
    headlinesFetchedAt: fetchedMs ? new Date(fetchedMs).toISOString() : null,
    categories: [...CATEGORIES],
    headlineSections: [...HEADLINE_SECTIONS],
    links: linkRows.map((l) => ({
      id: l.id,
      title: l.title,
      description: l.description,
      category: l.category,
      url: l.url,
      logoFile: l.logoFile,
      hidden: l.hidden === 1,
      sortOrder: l.sortOrder,
      clickCount: l.clickCount,
    })),
    linkCategories: [...LINK_CATEGORIES],
  };
}

const linkOut = z.object({
  id: z.number(),
  title: z.string(),
  description: z.string(),
  category: z.string(),
  url: z.string(),
  logoFile: z.string(),
  hidden: z.boolean(),
  sortOrder: z.number(),
  clickCount: z.number(),
});

const homeResponse = z.object({
  papers: z.array(paperOut),
  headlines: z.array(headlineOut),
  headlinesFetchedAt: z.string().nullable(),
  categories: z.array(z.string()),
  headlineSections: z.array(z.string()),
  links: z.array(linkOut),
  linkCategories: z.array(z.string()),
});

const okResponse = z.object({ ok: z.boolean() });

export const Actions = {
  getHome: defineAction({
    description: "Loads all newspapers, favorites and latest headlines for the app home screen.",
    request: z.object({}),
    response: homeResponse,
    async handler(ctx): Promise<z.infer<typeof homeResponse>> {
      return loadHome(ctx);
    },
  }),

  refreshHeadlines: defineAction({
    description: "Fetches the latest headlines from newspaper RSS feeds and updates the cache.",
    request: z.object({}),
    response: z.object({ count: z.number(), fetchedAt: z.string() }),
    async handler(ctx) {
      await ensureSeed(ctx);
      return refreshHeadlinesInternal(ctx);
    },
  }),

  recordClick: defineAction({
    description: "Records that a newspaper logo was clicked, for most-read stats.",
    request: z.object({ id: z.number().int().positive() }),
    response: okResponse,
    async handler(ctx, args): Promise<z.infer<typeof okResponse>> {
      const db = ctx.db<typeof schema>();
      await db
        .update(schema.newspapers)
        .set({
          clickCount: sql`${schema.newspapers.clickCount} + 1`,
          lastClickedAt: new Date(),
        })
        .where(eq(schema.newspapers.id, args.id));
      return { ok: true };
    },
  }),

  toggleFavorite: defineAction({
    description: "Adds or removes a newspaper from favorites.",
    request: z.object({ id: z.number().int().positive() }),
    response: z.object({ isFavorite: z.boolean() }),
    async handler(ctx, args) {
      const db = ctx.db<typeof schema>();
      const existing = await db
        .select()
        .from(schema.favorites)
        .where(eq(schema.favorites.newspaperId, args.id))
        .limit(1);
      if (existing.length > 0) {
        await db
          .delete(schema.favorites)
          .where(eq(schema.favorites.newspaperId, args.id));
        ctx.invalidateQueries();
        return { isFavorite: false };
      }
      await db.insert(schema.favorites).values({ newspaperId: args.id });
      ctx.invalidateQueries();
      return { isFavorite: true };
    },
  }),

  saveNewspaper: defineAction({
    description: "Creates a new newspaper or updates an existing one (management).",
    request: z.object({
      id: z.number().int().positive().nullable(),
      nameBn: z.string().trim().min(1).max(80),
      nameEn: z.string().trim().min(1).max(80),
      url: z.string().trim().min(4).max(300),
      category: z.string().trim().min(1).max(60),
      language: z.string().trim().min(1).max(30),
      color: z.string().trim().regex(/^#[0-9a-fA-F]{6}$/),
      featured: z.boolean(),
    }),
    response: z.object({ id: z.number() }),
    async handler(ctx, args) {
      const db = ctx.db<typeof schema>();
      let url = args.url;
      if (!/^https?:\/\//i.test(url)) url = `https://${url}`;
      const values = {
        nameBn: args.nameBn,
        nameEn: args.nameEn,
        url,
        category: args.category,
        language: args.language,
        color: args.color,
        featured: args.featured ? 1 : 0,
      };
      if (args.id) {
        await db
          .update(schema.newspapers)
          .set(values)
          .where(eq(schema.newspapers.id, args.id));
        ctx.invalidateQueries();
        return { id: args.id };
      }
      const maxRow = await db
        .select({ m: sql<number>`coalesce(max(${schema.newspapers.sortOrder}), -1)` })
        .from(schema.newspapers);
      const nextOrder = (maxRow[0]?.m ?? -1) + 1;
      const inserted = await db
        .insert(schema.newspapers)
        .values({ ...values, hidden: 0, sortOrder: nextOrder, clickCount: 0 })
        .returning({ id: schema.newspapers.id });
      const row = inserted[0];
      if (!row) throw new Error("saveNewspaper: insert returned no rows");
      ctx.invalidateQueries();
      return { id: row.id };
    },
  }),

  deleteNewspaper: defineAction({
    description: "Deletes a newspaper from the directory (management).",
    request: z.object({ id: z.number().int().positive() }),
    response: okResponse,
    async handler(ctx, args): Promise<z.infer<typeof okResponse>> {
      const db = ctx.db<typeof schema>();
      await db
        .delete(schema.favorites)
        .where(eq(schema.favorites.newspaperId, args.id));
      await db
        .delete(schema.newspapers)
        .where(eq(schema.newspapers.id, args.id));
      ctx.invalidateQueries();
      return { ok: true };
    },
  }),

  setHidden: defineAction({
    description: "Shows or hides a newspaper on the public directory (management).",
    request: z.object({
      id: z.number().int().positive(),
      hidden: z.boolean(),
    }),
    response: okResponse,
    async handler(ctx, args): Promise<z.infer<typeof okResponse>> {
      const db = ctx.db<typeof schema>();
      await db
        .update(schema.newspapers)
        .set({ hidden: args.hidden ? 1 : 0 })
        .where(eq(schema.newspapers.id, args.id));
      ctx.invalidateQueries();
      return { ok: true };
    },
  }),

  moveNewspaper: defineAction({
    description: "Moves a newspaper up or down in the display order (management).",
    request: z.object({
      id: z.number().int().positive(),
      direction: z.enum(["up", "down"]),
    }),
    response: okResponse,
    async handler(ctx, args): Promise<z.infer<typeof okResponse>> {
      const db = ctx.db<typeof schema>();
      const rows = await db
        .select()
        .from(schema.newspapers)
        .orderBy(asc(schema.newspapers.sortOrder), asc(schema.newspapers.id));
      const idx = rows.findIndex((r) => r.id === args.id);
      if (idx < 0) return { ok: false };
      const swapIdx = args.direction === "up" ? idx - 1 : idx + 1;
      const current = rows[idx];
      const other = rows[swapIdx];
      if (!current || !other) return { ok: false };
      await db
        .update(schema.newspapers)
        .set({ sortOrder: other.sortOrder })
        .where(eq(schema.newspapers.id, current.id));
      await db
        .update(schema.newspapers)
        .set({ sortOrder: current.sortOrder })
        .where(eq(schema.newspapers.id, other.id));
      ctx.invalidateQueries();
      return { ok: true };
    },
  }),

  restoreDefaults: defineAction({
    description: "Re-adds any missing default newspapers without touching existing entries (management).",
    request: z.object({}),
    response: z.object({ added: z.number() }),
    async handler(ctx) {
      await ensureSeed(ctx);
      const db = ctx.db<typeof schema>();
      const existing = await db.select().from(schema.newspapers);
      const existingUrls = new Set(existing.map((p) => p.url.toLowerCase()));
      const maxOrder = existing.reduce((m, p) => Math.max(m, p.sortOrder), -1);
      const missing = SEED.filter((p) => !existingUrls.has(p.url.toLowerCase()));
      if (missing.length > 0) {
        const now = new Date();
        await db.insert(schema.newspapers).values(
          missing.map((p, i) => ({
            nameBn: p.nameBn,
            nameEn: p.nameEn,
            url: p.url,
            category: p.category,
            language: p.language,
            color: p.color,
            featured: p.featured ? 1 : 0,
            hidden: 0,
            sortOrder: maxOrder + 1 + i,
            clickCount: 0,
            createdAt: now,
          })),
        );
      }
      ctx.invalidateQueries();
      return { added: missing.length };
    },
  }),

  clearClickStats: defineAction({
    description: "Resets all newspaper click counters to zero (management).",
    request: z.object({}),
    response: okResponse,
    async handler(ctx): Promise<z.infer<typeof okResponse>> {
      const db = ctx.db<typeof schema>();
      await db
        .update(schema.newspapers)
        .set({ clickCount: 0, lastClickedAt: null });
      ctx.invalidateQueries();
      return { ok: true };
    },
  }),

  recordLinkClick: defineAction({
    description: "Records that an important link logo was clicked, for stats.",
    request: z.object({ id: z.number().int().positive() }),
    response: okResponse,
    async handler(ctx, args): Promise<z.infer<typeof okResponse>> {
      const db = ctx.db<typeof schema>();
      await db
        .update(schema.importantLinks)
        .set({ clickCount: sql`${schema.importantLinks.clickCount} + 1` })
        .where(eq(schema.importantLinks.id, args.id));
      return { ok: true };
    },
  }),

  saveImportantLink: defineAction({
    description: "Creates a new important link or updates an existing one (management).",
    request: z.object({
      id: z.number().int().positive().nullable(),
      title: z.string().trim().min(1).max(120),
      description: z.string().trim().max(300),
      category: z.string().trim().min(1).max(60),
      url: z.string().trim().min(4).max(500),
      logoFile: z.string().trim().max(120),
    }),
    response: z.object({ id: z.number() }),
    async handler(ctx, args) {
      const db = ctx.db<typeof schema>();
      let url = args.url;
      if (!/^https?:\/\//i.test(url)) url = `https://${url}`;
      const values = {
        title: args.title,
        description: args.description,
        category: args.category,
        url,
        logoFile: args.logoFile,
      };
      if (args.id) {
        await db
          .update(schema.importantLinks)
          .set(values)
          .where(eq(schema.importantLinks.id, args.id));
        ctx.invalidateQueries();
        return { id: args.id };
      }
      const maxRow = await db
        .select({ m: sql<number>`coalesce(max(${schema.importantLinks.sortOrder}), -1)` })
        .from(schema.importantLinks);
      const nextOrder = (maxRow[0]?.m ?? -1) + 1;
      const inserted = await db
        .insert(schema.importantLinks)
        .values({ ...values, hidden: 0, sortOrder: nextOrder, clickCount: 0 })
        .returning({ id: schema.importantLinks.id });
      const row = inserted[0];
      if (!row) throw new Error("saveImportantLink: insert returned no rows");
      ctx.invalidateQueries();
      return { id: row.id };
    },
  }),

  deleteImportantLink: defineAction({
    description: "Deletes an important link (management).",
    request: z.object({ id: z.number().int().positive() }),
    response: okResponse,
    async handler(ctx, args): Promise<z.infer<typeof okResponse>> {
      const db = ctx.db<typeof schema>();
      await db
        .delete(schema.importantLinks)
        .where(eq(schema.importantLinks.id, args.id));
      ctx.invalidateQueries();
      return { ok: true };
    },
  }),

  setLinkHidden: defineAction({
    description: "Shows or hides an important link in the app (management).",
    request: z.object({
      id: z.number().int().positive(),
      hidden: z.boolean(),
    }),
    response: okResponse,
    async handler(ctx, args): Promise<z.infer<typeof okResponse>> {
      const db = ctx.db<typeof schema>();
      await db
        .update(schema.importantLinks)
        .set({ hidden: args.hidden ? 1 : 0 })
        .where(eq(schema.importantLinks.id, args.id));
      ctx.invalidateQueries();
      return { ok: true };
    },
  }),

  moveImportantLink: defineAction({
    description: "Moves an important link up or down in the display order (management).",
    request: z.object({
      id: z.number().int().positive(),
      direction: z.enum(["up", "down"]),
    }),
    response: okResponse,
    async handler(ctx, args): Promise<z.infer<typeof okResponse>> {
      const db = ctx.db<typeof schema>();
      const rows = await db
        .select()
        .from(schema.importantLinks)
        .orderBy(asc(schema.importantLinks.sortOrder), asc(schema.importantLinks.id));
      const idx = rows.findIndex((r) => r.id === args.id);
      if (idx < 0) return { ok: false };
      const swapIdx = args.direction === "up" ? idx - 1 : idx + 1;
      const current = rows[idx];
      const other = rows[swapIdx];
      if (!current || !other) return { ok: false };
      await db
        .update(schema.importantLinks)
        .set({ sortOrder: other.sortOrder })
        .where(eq(schema.importantLinks.id, current.id));
      await db
        .update(schema.importantLinks)
        .set({ sortOrder: current.sortOrder })
        .where(eq(schema.importantLinks.id, other.id));
      ctx.invalidateQueries();
      return { ok: true };
    },
  }),
} satisfies ActionsModule;
