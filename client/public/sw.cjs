const CACHE_PREFIX = "online-newspaper-pwa-";
const CACHE_NAME = `${CACHE_PREFIX}v1`;
const APP_SHELL = [
  "./pwa-icon.svg",
  "./pwa-icon-192.png",
  "./pwa-icon-512.png",
  "./apple-touch-icon.png",
  "./assets/pwa-icon.svg",
  "./assets/pwa-icon-192.png",
  "./assets/pwa-icon-512.png",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE_NAME)
      .then((cache) =>
        Promise.allSettled(APP_SHELL.map((url) => cache.add(url))),
      )
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((key) => key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME)
            .map((key) => caches.delete(key)),
        ),
      )
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("message", (event) => {
  if (event.data?.type === "SKIP_WAITING") {
    void self.skipWaiting();
  }
});

async function cacheResponse(request, response) {
  if (!response.ok || response.type === "opaque") return;
  const cache = await caches.open(CACHE_NAME);
  await cache.put(request, response.clone());
}

async function networkFirst(event) {
  try {
    const response = await fetch(event.request);
    event.waitUntil(cacheResponse(event.request, response));
    return response;
  } catch {
    const cached = await caches.match(event.request, { ignoreSearch: true });
    if (cached) return cached;
    if (event.request.mode === "navigate") {
      const shell = await caches.match("./", { ignoreSearch: true });
      if (shell) return shell;
    }
    throw new Error("Offline and no cached response is available.");
  }
}

async function staleWhileRevalidate(event) {
  const cached = await caches.match(event.request);
  const network = fetch(event.request)
    .then(async (response) => {
      await cacheResponse(event.request, response);
      return response;
    })
    .catch(() => undefined);

  if (cached) {
    event.waitUntil(network);
    return cached;
  }

  const response = await network;
  if (response) return response;
  throw new Error("Offline and no cached response is available.");
}

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET" || request.headers.has("range")) return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  // Live newspaper data and management actions always come from the server.
  if (url.pathname.endsWith("/actions") || url.pathname.includes("/actions/")) {
    return;
  }

  if (request.mode === "navigate") {
    event.respondWith(networkFirst(event));
    return;
  }

  if (url.pathname.includes("/assets/")) {
    event.respondWith(staleWhileRevalidate(event));
    return;
  }

  event.respondWith(networkFirst(event));
});
