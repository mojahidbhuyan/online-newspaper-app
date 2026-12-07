import { integer, sqliteTable, text } from "drizzle-orm/sqlite-core";

export const newspapers = sqliteTable("newspapers", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  nameBn: text("name_bn").notNull(),
  nameEn: text("name_en").notNull(),
  url: text("url").notNull(),
  category: text("category").notNull(),
  language: text("language").notNull().default("বাংলা"),
  color: text("color").notNull().default("#7c3aed"),
  featured: integer("featured").notNull().default(0),
  hidden: integer("hidden").notNull().default(0),
  sortOrder: integer("sort_order").notNull().default(0),
  clickCount: integer("click_count").notNull().default(0),
  lastClickedAt: integer("last_clicked_at", { mode: "timestamp_ms" }),
  createdAt: integer("created_at", { mode: "timestamp_ms" })
    .notNull()
    .$defaultFn(() => new Date()),
});

export const favorites = sqliteTable("favorites", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  newspaperId: integer("newspaper_id").notNull().unique(),
  createdAt: integer("created_at", { mode: "timestamp_ms" })
    .notNull()
    .$defaultFn(() => new Date()),
});

export const headlines = sqliteTable("headlines", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  // Placement group: সর্বশেষ, one of the five headline sections
  // (বাংলাদেশ / আন্তর্জাতিক / খেলাধুলা / বিনোদন / বিজনেস ও বিজ্ঞান),
  // or ট্রেন্ডিং-বাংলাদেশ / ট্রেন্ডিং-আন্তর্জাতিক.
  section: text("section").notNull().default("সর্বশেষ"),
  source: text("source").notNull(),
  title: text("title").notNull(),
  url: text("url").notNull(),
  publishedAt: integer("published_at", { mode: "timestamp_ms" }),
  fetchedAt: integer("fetched_at", { mode: "timestamp_ms" }).notNull(),
});

// Important links (গুরুত্বপূর্ণ লিংক): Bangladeshi official / useful
// websites with their logos, seeded once from the user's supplied list
// and then fully editable in Management. logo_file names a logo image
// bundled in the client assets (empty = gradient monogram tile).
export const importantLinks = sqliteTable("important_links", {
  id: integer("id").primaryKey({ autoIncrement: true }),
  title: text("title").notNull(),
  description: text("description").notNull().default(""),
  category: text("category").notNull(),
  url: text("url").notNull(),
  logoFile: text("logo_file").notNull().default(""),
  hidden: integer("hidden").notNull().default(0),
  sortOrder: integer("sort_order").notNull().default(0),
  clickCount: integer("click_count").notNull().default(0),
  createdAt: integer("created_at", { mode: "timestamp_ms" })
    .notNull()
    .$defaultFn(() => new Date()),
});

export const settings = sqliteTable("settings", {
  key: text("key").primaryKey(),
  value: text("value").notNull(),
});
