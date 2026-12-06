const CACHE = "lyles-tracker-v4";
const STATIC_FILES = ["./manifest.json", "./icon-180.png", "./icon-192.png", "./icon-512.png"];
self.addEventListener("install", event => { self.skipWaiting(); event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(STATIC_FILES))); });
self.addEventListener("activate", event => { event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key !== CACHE).map(key => caches.delete(key)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", event => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.mode === "navigate" || url.pathname.endsWith("/index.html") || url.pathname.endsWith("/data.json")) {
    event.respondWith(fetch(request, {cache:"no-store"}).then(response => { const copy=response.clone(); caches.open(CACHE).then(cache=>cache.put(request,copy)); return response; }).catch(()=>caches.match(request)));
    return;
  }
  event.respondWith(caches.match(request).then(cached => cached || fetch(request).then(response => { const copy=response.clone(); caches.open(CACHE).then(cache=>cache.put(request,copy)); return response; })));
});
