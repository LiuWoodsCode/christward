const SHELL = "scripture-shell-v37";
const shellFiles = ["/", "/api/catalog", "/static/style.css", "/static/app.js", "/static/verse.js", "/static/listen.js", "/static/reading-time.js", "/static/calendar.js", "/static/profile.js", "/static/offline.js", "/api/topics", "/api/audio/voices",
  "/static/manifest.webmanifest", "/static/icon-192.png", "/static/icon-512.png",
  "/static/screenshots/desktop-dashboard.png", "/static/screenshots/mobile-reader.png", "/static/screenshots/mobile-guides.png"];

self.addEventListener("install", event => {
  event.waitUntil((async () => {
    const cache = await caches.open(SHELL);
    await cache.addAll(shellFiles.map(file => new Request(file, { cache: "reload" })));
    if (new URL(self.location.href).searchParams.has("refresh")) await self.skipWaiting();
  })());
});

self.addEventListener("activate", event => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names.filter(name => name.startsWith("scripture-shell-") && name !== SHELL)
      .map(name => caches.delete(name)));
    await self.clients.claim();
  })());
});

self.addEventListener("fetch", event => {
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || url.origin !== self.location.origin) return;
  if (shellFiles.includes(url.pathname)) {
    event.respondWith(fetch(event.request).catch(async () => {
      const cache = await caches.open(SHELL);
      return (await cache.match(url.pathname)) || Response.error();
    }));
  }
});
