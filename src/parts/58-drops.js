/* ===== 58-drops：地上的槍——陣亡掉槍、自己丟槍、撿槍；武器點架上的槍也是這裡的一筆（d.pt，見 58-pickups）
   對戰：每回合開始清掉；其他模式 20 秒後消失。地上最多 14 把（多了先清最舊的）。
   撿：走到槍旁邊，那一格是空的就自動撿；已經有了按「撿起」換（手上那把丟在原地）。 */
const DROPS = [];
const DROP_MAT = new THREE.MeshLambertMaterial({ color: '#d8d2c6', vertexColors: true });   // 槍的幾何帶自己的顏色（深色）；材質顏色調到大於 1，掉在地上才看得到
const _dropGeo = {};
function dropGeo(def) {
  if (_dropGeo[def.id]) return _dropGeo[def.id];
  const src = BOT_GUNS[def.id] || (def.slot === 'secondary' ? BOT_GUNS.pistol : BOT_GUNS.rifle);
  const g = src.geo.clone(); g.computeBoundingBox(); const c = new V3(); g.boundingBox.getCenter(c);
  g.translate(-c.x, -c.y, -c.z);
  return (_dropGeo[def.id] = g);
}
function spawnDrop(def, ammo, reserve, x, y, z, from) {   // from：從哪裡掉下來 {y 高度, vx, vz}（只影響動畫；位置一開始就是落點）
  if (game.tune.noDrops) return null;   // 平衡實驗用
  if (!def || def === WEAPONS.pistol) return null;     // 基本手槍不掉（地上太亂）
  for (let k = 0; DROPS.length >= 14 && k < DROPS.length;) { if (DROPS[k].pt) k++; else removeDrop(DROPS[k]); }   // 武器點的槍不算在內
  // 掉在高處就放到最近的地面路點（機器人才拿得到）；不要卡進牆
  const n = nearestNode(x, z, y); if (n && Math.hypot(n.x - x, n.z - z) > 2.5) { x = n.x; z = n.z; y = n.y; }
  const mesh = new THREE.Mesh(dropGeo(def), DROP_MAT); mesh.material = mesh.material.clone(); mesh.material.color.setRGB(2.6, 2.5, 2.4);
  if (GA_DROP_MAT[def.id]) { mesh.material.dispose(); mesh.material = gaDropMat(def.id); }   // 烘焙的槍（79-gunasset）
  mesh.position.set(x, (y || 0) + 0.06, z); mesh.rotation.set(0, Math.random() * Math.PI * 2, Math.PI / 2);
  scene.add(mesh); if (typeof gaNeedTP === 'function') gaNeedTP(def.id);
  const d = { def, ammo, reserve, pos: new V3(x, y || 0, z), mesh, t: 0 };
  // 掉下來：從手的高度落下、彈一兩下、轉平，最後停在地上
  const f = from || { y: 0.95, vx: rand(-0.5, 0.5), vz: rand(-0.5, 0.5) };
  d.fall = { h: f.y, v: f.vy || 0.4, ox: -(f.vx || 0) * 0.45, oz: -(f.vz || 0) * 0.45, t: 0, n: 0, yaw: mesh.rotation.y, tilt: rand(-0.9, 0.9), spin: rand(-2.5, 2.5) };
  d.surf = MAT_OF[surfaceAt({ x, y: (y || 0) + 0.05, z })] || 'concrete'; dropPose(d);
  DROPS.push(d); return d;
}
// 掉落動畫的這一格姿勢：高度、水平還差多少、側傾
function dropPose(d) {
  const f = d.fall, m = d.mesh; if (!f) return;
  const k = Math.max(0, 1 - f.t / 0.5);   // 半秒內滑到落點
  m.position.set(d.pos.x + f.ox * k, d.pos.y + 0.06 + Math.max(0, f.h), d.pos.z + f.oz * k);
  m.rotation.set(f.tilt * Math.min(1, f.h * 1.6), f.yaw + f.spin * k * k * 0.5, Math.PI / 2 + f.tilt * 0.8 * Math.min(1, f.h * 1.6));
}
function dropFall(d, dt) {
  const f = d.fall; f.t += dt; f.v -= 9.8 * dt; f.h += f.v * dt;
  if (f.h <= 0) {
    f.h = 0; const hit = -f.v;
    if (hit > 0.5) dropSfx(d.pos, d.surf, clamp(hit / 4.5, 0.12, 1) * (d.def.speed < 0.9 ? 1 : 0.75), d.def.speed < 0.9);
    if (++f.n >= 3 || hit < 0.9) f.v = 0; else f.v = hit * 0.3;
    if (f.v === 0 && f.t > 0.5) { dropPose(d); d.fall = null; return; }
  }
  dropPose(d);
}
function removeDrop(d) { const i = DROPS.indexOf(d); if (i >= 0) DROPS.splice(i, 1); scene.remove(d.mesh); d.mesh.material.dispose(); if (d.pt) pointTaken(d); }
function clearDrops() { clearPoints(); while (DROPS.length) removeDrop(DROPS[0]); }
function nearDrop(pos, maxD = 1.3, filter = null) {
  let best = null, bd = maxD;
  for (const d of DROPS) {
    if (Math.abs(pos.y - d.pos.y) > 1.3 || (filter && !filter(d))) continue;
    const k = Math.hypot(pos.x - d.pos.x, pos.z - d.pos.z); if (k < bd) { bd = k; best = d; }
  }
  return best;
}
// 陣亡：掉主武器（沒有就掉重手槍）
function dropGunsOf(u) {
  const p = u.body.pos;
  if (u === player) {
    stashCur();
    const it = INV.primary || (INV.secondary && INV.secondary.def !== WEAPONS.pistol ? INV.secondary : null);
    if (it) { spawnDrop(it.def, it.ammo, it.reserve, p.x, p.y, p.z); if (game.mode === 'match') INV[it.def.slot] = it.def.slot === 'secondary' ? newItem(WEAPONS.pistol) : null; }
  } else {
    const def = u.primary || u.secondary; if (!def) return;
    spawnDrop(def, def.mag, def.reserve, p.x + rand(-0.3, 0.3), p.y, p.z + rand(-0.3, 0.3));
    if (game.mode === 'match') { if (u.primary) u.primary = null; else u.secondary = null; }
  }
}
// 你丟掉手上的槍（基本手槍不能丟）
function playerDropGun() {
  if (!player.alive || W.isNade || INV.cur === 'nade') return false;
  const slot = INV.cur, it = INV[slot]; if (!it || it.def === WEAPONS.pistol) { hudTip('基本手槍不能丟', 1); return false; }
  stashCur();
  const p = player.body.pos, fx = -Math.sin(player.yaw), fz = -Math.cos(player.yaw);
  spawnDrop(it.def, it.ammo, it.reserve, p.x + fx * 1.4, p.y, p.z + fz * 1.4, { y: 1.05, vx: fx * 2.4, vz: fz * 2.4, vy: 0.9 });
  INV[slot] = slot === 'secondary' ? newItem(WEAPONS.pistol) : null;
  INV.cur = '__'; equip(slot === 'secondary' ? 'secondary' : bestSlot(), true);
  sfx('clink', 0.6); hudTip(`丟下${it.def.short}`, 0.8);
  return true;
}
// 你丟下炸彈（給隊友撿）
function playerDropBomb() {
  if (!INV.bomb || !isCarrier(player)) return false;
  dropBomb(player); hudTip('丟下炸彈', 1); return true;
}
// 撿槍：那一格空的直接拿；有了就交換（手上那把丟在原地）
function takeDrop(u, d) {
  if (u === player) {
    stashCur();
    const slot = d.def.slot, old = INV[slot];
    if (old && old.def !== WEAPONS.pistol) spawnDrop(old.def, old.ammo, old.reserve, d.pos.x + (d.pt ? Math.sin(player.yaw) * 0.8 : 0), d.pos.y, d.pos.z + (d.pt ? Math.cos(player.yaw) * 0.8 : 0));   // 武器點：舊槍掉在架子旁邊
    INV[slot] = { def: d.def, ammo: d.ammo, reserve: d.reserve };
    removeDrop(d); INV.cur = '__'; equip(slot, true); W.pickT = PICK_T; W.deployT = Math.max(W.deployT, PICK_T); sfx('magin', 0.7); hudTip(`撿起${d.def.short}`, 0.9);
  } else {
    const old = d.def.slot === 'primary' ? u.primary : null;
    if (d.def.slot === 'primary') u.primary = d.def; else u.secondary = d.def;
    if (old && old !== d.def && d.pt && game.mode !== 'rage') spawnDrop(old, old.mag, old.reserve, d.pos.x + rand(-0.8, 0.8), d.pos.y, d.pos.z + rand(-0.8, 0.8));
    u.wantPt = null;
    removeDrop(d); botArm(u);
  }
}
// 現在可以撿的：空格自動撿；換槍要按鍵（回傳給 useAction）
function pickableDrop() {
  if (!player.alive || !DROPS.length) return null;
  return nearDrop(player.body.pos, 1.3, (d) => !(INV[d.def.slot] && INV[d.def.slot].def === d.def));
}
function updateDrops(dt) {
  if (!DROPS.length) return;
  const life = game.mode === 'match' ? Infinity : 20;
  for (let i = DROPS.length - 1; i >= 0; i--) {
    const d = DROPS[i]; d.t += dt; if (d.pt) continue;   // 架上的槍：不會消失、亮度由武器點控制
    if (d.fall) dropFall(d, dt);
    d.mesh.material.color.setScalar((GA_DROP_MAT[d.def.id] ? 2.0 : 2.4) * (0.9 + 0.25 * Math.max(0, Math.sin(game.t * 4 + i))));   // 微微閃一下，比較好找（以前這行把調亮的倍率蓋掉，地上的槍幾乎是黑的）
    if (d.t > life) removeDrop(d);
  }
  // 空格自動撿（主武器格空著、或只有基本手槍時撿到更好的手槍）
  if (player.alive) {
    const d = nearDrop(player.body.pos, 1.1, (x) => x.def.slot === 'primary' ? !INV.primary : INV.secondary && INV.secondary.def === WEAPONS.pistol);
    if (d) takeDrop(player, d);
  }
  // 機器人：沒有主武器、腳邊有槍就撿
  for (const b of bots) {
    if (!b.active || !b.alive || b.dummy || b.remote || (b.primary && !b.wantPt)) continue;
    const d = nearDrop(b.phys.pos, 1.2, (x) => x.def.slot === 'primary' && (!b.primary || x.pt === b.wantPt)); if (d) takeDrop(b, d);
  }
}
// 機器人去撿槍的目標：沒有主武器、12 公尺內有槍、沒在交戰
function dropGoalFor(b) {
  if (b.primary || b.state === 'combat' || !DROPS.length) return null;
  const d = nearDrop(b.phys.pos, 12, (x) => x.def.slot === 'primary');
  return d ? { tag: 'gun', x: d.pos.x, z: d.pos.z, y: d.pos.y } : null;
}
