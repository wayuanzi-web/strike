/* 破曉突擊的離線快取。每次建置會換 CACHE 名稱，舊快取在啟用時清掉。
   CORE：一定要有才算裝好；EXTRA：先順手抓（手臂、步槍、手槍），少一個也照樣裝好。
   其他槍的模型：用到時由 fetch 收進快取；遊戲載完後會傳 {t:'warm', list} 過來，把還缺的補齊（多半直接從瀏覽器快取拿）。 */
const CACHE = 'strike-20261223160124';
const CORE = ['./', 'index.html', 'three.module.min.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png'];
const VER = {"arms": "155f207f", "assault_fp": "7674e72e", "assault_tp": "f3027e6a", "bullpup_fp": "385ad0c7", "bullpup_tp": "9a74c30e", "carbine_fp": "2d0e0c41", "carbine_tp": "9d889596", "deagle_fp": "7368654d", "deagle_tp": "40edf816", "dmr_fp": "6a895ce7", "dmr_tp": "367ed1cd", "lmg_fp": "1e5dab25", "lmg_tp": "ad845f63", "pistol_fp": "8fa71668", "pistol_tp": "b0ec1119", "rifle_fp": "a1a411dd", "rifle_tp": "de1ccc65", "shotgun_fp": "5dbe32e3", "shotgun_tp": "ee8cf05a", "smg_fp": "89f52d44", "smg_tp": "1c738fcf", "sniper_fp": "2bceae5d", "sniper_tp": "3f64f709"}, gun = (k) => `assets/guns/${k}.glb?v=${VER[k]}`;   // 內容雜湊：沒改過的模型跨版本沿用，不重新下載
const EXTRA = ['arms', 'rifle_fp', 'pistol_fp', 'rifle_tp', 'pistol_tp'].map(gun);
const addAny = (c, list) => Promise.all(list.map((u) => c.match(u).then((hit) => hit || caches.match(u).then((old) => (old ? c.put(u, old) : c.add(u)))).catch(() => null)));   // 一個失敗不影響其他
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE).then(() => addAny(c, EXTRA))).then(() => self.skipWaiting())); });
self.addEventListener('message', (e) => { if (e.data && e.data.t === 'warm' && Array.isArray(e.data.list)) e.waitUntil(caches.open(CACHE).then((c) => addAny(c, e.data.list.filter((u) => /^assets\/guns\/\w+\.glb\?v=\w+$/.test(u))))); });
self.addEventListener('activate', (e) => {
  // 先把舊快取裡「這一版還在用」的模型搬過來，再刪舊快取
  const keep = Object.keys(VER).map(gun);
  e.waitUntil(caches.open(CACHE).then((c) => Promise.all(keep.map((u) => c.match(u).then((hit) => hit || caches.match(u).then((old) => old && c.put(u, old))).catch(() => null))))
    .then(() => caches.keys()).then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request; if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const font = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';
  if (url.origin !== location.origin && !font) return;
  // 頁面本身：先連網拿新版，連不上才用快取
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then((r) => { const cp = r.clone(); caches.open(CACHE).then((c) => c.put('index.html', cp)); return r; }).catch(() => caches.match('index.html')));
    return;
  }
  // 槍的模型：快取名稱每次建置都換，快取裡有就是這一版的，不必再到背景抓一次
  const model = url.pathname.endsWith('.glb');
  e.respondWith(caches.match(req).then((hit) => {
    if (hit && model) return hit;
    const net = fetch(req).then((r) => { if (r && (r.ok || r.type === 'opaque')) { const cp = r.clone(); caches.open(CACHE).then((c) => c.put(req, cp)); } return r; }).catch(() => hit);
    return hit || net;
  }));
});
