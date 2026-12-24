/* 破曉突擊的離線快取。每次建置會換 CACHE 名稱，舊快取在啟用時清掉——
   只清 strike- 開頭的：同一個網域上還有別的遊戲，別人的離線快取不能動。
   CORE：一定要有才算裝好；EXTRA：先順手抓（手臂、步槍、手槍），少一個也照樣裝好。
   其他槍的模型：用到時由 fetch 收進快取；遊戲載完後會傳 {t:'warm', list} 過來，把還缺的補齊（多半直接從瀏覽器快取拿）。 */
const CACHE = 'strike-20261224101802';
const CORE = ['./', 'index.html', 'three.module.min.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png'];
const VER = {"arms": "155f207f", "ashotgun_fp": "d8873841", "ashotgun_tp": "efc39fff", "assault_fp": "6ce53534", "assault_tp": "f3027e6a", "bullpup_fp": "6dd45565", "bullpup_tp": "9a74c30e", "carbine_fp": "2c6372a8", "carbine_tp": "9d889596", "csmg_fp": "b81fd3ac", "csmg_tp": "ce196319", "deagle_fp": "997dd151", "deagle_tp": "40edf816", "dmr_fp": "17fe9451", "dmr_tp": "367ed1cd", "lmg_fp": "82f0b68e", "lmg_tp": "ad845f63", "pistol_fp": "5ec6f3a8", "pistol_tp": "b0ec1119", "rifle_fp": "a94381a7", "rifle_tp": "de1ccc65", "shotgun_fp": "74d65d19", "shotgun_tp": "ee8cf05a", "smg_fp": "92139c84", "smg_tp": "1c738fcf", "sniper_fp": "6b90fa30", "sniper_tp": "3f64f709"}, gun = (k) => `assets/guns/${k}.glb?v=${VER[k]}`;   // 內容雜湊：沒改過的模型跨版本沿用，不重新下載
const SND = {"heavy": "bbf6c15b", "rifle": "3eef17cb", "shotgun": "2494ce60"}, snd = Object.keys(SND).map((k) => `assets/snd/${k}.mp3?v=${SND[k]}`);   // 槍聲錄音
const ENV = {"brick": "9ad17f93", "concrete": "c06b223a", "floor": "6fed45c0", "paint": "b187b60b", "wood": "33357627"}, env = Object.keys(ENV).map((k) => `assets/env/${k}.webp?v=${ENV[k]}`);   // 場景材質
const EXTRA = ['arms', 'rifle_fp', 'pistol_fp', 'rifle_tp', 'pistol_tp'].map(gun).concat(snd, env);
const addAny = (c, list) => Promise.all(list.map((u) => c.match(u).then((hit) => hit || caches.match(u).then((old) => (old ? c.put(u, old) : c.add(u)))).catch(() => null)));   // 一個失敗不影響其他
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE).then(() => addAny(c, EXTRA))).then(() => self.skipWaiting())); });
self.addEventListener('message', (e) => { if (e.data && e.data.t === 'warm' && Array.isArray(e.data.list)) e.waitUntil(caches.open(CACHE).then((c) => addAny(c, e.data.list.filter((u) => /^assets\/guns\/\w+\.glb\?v=\w+$/.test(u))))); });
self.addEventListener('activate', (e) => {
  // 先把舊快取裡「這一版還在用」的模型搬過來，再刪舊快取
  const keep = Object.keys(VER).map(gun).concat(snd, env);
  e.waitUntil(caches.open(CACHE).then((c) => Promise.all(keep.map((u) => c.match(u).then((hit) => hit || caches.match(u).then((old) => old && c.put(u, old))).catch(() => null))))
    .then(() => caches.keys()).then((ks) => Promise.all(ks.filter((k) => k !== CACHE && k.startsWith('strike-')).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request; if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.searchParams.has('ping')) return;   // 開場敲伺服器用的，要真的連網、也不要存
  const font = url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com';
  if (url.origin !== location.origin && !font) return;
  // 頁面本身：先連網拿新版，連不上才用快取
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then((r) => { const cp = r.clone(); caches.open(CACHE).then((c) => c.put('index.html', cp)); return r; }).catch(() => caches.match('index.html')));
    return;
  }
  // 槍的模型：快取名稱每次建置都換，快取裡有就是這一版的，不必再到背景抓一次
  const model = /\.(glb|mp3|webp)$/.test(url.pathname);
  e.respondWith(caches.match(req).then((hit) => {
    if (hit && model) return hit;
    const net = fetch(req).then((r) => { if (r && (r.ok || r.type === 'opaque')) { const cp = r.clone(); caches.open(CACHE).then((c) => c.put(req, cp)); } return r; }).catch(() => hit);
    return hit || net;
  }));
});
