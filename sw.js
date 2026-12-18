/* 破曉突擊的離線快取。每次建置會換 CACHE 名稱，舊快取在啟用時清掉。 */
const CACHE = 'strike-20261218081910';
const SHELL = ['./', 'index.html', 'three.module.min.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png',
  'assets/guns/rifle_fp.glb', 'assets/guns/rifle_tp.glb', 'assets/guns/carbine_fp.glb', 'assets/guns/carbine_tp.glb', 'assets/guns/sniper_fp.glb', 'assets/guns/sniper_tp.glb', 'assets/guns/smg_fp.glb', 'assets/guns/smg_tp.glb', 'assets/guns/shotgun_fp.glb', 'assets/guns/shotgun_tp.glb', 'assets/guns/arms.glb', 'assets/guns/pistol_fp.glb', 'assets/guns/pistol_tp.glb', 'assets/guns/deagle_fp.glb', 'assets/guns/deagle_tp.glb'];   // 烘焙的槍模型：離線也要有
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request; if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const font = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';
  if (url.origin !== location.origin && !font) return;
  // 頁面本身：先連網拿新版，連不上才用快取；其它檔案：先用快取、背景更新
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then((r) => { const cp = r.clone(); caches.open(CACHE).then((c) => c.put('index.html', cp)); return r; }).catch(() => caches.match('index.html')));
    return;
  }
  e.respondWith(caches.match(req).then((hit) => {
    const net = fetch(req).then((r) => { if (r && (r.ok || r.type === 'opaque')) { const cp = r.clone(); caches.open(CACHE).then((c) => c.put(req, cp)); } return r; }).catch(() => hit);
    return hit || net;
  }));
});
