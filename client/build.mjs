// Client bundle for the space.
//
// Bundling is owned by the SDK so every space produces an identical
// production-mode React bundle. See @hatch/space-sdk/build for the
// canonical Bun.build() configuration (entrypoint, outdir, NODE_ENV
// define, asset naming, tailwind plugin).

import { cp, rm } from "node:fs/promises";
import { buildClient } from "@hatch/space-sdk/build";

await buildClient();

// PWA files must sit beside index.html so the manifest scope and the
// service worker scope cover the app itself. The existing logo artwork
// is copied unchanged from client/public.
await cp("./client/public", "./client/dist", { recursive: true });
// The linked manifest is emitted under assets/, so keep its icon files
// beside it with stable names as well as at the app root.
for (const icon of ["pwa-icon.svg", "pwa-icon-192.png", "pwa-icon-512.png"]) {
  await cp(`./client/public/${icon}`, `./client/dist/assets/${icon}`);
}
// Bun emits the linked manifest under assets/ with paths relative to that
// folder; the unbundled copy at the dist root would resolve outside the app.
await rm("./client/dist/manifest.webmanifest", { force: true });
