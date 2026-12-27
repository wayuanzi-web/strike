

const CACHE = 'strike-20261227133930';
const CORE = ['./', 'index.html', 'three.module.min.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png'];
const VER = {"arms": "155f207f", "ashotgun_fp": "d8873841", "ashotgun_tp": "efc39fff", "assault_fp": "6ce53534", "assault_tp": "f3027e6a", "bullpup_fp": "6dd45565", "bullpup_tp": "9a74c30e", "carbine_fp": "2c6372a8", "carbine_tp": "9d889596", "csmg_fp": "b81fd3ac", "csmg_tp": "ce196319", "dmr_fp": "17fe9451", "dmr_tp": "367ed1cd", "hpistol_fp": "cc53ab95", "hpistol_tp": "669ad727", "lmg_fp": "82f0b68e", "lmg_tp": "ad845f63", "pistol_fp": "5ec6f3a8", "pistol_tp": "b0ec1119", "rifle_fp": "a94381a7", "rifle_tp": "de1ccc65", "shotgun_fp": "74d65d19", "shotgun_tp": "ee8cf05a", "smg_fp": "92139c84", "smg_tp": "1c738fcf", "sniper_fp": "6b90fa30", "sniper_tp": "3f64f709"}, gun = (k) => `assets/guns/${k}.glb?v=${VER[k]}`;    
const SND = {"heavy": "bbf6c15b", "hpistol": "29c5c7ed", "pistol": "7d1f5d08", "rifle": "3eef17cb", "shotgun": "2494ce60", "smg": "67b4aafd", "sniper": "f7b1c444"}, snd = Object.keys(SND).map((k) => `assets/snd/${k}.mp3?v=${SND[k]}`);    
const MUS = {"menu": "b1dc60ab", "sting": "5e0f4fd9"}, mus = Object.keys(MUS).map((k) => `assets/snd/music/${k}.mp3?v=${MUS[k]}`);    
const ENV = {"brick": "9ad17f93", "concrete": "c06b223a", "floor": "6fed45c0", "paint": "b187b60b", "wood": "33357627"}, env = Object.keys(ENV).map((k) => `assets/env/${k}.webp?v=${ENV[k]}`);    
const UI = {"icons": "bdbca3b3", "maps": "49dc0720"}, ui = Object.keys(UI).map((k) => `assets/ui/${k}.webp?v=${UI[k]}`);    
const FONT = {"num600": "be8748fb", "num800": "6c288439", "title900": "7e41b42c"}, font = Object.keys(FONT).map((k) => `assets/fonts/${k}.woff2?v=${FONT[k]}`);    
const PEOPLE = 'assets/people/people.json?v=6d20acbd';    
const LANGF = 'assets/lang/en.json?v=b00d2d42';    
const EXTRA = ['arms', 'rifle_fp', 'pistol_fp', 'rifle_tp', 'pistol_tp'].map(gun).concat(PEOPLE, LANGF, font, snd, env, ui);
const addAny = (c, list) => Promise.all(list.map((u) => c.match(u).then((hit) => hit || caches.match(u).then((old) => (old ? c.put(u, old) : c.add(u)))).catch(() => null)));    
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE).then(() => addAny(c, EXTRA))).then(() => self.skipWaiting())); });
self.addEventListener('message', (e) => { if (e.data && e.data.t === 'warm' && Array.isArray(e.data.list)) e.waitUntil(caches.open(CACHE).then((c) => addAny(c, e.data.list.filter((u) => /^assets\/guns\/\w+\.glb\?v=\w+$/.test(u))))); });
self.addEventListener('activate', (e) => {
   
  const keep = Object.keys(VER).map(gun).concat(PEOPLE, LANGF, font, snd, env, ui, mus);
  e.waitUntil(caches.open(CACHE).then((c) => Promise.all(keep.map((u) => c.match(u).then((hit) => hit || caches.match(u).then((old) => old && c.put(u, old))).catch(() => null))))
    .then(() => caches.keys()).then((ks) => Promise.all(ks.filter((k) => k !== CACHE && k.startsWith('strike-')).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request; if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.searchParams.has('ping')) return;    
  if (url.origin !== location.origin) return;
   
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then((r) => { const cp = r.clone(); caches.open(CACHE).then((c) => c.put('index.html', cp)); return r; }).catch(() => caches.match('index.html')));
    return;
  }
   
  const model = /\.(glb|mp3|webp|woff2)$|\/(people|en)\.json$/.test(url.pathname);
  e.respondWith(caches.match(req).then((hit) => {
    if (hit && model) return hit;
    const net = fetch(req).then((r) => { if (r && (r.ok || r.type === 'opaque')) { const cp = r.clone(); caches.open(CACHE).then((c) => c.put(req, cp)); } return r; }).catch(() => hit);
    return hit || net;
  }));
});
