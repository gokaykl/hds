// Hadis Ansiklopedisi — internetsiz çalışma
const VER = "__VER__";
const CORE = "hds-core-" + VER;
const FILES = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "apple-touch-icon.png",
  "data/cats.json", "data/index.json", "data/search.json", "fonts/arabic.ttf"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CORE).then(c => Promise.all(FILES.map(f => c.add(f).catch(() => null)))).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith("hds-core-") && k !== CORE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  const isHadith = url.pathname.includes("/data/h/");
  e.respondWith(caches.match(req, { ignoreSearch: true }).then(hit => {
    const net = fetch(req).then(res => {
      if (res.ok) {
        const copy = res.clone();
        caches.open(isHadith ? "hds-data" : CORE).then(c => c.put(req, copy));
      }
      return res;
    });
    if (hit) { if (!isHadith) net.catch(() => null); return hit; }
    return net.catch(() => caches.match("index.html"));
  }));
});
