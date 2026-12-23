/* ===== 58-pickups：地圖上的武器點——矮木箱架子上放一把槍，走過去撿（主武器格空著自動撿、有槍就按「撿起」交換）
   架上的槍就是 DROPS 裡的一筆（d.pt 指回武器點），所以撿、換、機器人撿、記分全部用 58-drops 原本那一套。
   位置在 MAPS[id].guns：[x, z, 角度]。兩隊走過去差不多遠、不在包點和出生區裡（test/pickup.py 會檢查）；前兩個是中路爭奪點。
   規則（PT_RULES）：
     對戰、段位賽、2 對 2：每回合最多一把特殊槍，放在兩個爭奪點其中之一；手槍局不放；有人還留著上回合撿到的那把，這回合就不再放。
     死鬥、搶點、狂暴、練習：每個點都有槍，隨機；拿走 25 秒後再出現。練槍場：你旁邊放一把。
     軍備競賽、好友對戰、教學：沒有。
   新增一把地圖槍：WEAPONS 裡寫 pickup: true，再加進下面 PT_MATCH／PT_POOL 就好。 */
const PT_MATCH = ['lmg'];                                   // 對戰的爭奪點從這裡挑一把
const PT_POOL = [['lmg', 3], ['sniper', 2], ['shotgun', 1.5], ['rifle', 1], ['assault', 1], ['bullpup', 1], ['dmr', 1], ['carbine', 1], ['smg', 0.8], ['deagle', 0.7]];   // 其他模式：[槍, 權重]
const PT = { list: [], respawn: 25, last: -1 };
const ptMat = new THREE.MeshLambertMaterial({ vertexColors: true });
// 光圈＋光柱：光柱照「視線和柱面的夾角」淡掉（正對的地方最亮、兩側邊緣是 0），往上也慢慢淡到 0——看起來是一團柔光，不是玻璃筒
const ptGlowMat = new THREE.ShaderMaterial({ transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, uniforms: { uK: { value: 1 } },
  vertexShader: 'attribute float aH; attribute float aR; varying float vH; varying float vR; varying vec3 vN; varying vec3 vV; void main() { vH = aH; vR = aR; vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalMatrix * normal; vV = -mv.xyz; gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'uniform float uK; varying float vH; varying float vR; varying vec3 vN; varying vec3 vV; void main() { float a; if (vR < 1.5) { float r = 1.0 - abs(vR * 2.0 - 1.0); a = 0.17 * r * r; } else { float f = abs(dot(normalize(vN.xz), normalize(vV.xz))); float h = 1.0 - vH; a = 0.045 * pow(f, 2.5) * h * h; } gl_FragColor = vec4(vec3(1.0, 0.74, 0.34) * a * uK, 1.0); }' });
let _ptGeo = null, _ptGlow = null;
function ptGeos() {
  if (_ptGeo) return;
  const O = '#5b5c3c', D = '#3f402b', S = '#2b2d30', parts = [partBox(1.12, 0.2, 0.4, 0, 0.13, 0, O)];
  for (const z of [-0.205, 0.205]) for (const x of [-0.42, 0, 0.42]) parts.push(partBox(0.07, 0.22, 0.02, x, 0.13, z, D));      // 木箱的直條
  for (const x of [-0.4, 0.4]) parts.push(partBox(0.1, 0.05, 0.44, x, 0.025, 0, D));                                              // 墊木
  for (const x of [-0.26, 0.3]) { parts.push(partBox(0.035, 0.03, 0.3, x, 0.245, 0, S)); for (const s of [-1, 1]) parts.push(partBox(0.03, 0.13, 0.02, x, 0.3, s * 0.055, S, s * 0.35)); }   // 兩個 V 形槍架
  for (const s of [-1, 1]) parts.push(partBox(0.02, 0.05, 0.14, s * 0.57, 0.17, 0, S));                                             // 提把
  _ptGeo = mergeParts(parts);
  // 光：地上一圈（aR 0→1 從內到外，兩邊都淡掉）＋光柱（aR 固定 2、aH 0→1 往上）
  const P = [], N = [], H = [], R = [], n = 48, put = (r, y, a, h, k) => { P.push(Math.cos(a) * r, y, Math.sin(a) * r); N.push(Math.cos(a), 0, Math.sin(a)); H.push(h); R.push(k); };
  for (let i = 0; i < n; i++) {
    const a = i / n * 6.2832, b = (i + 1) / n * 6.2832;
    for (const [r0, y0, h0, k0, r1, y1, h1, k1] of [[0.66, 0.03, 0, 0, 0.98, 0.03, 0, 1], [0.7, 0.03, 0, 2, 0.62, 1.25, 1, 2]]) {
      put(r0, y0, a, h0, k0); put(r1, y1, a, h1, k1); put(r1, y1, b, h1, k1); put(r0, y0, a, h0, k0); put(r1, y1, b, h1, k1); put(r0, y0, b, h0, k0);
    }
  }
  const F = (a, k) => new THREE.Float32BufferAttribute(a, k); _ptGlow = new THREE.BufferGeometry();
  _ptGlow.setAttribute('position', F(P, 3)); _ptGlow.setAttribute('normal', F(N, 3)); _ptGlow.setAttribute('aH', F(H, 1)); _ptGlow.setAttribute('aR', F(R, 1));
}
function clearPoints() {
  for (const p of PT.list) {
    if (p.drop) { const d = p.drop; d.pt = null; p.drop = null; removeDrop(d); }
    scene.remove(p.mesh); scene.remove(p.glow); p.glow.material.dispose();
  }
  PT.list.length = 0;
  for (const b of bots) b.wantPt = null;
}
function addPoint(x, z, yaw, ids, respawn) {
  ptGeos();
  const n = nearestNode(x, z), y = n && Math.hypot(n.x - x, n.z - z) < 2.5 ? n.y || 0 : 0;
  const mesh = new THREE.Mesh(_ptGeo, ptMat), glow = new THREE.Mesh(_ptGlow, ptGlowMat.clone());
  mesh.position.set(x, y, z); mesh.rotation.y = yaw || 0; glow.position.set(x, y, z); scene.add(mesh); scene.add(glow);
  const p = { x, y, z, yaw: yaw || 0, mesh, glow, ids, respawn, t: 0, drop: null, ph: PT.list.length * 1.7 };
  PT.list.push(p); fillPoint(p); return p;
}
const ptPick = (pool) => { let r = Math.random() * pool.reduce((a, q) => a + q[1], 0); for (const q of pool) if ((r -= q[1]) <= 0) return q[0]; return pool[0][0]; };
function fillPoint(p) {
  const def = WEAPONS[ptPick(p.ids)], g = dropGeo(def); if (!g.boundingBox) g.computeBoundingBox();
  const mesh = new THREE.Mesh(g, GA_DROP_MAT[def.id] ? gaDropMat(def.id) : DROP_MAT.clone());
  mesh.position.set(p.x, p.y + 0.27 + (g.boundingBox.max.y - g.boundingBox.min.y) / 2, p.z); mesh.rotation.set(0, p.yaw + Math.PI / 2, 0); scene.add(mesh);
  const d = { def, ammo: def.mag, reserve: def.reserve, pos: new V3(p.x, p.y, p.z), mesh, t: 0, pt: p };
  DROPS.push(d); p.drop = d; p.t = 0;
  gaNeedTP(def.id); gaNeed(def.id);   // 場上有這把：先把第一人稱模型載好，撿起來才不會看到替代品
}
function pointTaken(d) { const p = d.pt; if (p && p.drop === d) { p.drop = null; p.t = p.respawn; } }
// 有沒有人還留著地圖槍（上回合撿到、活下來的）
const ptHeld = () => (INV.primary && INV.primary.def.pickup && player.alive) || bots.some((b) => b.active && b.alive && b.primary && b.primary.pickup);
function setupPoints(kind) {
  clearPoints();
  const spots = MAP.guns || []; if (game.tune.noPoints) return;
  if (kind === 'match') {
    if (ROUND.num === 1 || ROUND.num === ROUND.half + 1 || ptHeld() || spots.length < 2) return;
    const i = PT.last < 0 ? (Math.random() < 0.5 ? 0 : 1) : Math.random() < 0.65 ? 1 - PT.last : PT.last; PT.last = i;   // 比較常換邊
    const s = spots[i]; addPoint(s[0], s[1], s[2], PT_MATCH.map((k) => [k, 1]), Infinity);
  } else if (kind === 'range') {
    const R = MODE.rg, rx = Math.cos(R.face), rz = -Math.sin(R.face), fx = -Math.sin(R.face), fz = -Math.cos(R.face);
    for (const [r, f] of [[1.6, 0.6], [-1.6, 0.6], [0, -1.8]]) {   // 右邊、左邊、後面：哪邊站得下放哪邊
      const x = R.at[0] + rx * r + fx * f, z = R.at[1] + rz * r + fz * f;
      if (!segFree(BOXES, R.at[0], 1, R.at[1], x, 1, z)) continue;
      addPoint(x, z, R.face, PT_MATCH.map((k) => [k, 1]), 5); break;
    }
  } else if (kind === 'practice' || kind === 'dm' || kind === 'koth' || kind === 'rage') {
    if (game.sub === 'arms') return;
    spots.forEach((s, i) => addPoint(s[0], s[1], s[2], kind === 'practice' && i === 0 ? PT_MATCH.map((k) => [k, 1]) : PT_POOL, PT.respawn));
  }
}
function updatePoints(dt) {
  for (const p of PT.list) {
    if (!p.drop && p.t < Infinity && (p.t -= dt) <= 0) { fillPoint(p); if (Math.hypot(p.x - player.body.pos.x, p.z - player.body.pos.z) < 25) sfx('ping', 0.35); }
    const s = 0.5 + 0.5 * Math.sin(game.t * 1.6 + p.ph);   // 慢慢一亮一暗
    p.glow.material.uniforms.uK.value = p.drop ? 0.65 + 0.7 * s : 0.12; p.glow.visible = !!p.drop || p.t < Infinity;
    if (p.drop) { const m = p.drop.mesh.material; if (GA_DROP_MAT[p.drop.def.id]) m.color.setScalar(1.5 + 0.5 * s); else m.color.setScalar(1.9 + 0.6 * s); }
  }
}
// 雷達：架上有槍的點畫一個金色菱形（toXY 把世界座標換成雷達座標）
function radarPoints(c, toXY) {
  for (const p of PT.list) {
    if (!p.drop) continue; const [x, y] = toXY(p.x, p.z);
    c.fillStyle = p.drop.def.pickup ? '#ffd23a' : '#c9b98a'; c.strokeStyle = 'rgba(20,16,8,.85)'; c.lineWidth = 1.5;
    c.beginPath(); c.moveTo(x, y - 7); c.lineTo(x + 6, y); c.lineTo(x, y + 7); c.lineTo(x - 6, y); c.closePath(); c.fill(); c.stroke();
  }
}
// ---------- 機器人要不要去拿 ----------
// 對戰：每隊最多派一個人（離得最近、繞路最少的）：不帶炸彈、沒有特別任務、不是狙擊手、也不是「守點穩」的
//   攻方：只有集合強攻、慢打、分兩路這種會先集合的打法才去，繞路最多 24 公尺；守方：從包點出去中路再回來，最多繞 60 公尺（44 的時候，黃昏鐵道的守方有七成回合沒人去，槍等於送給攻方），18 秒內沒拿到就回去守
function assignPointRunners() {
  for (const b of bots) b.wantPt = null;
  const p = PT.list[0]; if (!p || !p.drop) return;
  for (const team of ['A', 'B']) {
    const atk = team === ROUND.atk; let best = null, bd = atk ? 24 : 60;
    for (const b of bots) {
      if (!b.active || !b.alive || b.team !== team || isCarrier(b) || b.role || (b.primary && (b.primary.scope || b.primary.long)) || hasTrait(b, 'anchor')) continue;
      const g = objectiveGoal(b), q = b.phys.pos;
      const extra = Math.hypot(p.x - q.x, p.z - q.z) + Math.hypot(g.x - p.x, g.z - p.z) - Math.hypot(g.x - q.x, g.z - q.z);
      if (extra < bd) { bd = extra; best = b; }
    }
    if (best && Math.random() < 0.85) best.wantPt = p;
  }
}
function pointGoalFor(b) {
  const p = b.wantPt; if (!p) return null;
  const P = ROUND.plan;
  if (!p.drop || b.state === 'combat' || isCarrier(b) || BOMB.state === 'planted' || ROUND.liveT > (b.team === ROUND.atk ? 28 : 18) || (b.team === ROUND.atk && P && P.exec) || (b.team !== ROUND.atk && ROUND.defCall && game.t - ROUND.defCall.t < 20)) { b.wantPt = null; return null; }
  return { tag: 'gunpt', x: p.x, z: p.z, y: p.y, kind: 'move' };
}
// 死鬥、練習、搶點：剛好經過附近（12 公尺內）才順手去拿
function wanderPoint(b, maxD = 12) {
  if (!PT.list.length || (b.primary && b.primary.pickup) || game.sub === 'arms') return null;
  for (const p of PT.list) if (p.drop && p.drop.def !== b.primary && Math.hypot(p.x - b.phys.pos.x, p.z - b.phys.pos.z) < maxD && !bots.some((o) => o !== b && o.alive && o.wantPt === p)) return p;
  return null;
}
// 槍掉到地上的聲音：照地面材質，重的槍低沉一點
function dropSfx(pos, surf, vol, heavy) {
  if (window.__sfxLog) window.__sfxLog.push('gundrop:' + (IMPACT_KIND[surf] || 'stone'));
  if (!AC || !S.sound) return;
  const sp = spatial(pos); if (sp.d > 25) return;
  impactSfx(pos, surf, vol * 0.9);   // 地面那一半：石頭、木頭、鐵皮、碎石
  const v = vol * Math.min(1, sp.vol * 1.5), at = Math.min(sp.delay, 0.12), pn = sp.pan, f = heavy ? 0.72 : 1;
  noise(0.05, 1500 * f, 3, 0.4 * v, 'bandpass', at, pn); noise(0.03, 3400 * f, 6, 0.22 * v, 'bandpass', at + 0.03, pn);   // 槍身那一半：金屬、塑膠零件碰撞
  if (heavy) noise(0.12, 190, 0.9, 0.5 * v, 'lowpass', at, pn);
}
