/* ===== 55-weapon：五把槍＋三種投擲物——瞬間命中的射線、部位倍率、護甲、後座力花紋、散佈、換彈、換槍、手上的槍
   數值參考 CS 的同類武器（名稱、外型都是原創），手機上把跑步散佈減半、自動開火改成點放。
   bot：機器人用這把槍時的射速、連發數、準度倍數（越小越準）、喜歡的交戰距離。 */
const WEAPONS = {
  pistol: { id: 'pistol', vm: 'pistol', slot: 'secondary', name: '隼式手槍', short: '手槍', price: 0, reward: 300,
    dmg: 34, rate: 0.15, semi: true, mag: 12, reserve: 36, reload: 2.2, deploy: 0.45, range: 120, armorPen: 0.5, falloff: 0.86,
    base: 0.45, move: 2.2, air: 6, land: 1.0, bloomAdd: 0.9, bloomMax: 3.6, crouch: 0.85, ads: 0.8, adsFov: 62, recoilK: 0.55, speed: 1.04,
    kick: 2.6, vkick: 13, snd: { rate: 1.3, vol: 0.62 }, bot: { rate: 0.32, burst: [1, 3], err: 1.15, pause: [0.25, 0.5], pref: [4, 18] } },
  smg: { id: 'smg', vm: 'smg', slot: 'primary', name: '蜂式衝鋒槍', short: '衝鋒槍', price: 1250, reward: 600,
    dmg: 27, rate: 0.075, mag: 30, reserve: 120, reload: 2.25, deploy: 0.5, range: 120, armorPen: 0.6, falloff: 0.84,
    base: 0.4, move: 2.0, air: 6, land: 1.2, bloomAdd: 0.32, bloomMax: 3.5, crouch: 0.8, ads: 0.7, adsFov: 58, recoilK: 0.62, speed: 1.04,
    kick: 1.8, vkick: 7, snd: { rate: 1.16, vol: 0.72 }, bot: { rate: 0.085, burst: [4, 8], err: 1.2, pause: [0.35, 0.7], pref: [3, 15] } },
  shotgun: { id: 'shotgun', vm: 'shotgun', slot: 'primary', name: '犀式霰彈槍', short: '霰彈槍', price: 1100, reward: 900,
    dmg: 21, pellets: 9, pelletSpread: 3.6, rate: 0.88, mag: 7, reserve: 28, reload: 2.9, deploy: 0.6, range: 60, armorPen: 0.8, falloff: 0.55,
    base: 0, move: 1.5, air: 5, land: 1.0, bloomAdd: 0, bloomMax: 0, crouch: 0.9, ads: 1, adsFov: 66, recoilK: 1.6, speed: 0.98,
    kick: 4.5, vkick: 30, snd: { rate: 0.78, vol: 1.0 }, bot: { rate: 0.95, burst: [1, 1], err: 1.0, pause: [0.05, 0.2], pref: [2, 9] } },
  rifle: { id: 'rifle', vm: 'rifle', slot: 'primary', name: '曙七步槍', short: '步槍', price: 2900, reward: 300,
    dmg: 36, rate: 0.1, mag: 30, reserve: 90, reload: 2.45, deploy: 0.6, range: 160, armorPen: 0.775, falloff: 0.98,
    base: 0.25, move: 5.0, air: 7.0, land: 1.5, bloomAdd: 0.45, bloomMax: 4.0, crouch: 0.75, ads: 0.4, adsFov: 48, recoilK: 1, speed: 1,
    kick: 2.2, vkick: 10.5, snd: { rate: 1, vol: 0.9 }, bot: { rate: 0.11, burst: null, err: 1, pause: null, pref: [6, 40] } },
  sniper: { id: 'sniper', vm: 'sniper', slot: 'primary', name: '鷲式狙擊槍', short: '狙擊槍', price: 4750, reward: 100,
    dmg: 115, rate: 1.45, mag: 5, reserve: 20, reload: 3.6, deploy: 0.8, range: 200, armorPen: 0.97, falloff: 0.99,
    base: 6.5, scopedBase: 0.05, scope: true, move: 8, air: 12, land: 3, bloomAdd: 0, bloomMax: 0, crouch: 0.8, ads: 1, adsFov: 20, recoilK: 2.2, speed: 0.86,
    kick: 5, vkick: 40, snd: { rate: 0.68, vol: 1.15 }, bot: { rate: 1.5, burst: [1, 1], err: 0.35, pause: [1.0, 1.6], pref: [14, 80] } },
  // 第二把步槍：射速快、傷害低、比較準、後座小（像 CS 的 M4，守方愛用）
  carbine: { id: 'carbine', vm: 'carbine', slot: 'primary', name: '嵐式卡賓槍', short: '卡賓槍', price: 2700, reward: 300,
    dmg: 31, rate: 0.088, mag: 25, reserve: 75, reload: 2.2, deploy: 0.55, range: 160, armorPen: 0.7, falloff: 0.97,
    base: 0.2, move: 4.2, air: 7, land: 1.4, bloomAdd: 0.36, bloomMax: 3.4, crouch: 0.75, ads: 0.4, adsFov: 50, recoilK: 0.8, speed: 1.02,
    kick: 1.8, vkick: 9, snd: { rate: 1.14, vol: 0.82 }, bot: { rate: 0.095, burst: null, err: 0.92, pause: null, pref: [6, 36] } },
  // 突擊步槍：攻方愛用——一發比曙七痛（很遠也能戴頭盔爆頭一發倒）、射速慢、往上跳得兇、跑起來更不準
  assault: { id: 'assault', vm: 'assault', slot: 'primary', name: '虎賁突擊步槍', short: '突擊步槍', price: 2700, reward: 300,
    dmg: 40, rate: 0.12, mag: 30, reserve: 90, reload: 2.6, deploy: 0.65, range: 160, armorPen: 0.8, falloff: 0.985,
    base: 0.32, move: 6.4, air: 8.5, land: 1.8, bloomAdd: 0.6, bloomMax: 4.8, crouch: 0.75, ads: 0.45, adsFov: 52, recoilK: 1.32, speed: 0.98,
    kick: 2.9, vkick: 13.5, snd: { rate: 0.9, vol: 0.98 }, bot: { rate: 0.122, burst: null, err: 1, pause: null, pref: [6, 40] } },
  // 無托步槍：守方愛用——第一發最準、邊走邊打也穩、舉槍開鏡都快、小；彈匣在握把後面，換彈慢；遠了傷害掉得快
  bullpup: { id: 'bullpup', vm: 'bullpup', slot: 'primary', name: '玄武無托步槍', short: '無托步槍', price: 3000, reward: 300,
    dmg: 34, rate: 0.092, mag: 30, reserve: 90, reload: 2.85, deploy: 0.42, range: 160, armorPen: 0.73, falloff: 0.962,
    base: 0.16, move: 3.3, air: 6.5, land: 1.3, bloomAdd: 0.46, bloomMax: 3.9, crouch: 0.75, ads: 0.36, adsFov: 44, adsRate: 9, recoilK: 0.92, speed: 1,
    kick: 1.9, vkick: 9.5, snd: { rate: 1.07, vol: 0.86 }, bot: { rate: 0.103, burst: null, err: 0.95, pause: null, pref: [5, 32] } },
  // 射手步槍：半自動、固定射速上限；身體兩發倒（沒護甲）、戴頭盔爆頭再遠都一發；開鏡站定極準，腰射和跑動很散
  // scopedBase：開鏡後的基本散佈（跟狙擊槍一樣隨開鏡收進去）；槍上的瞄具直接看出去（2.8 倍視野），不蓋狙擊鏡畫面；long：機器人拿它站著打、守長線
  dmr: { id: 'dmr', vm: 'dmr', slot: 'primary', name: '朱雀精確射手步槍', short: '射手步槍', price: 3900, reward: 300,
    dmg: 62, rate: 0.26, semi: true, mag: 15, reserve: 45, reload: 2.7, deploy: 0.75, range: 200, armorPen: 0.78, falloff: 0.99,
    base: 3.0, scopedBase: 0.12, long: true, move: 9, air: 11, land: 2.6, bloomAdd: 1.1, bloomMax: 3.0, crouch: 0.75, ads: 0.42, adsFov: 27, adsRate: 5.5, recoilK: 1.5, speed: 0.93,
    kick: 3.4, vkick: 20, snd: { rate: 0.8, vol: 1.05 }, bot: { rate: 0.35, burst: [1, 3], err: 0.65, pause: [0.45, 0.8], pref: [12, 60] } },
  // 輕機槍（地圖撿的，不能買）：100 發彈鏈、走得慢、舉得慢；連射一陣子後座會穩下來，蹲著（架腳架）穩很多
  // pickup：只在地圖的武器點出現；belt：彈鏈供彈（換彈是開蓋、換彈箱、鋪彈鏈、關蓋）；settle：[第幾發開始穩, 第幾發穩定, 穩定後的後座倍率]
  lmg: { id: 'lmg', vm: 'lmg', slot: 'primary', name: '磐式輕機槍', short: '輕機槍', price: 5200, reward: 300, pickup: true, belt: true,
    dmg: 33, rate: 0.08, mag: 100, reserve: 200, reload: 5.5, deploy: 1.15, range: 160, armorPen: 0.75, falloff: 0.975,
    base: 1.5, move: 7.0, air: 10, land: 2.2, bloomAdd: 0.3, bloomMax: 3.4, crouch: 0.5, ads: 0.3, adsFov: 44, adsRate: 3.6, recoilK: 1.05, settle: [9, 22, 0.5], crouchRecoil: 0.45, autoBurst: 12, speed: 0.8,
    kick: 1.7, vkick: 7.5, snd: { rate: 0.88, vol: 0.98 }, reloadSfx: [[0.08, 'magout', 0.8], [0.24, 'magout', 1], [0.56, 'magin', 1], [0.7, 'clink', 0.5], [0.76, 'clink', 0.6], [0.9, 'magin', 0.9]],
    bot: { rate: 0.09, burst: [7, 13], err: 1.6, pause: [0.5, 0.95], pref: [8, 38], suppress: true } },
  // 重手槍：一發很痛、爆頭戴頭盔也一發倒，射速慢、跳得兇
  deagle: { id: 'deagle', vm: 'deagle', slot: 'secondary', name: '雷式重手槍', short: '重手槍', price: 700, reward: 300,
    dmg: 63, rate: 0.3, semi: true, mag: 7, reserve: 35, reload: 2.2, deploy: 0.55, range: 140, armorPen: 0.93, falloff: 0.81,
    base: 0.35, move: 3.2, air: 8, land: 1.4, bloomAdd: 2.2, bloomMax: 5, crouch: 0.8, ads: 0.7, adsFov: 60, recoilK: 0.9, speed: 1.0,
    kick: 4.2, vkick: 22, snd: { rate: 0.82, vol: 1.0 }, bot: { rate: 0.5, burst: [1, 2], err: 1.0, pause: [0.35, 0.6], pref: [5, 25] } },
};
// 投擲物（price 價錢、max 最多帶幾個）
const NADES = {
  he: { id: 'he', vm: 'he', name: '手榴彈', short: '手榴彈', price: 300, max: 1, reward: 300 },
  flash: { id: 'flash', vm: 'flash', name: '閃光彈', short: '閃光彈', price: 200, max: 2 },
  smoke: { id: 'smoke', vm: 'smoke', name: '煙霧彈', short: '煙霧彈', price: 300, max: 1 },
  molotov: { id: 'molotov', vm: 'molotov', name: '燃燒彈', short: '燃燒彈', price: 500, max: 1, reward: 300 },
};
const NADE_ORDER = ['he', 'flash', 'smoke', 'molotov'];
const RIFLE = WEAPONS.rifle;
let WP = WEAPONS.rifle;      // 手上這把

// 傷害：部位倍率 × 距離衰減；有防彈衣時身體打折、有頭盔時頭打折（腳沒有護甲）
function weaponDamage(w, part, dist, vest, helmet) {
  let d = w.dmg * PART_MUL[part] * Math.pow(w.falloff, dist / 12.7);
  if (part === 'head') { if (helmet) d *= w.armorPen * 0.94; }
  else if (part === 'body' && vest) d *= w.armorPen;
  return d;
}
// 護甲耐久：每件 100 點，擋掉的傷害扣在護甲上，扣完就沒有保護（頭盔跟著沒了）
const ARMOR_WEAR = 1;
const armorOf = (u) => (u === player ? INV : u);
function wearArmor(u, absorbed) {
  const A = armorOf(u); if (!(absorbed > 0)) return;
  if (A.armor == null) A.armor = 100;
  A.armor = Math.max(0, A.armor - absorbed * ARMOR_WEAR);
  if (A.armor <= 0) { A.vest = false; A.helmet = false; }
}
function giveArmor(u, helmet) { const A = armorOf(u); A.vest = true; if (helmet) A.helmet = true; A.armor = 100; }
// 子彈打到人：算傷害（含護甲），並扣護甲耐久
const _debC2 = new THREE.Color();
function hitDamage(w, part, dist, u) {
  const A = armorOf(u), vest = u === player ? INV.vest : A.vest !== false, helm = u === player ? INV.helmet : A.helmet !== false;
  const raw = weaponDamage(w, part, dist, false, false), d = weaponDamage(w, part, dist, vest, helm);
  if (d < raw) wearArmor(u, raw - d);
  return d;
}

// ---------- 你的裝備：主武器、手槍、投擲物、防彈衣、頭盔、拆彈器、炸彈 ----------
const INV = { primary: null, secondary: null, cur: 'secondary', last: 'primary', he: 0, flash: 0, smoke: 0, molotov: 0, nade: 'he', vest: false, helmet: false, armor: 0, kit: false, bomb: false };
function newItem(def) { return { def, ammo: def.mag, reserve: def.reserve }; }
function stashCur() { const it = INV.cur !== 'nade' && INV[INV.cur]; if (it) { it.ammo = W.ammo; it.reserve = W.reserve; } }
function equip(slot, quiet) {
  if (slot === 'nade') { if (!INV[INV.nade]) { const n = NADE_ORDER.find((k) => INV[k] > 0); if (!n) return false; INV.nade = n; } }
  else if (!INV[slot]) return false;
  stashCur();
  if (INV.cur !== slot && INV.cur !== 'nade') INV.last = INV.cur;
  INV.cur = slot; W.reloadT = 0; W.throwT = 0; W.inspectT = 0; player.ads = false; INPUT.adsQueued = false;
  if (slot === 'nade') { WP = WEAPONS.pistol; setViewmodel(INV.nade); W.deployT = 0.35; W.isNade = true; }
  else { const it = INV[slot]; WP = it.def; W.ammo = it.ammo; W.reserve = it.reserve; setViewmodel(WP.vm); W.deployT = WP.deploy; W.isNade = false; }
  W.bloom = 0; W.idx = 0; W.rp = W.ry = 0; W.cd = Math.max(W.cd, 0);
  if (!quiet) sfx('magin', 0.5);
  return true;
}
// 換槍鍵：主武器 ↔ 手槍（拿著投擲物時回到上一把槍）
function swapWeapon() {
  if (INV.cur === 'nade') { equip(INV[INV.last] ? INV.last : INV.primary ? 'primary' : 'secondary'); return; }
  const to = INV.cur === 'primary' ? 'secondary' : 'primary';
  if (!equip(to)) hudTip(to === 'primary' ? '沒有主武器' : '沒有手槍', 1);
}
// 投擲物鍵：拿出投擲物；已經拿著就換下一種
function cycleNade() {
  const have = NADE_ORDER.filter((k) => INV[k] > 0);
  if (!have.length) { hudTip('沒有投擲物', 1); return; }
  if (INV.cur === 'nade') { const i = have.indexOf(INV.nade); INV.nade = have[(i + 1) % have.length]; setViewmodel(INV.nade); W.deployT = 0.25; return; }
  if (!INV[INV.nade]) INV.nade = have[0];
  equip('nade');
}
function giveWeapon(def, switchTo = true) {
  stashCur();
  INV[def.slot] = newItem(def);
  if (switchTo || INV.cur === def.slot) { INV.cur = '__'; equip(def.slot, true); }
}
function bestSlot() { return INV.primary ? 'primary' : 'secondary'; }
// 陣亡或換邊：只剩一把手槍
function resetLoadout(keep) {
  if (!keep) {
    INV.primary = null; INV.secondary = newItem(WEAPONS.pistol); INV.he = INV.flash = INV.smoke = INV.molotov = 0;
    INV.vest = INV.helmet = INV.kit = false; INV.armor = 0;
  } else {
    // 活下來：保留裝備，彈藥補滿（CS 的彈藥不補，這裡為了手機上好玩，回合開始補滿）
    for (const k of ['primary', 'secondary']) { const it = INV[k]; if (it) { it.ammo = it.def.mag; it.reserve = it.def.reserve; } }
  }
  INV.bomb = false; INV.cur = '__'; equip(bestSlot(), true);
}

// 後座力花紋（子彈落點的累積偏移 [往上, 往左右] 度）：前九發一路往上，接著先往左飄、再往右、再往左
const PATTERN = (function () {
  const out = [[0, 0]]; let p = 0, y = 0;
  for (let i = 0; i < 30; i++) {
    p += (i < 9 ? 0.55 - i * 0.03 : 0.06) * 1.35;
    y += i < 9 ? (i % 2 ? 0.06 : -0.05) : i < 18 ? -0.26 : i < 24 ? 0.34 : -0.18;
    out.push([p, y]);
  }
  return out;
})();
const NOISE = []; function rollNoise() { for (let i = 0; i <= 31; i++) NOISE[i] = [1 + (Math.random() - 0.5) * 0.08, (Math.random() - 0.5) * 0.16]; }
rollNoise();
function patternAt(f) {
  const i = Math.floor(f), t = f - i, a = PATTERN[Math.min(i, 30)], b = PATTERN[Math.min(i + 1, 30)];
  const na = NOISE[Math.min(i, 31)], nb = NOISE[Math.min(i + 1, 31)];
  return [lerp(a[0] * na[0], b[0] * nb[0], t), lerp(a[1] + na[1] * Math.min(i, 3) / 3, b[1] + nb[1] * Math.min(i + 1, 3) / 3, t)];
}
// rp/ry：子彈的後座偏移（度）；畫面只跟 45%（VIEW_TRACK），準星可以畫到真正落點
const VIEW_TRACK = 0.45;
const W = { ammo: 30, reserve: 90, reloadT: 0, cd: 0, bloom: 0, idx: 0, since: 9, rp: 0, ry: 0, vp: 0, vpv: 0, land: 0, spread: 0.2,
  kick: 0, kickV: 0, roll: 0, flashT: 0, emptyClick: 0, shots: 0, hits: 0, autoN: 0, autoPause: 0, deployT: 0, dragging: false, throwT: 0, isNade: false, pumpT: 0, pickT: 0, sfxI: 0, inspectT: 0, reloadDur: 0, reloadEmpty: false };
// 重生：練習模式拿步槍＋手槍；對戰模式由回合決定裝備（keep：上回合活下來，裝備保留）
function resetWeapon(keep) {
  W.reloadT = 0; W.cd = 0; W.bloom = 0; W.idx = 0; W.rp = 0; W.ry = 0; W.vp = 0; W.vpv = 0;
  W.kick = 0; W.kickV = 0; W.land = 0; W.autoN = 0; W.autoPause = 0; W.throwT = 0; W.inspectT = 0;
  if (game.mode !== 'match') {
    if (!INV.secondary) INV.secondary = newItem(WEAPONS.pistol);
    if (!INV.primary) INV.primary = newItem(WEAPONS.rifle);
    resetLoadout(true); giveArmor(player, true);
  } else resetLoadout(keep);
  W.deployT = 0.6;
}
const reloading = () => W.reloadT > 0;
function startReload() {
  if (W.isNade || W.reloadT > 0 || W.ammo >= WP.mag || W.reserve <= 0 || !player.alive) return;
  // 打光才換：多一段拉槍機，比較久（霰彈、狙擊本來就慢，只多一點）
  W.reloadEmpty = W.ammo === 0 && (WP.pellets || 1) === 1 && !WP.belt; W.sfxI = 0; W.reloadDur = WP.reload * (W.reloadEmpty ? (WP.scope ? 1.12 : 1.22) : 1);
  W.reloadT = W.reloadDur; player.ads = false; sfx('magout'); W.magIn = false; W.slap = false; W.bolt = false; W.inspectT = 0;
}
// 檢視武器：彈匣滿的時候按換彈（或 I 鍵），把槍轉過來看一看；開槍、開鏡、換槍會中斷
const INSPECT_T = 2.4;
function startInspect() {
  if (W.isNade || W.reloadT > 0 || W.deployT > 0 || !player.alive || W.inspectT > 0) return false;
  W.inspectT = INSPECT_T; player.ads = false; sfx('magout', 0.35); return true;
}
const reloadDur = () => W.reloadDur || WP.reload;
// 現在的散佈（度）：跑到 34%（手機 40%）速度以上才開始變大；空中、落地瞬間更大；蹲、開鏡變小；連射越來越散
function currentSpread() {
  const sp = playerSpeed() / RUN_SPEED, th = INPUT.mode === 'touch' ? 0.4 : 0.34;
  // 狙擊槍：沒開鏡時很散（盲狙），開鏡後幾乎不散，但一動就散
  const base = WP.scopedBase !== undefined ? lerp(WP.base, WP.scopedBase, Math.pow(player.adsT, 3)) : WP.base;
  let s = base + WP.move * Math.max(0, (sp - th) / (1 - th)) + (player.body.onGround ? 0 : WP.air) + W.land + W.bloom;
  if (player.crouch && player.body.onGround) s *= WP.crouch;
  if (!WP.scope) s *= lerp(1, WP.ads, player.adsT);
  return s;
}
// 子彈真正的方向（含後座力）
function aimDir(out, extraYaw = 0, extraPitch = 0) {
  const Y = player.yaw + W.ry * DEG + extraYaw, P = player.pitch + W.rp * DEG + extraPitch;
  return out.set(-Math.sin(Y) * Math.cos(P), Math.sin(P), -Math.cos(Y) * Math.cos(P));
}
// 這一刻的後座倍率：輕機槍連射幾發後穩下來（settle），蹲著再小很多（crouchRecoil，開鏡時等於架腳架再少一點）
function recoilMul() {
  let k = WP.recoilK;
  if (WP.settle) k *= lerp(1, WP.settle[2], clamp((W.idx - WP.settle[0]) / (WP.settle[1] - WP.settle[0]), 0, 1));
  if (WP.crouchRecoil && player.crouch && player.body.onGround) k *= WP.crouchRecoil * lerp(1, 0.8, player.adsT);
  return k;
}
function decayTo0(v, dt) { const d = (Math.abs(v) * 8 + 18) * dt; return Math.abs(v) <= d ? 0 : v - Math.sign(v) * d; }

// auto：自動開火觸發的（不是手按的），dist：準星上敵人的距離
function updateWeapon(dt, wantFire, auto, dist) {
  W.cd -= dt; W.since += dt; W.flashT -= dt; W.emptyClick -= dt; W.autoPause -= dt; if (W.pumpT > 0) W.pumpT -= dt;
  if (W.deployT > 0) W.deployT -= dt;
  if (roundFrozen() || (typeof plantBusy === 'function' && plantBusy())) wantFire = false;
  // 投擲物：按下開火就丟（拉環、揮手），丟完回到上一把槍
  if (W.isNade) {
    if (W.throwT > 0) {
      const before = W.throwT; W.throwT -= dt;
      if (before > 0.14 && W.throwT <= 0.14) {
        const k = INV.nade; INV[k]--; eyePos(_o); aimDir(_d);
        throwNade(k, _o, _d, player, player.body.vel); if (game.mode === 'duel') netNade(k, _o, _d, player.body.vel);
      }
      if (W.throwT <= 0) { W.throwT = 0; if (INV[INV.nade] > 0) { W.deployT = 0.35; } else if (NADE_ORDER.some((n) => INV[n] > 0)) cycleNade(); else equip(INV[INV.last] ? INV.last : bestSlot(), true); }
    } else if (wantFire && !auto && player.alive && W.deployT <= 0 && INV[INV.nade] > 0) { W.throwT = 0.42; sfx('magout', 0.6); }
    W.spread = 3; updateSpring(dt); return;
  }
  if (W.reloadT > 0) {
    W.reloadT -= dt;
    const rd = reloadDur(), rp = 1 - W.reloadT / rd, base = WP.reload / rd;   // base：插彈匣部分佔多少
    if (WP.reloadSfx) { while (W.sfxI < WP.reloadSfx.length && rp > WP.reloadSfx[W.sfxI][0]) { const q = WP.reloadSfx[W.sfxI++]; sfx(q[1], q[2]); } }   // 自己有一套換彈聲音的槍（輕機槍）
    else if (!W.magIn && rp > 0.55 * base) { W.magIn = true; sfx('magin'); }
    if (!WP.reloadSfx && !W.slap && rp > 0.68 * base) { W.slap = true; sfx('magout', 0.45); W.kick += 0.25; }
    if (W.reloadEmpty && !W.bolt && rp > 0.86) { W.bolt = true; sfx('magin', 0.7); }
    if (W.reloadT <= 0) { W.reloadT = 0; const n = Math.min(WP.mag - W.ammo, W.reserve); W.ammo += n; W.reserve -= n; if (INPUT.adsQueued) { player.ads = true; INPUT.adsQueued = false; } }
  }
  if (W.inspectT > 0) { W.inspectT -= dt; if ((wantFire && !auto) || player.ads || W.reloadT > 0 || !player.alive) W.inspectT = 0; if (W.inspectT < 0) W.inspectT = 0; }
  // 自動開火的點放：中遠距離打 4 發停 0.28 秒，讓花紋與散佈回來；8 公尺內才全自動
  if (auto && dist > 8 && W.autoPause > 0) wantFire = false;
  if (!auto) W.autoN = 0;
  if (wantFire && player.alive && W.reloadT <= 0 && W.deployT <= 0) {
    if (W.ammo <= 0) {
      if (W.emptyClick <= 0) { sfx('empty'); W.emptyClick = 0.3; if (W.reserve <= 0) hudTip(game.mode === 'match' ? '沒子彈了：換手槍（換槍鍵）' : '沒子彈了：擊倒機器人補彈，或陣亡後補滿', 2); }
      startReload();
    } else if (W.cd <= 0) {
      // 半自動（手槍）：按住時每 0.2 秒一發
      shoot(); W.cd += WP.semi ? Math.max(WP.rate, auto ? WP.rate + 0.04 : 0.2) : WP.rate; if (W.cd < 0) W.cd = 0;
      if (auto && dist > 8 && ++W.autoN >= (WP.autoBurst || (dist > 25 ? 3 : 4))) { W.autoN = 0; W.autoPause = dist > 25 ? 0.35 : 0.28; }
    }
  } else if (W.cd < 0) W.cd = 0;
  // 後座力：開火中往花紋走；停火後指數＋線性回正（CS 的回正方式）
  if (W.since < 0.11) {
    // 觸控很難邊打邊往下拉：手指沒在拖時自動補償一半的上飄
    const comp = INPUT.mode === 'touch' ? (W.dragging ? 0.75 : 0.5) : 1;
    const t = patternAt(W.idx), k = 1 - Math.exp(-dt * 30), rk = recoilMul();
    W.rp += (t[0] * comp * rk - W.rp) * k; W.ry += (t[1] * rk - W.ry) * k;
  } else {
    W.rp = decayTo0(W.rp, dt); W.ry = decayTo0(W.ry, dt);
    W.idx = Math.max(0, W.idx - dt * 45);
    if (W.idx === 0 && W.since > 0.5) rollNoise();
  }
  if (W.since > 0.1) W.bloom *= Math.exp(-dt / 0.12);
  W.land = Math.max(0, W.land - dt * WP.land / 0.25);
  updateSpring(dt);
  W.spread = currentSpread();
}
function updateSpring(dt) {
  // 每發額外的畫面小跳（只影響畫面，不影響子彈），彈簧回位
  W.vpv += (-260 * W.vp - 32 * W.vpv) * dt; W.vp += W.vpv * dt;
  // 手上的槍後座：臨界阻尼彈簧
  W.kickV += (-400 * W.kick - 40 * W.kickV) * dt; W.kick += W.kickV * dt; W.roll *= Math.exp(-dt * 14);
}

const _o = new V3(), _d = new V3(), _hit = new V3(), _mz = new V3();
const _pel = new Map();
function shoot() {
  W.ammo--; W.since = 0; W.idx = Math.min(29, W.idx + 1); W.shots++; W.heat = Math.min(20, (W.heat || 0) + 1);
  const spreadDeg = currentSpread(), n = WP.pellets || 1;
  W.bloom = Math.min(WP.bloomMax, W.bloom + WP.bloomAdd);
  eyePos(_o); muzzleWorld(_mz); _pel.clear();
  let decals = 0, anyHit = false;
  for (let k = 0; k < n; k++) {
    // 散佈圓內取一點：半徑取「亂數×散佈」，落點集中在中心（CS 的做法）；霰彈每顆另外在固定的圓錐裡平均分布
    const r = ((n > 1 ? Math.sqrt(Math.random()) * WP.pelletSpread : 0) + Math.random() * spreadDeg) * DEG, a = Math.random() * Math.PI * 2;
    aimDir(_d, Math.cos(a) * r, Math.sin(a) * r);
    const res = traceShot(_o, _d, WP.range);
    _hit.copy(_o).addScaledVector(_d, res.t);
    if (res.bot) {
      anyHit = true;
      const dmg = hitDamage(WP, res.part, res.t, res.bot);
      const e = _pel.get(res.bot) || { dmg: 0, part: 'legs', dir: _d.clone() }; e.dmg += dmg;
      if (res.part === 'head' || (res.part === 'body' && e.part === 'legs')) e.part = res.part;
      _pel.set(res.bot, e);
      if (k < 4) { const bw = rayWorld(_hit, _d, 2.5); if (bw) addBloodSplat(_v2.copy(_hit).addScaledVector(_d, bw.t), bw.n); }
      spawnPuff(_hit, '#9e1d16', res.part === 'head' ? 0.55 : 0.35, 0.35, 0.2);
      // 穿出去那一側的血霧（往後噴、往下沉）＋入口飛出的布料碎片（迷彩色；頭是頭盔的碎屑）
      if (k < 2) {
        spawnPuff(_v2.copy(_hit).addScaledVector(_d, 0.28), '#6e1410', res.part === 'head' ? 0.7 : 0.5, 0.5, -0.15);
        const lk = res.bot.hm && res.bot.hm.look, cm = CAMO[lk === 'elite' || lk === 'boss' ? 'elite' : res.bot.baseTeam || res.bot.team] || CAMO.B;
        spawnDebris(_hit, _v3.copy(_d).multiplyScalar(-0.55), res.part === 'head' ? '#5a5444' : cm[res.part === 'legs' ? 1 : 0], n > 1 ? 2 : 5, 1.8, res.bot.phys.pos.y);
      }
      if (res.part === 'head') spawnSparks(_hit, _d, '#ffd27a', 5);
    } else if (res.n && decals < 4) {
      decals++; addDecal(_hit, res.n); spawnPuff(_hit, '#cfc6b6', n > 1 ? 0.25 : 0.4, 0.5, 0.5);
      if (decals === 1) impactSfx(_hit, boxMat(res.box), n > 1 ? 0.55 : 0.8);   // 打到什麼材質就是什麼聲音
      spawnSparks(_hit, _v1.set(res.n[0], res.n[1], res.n[2]), '#ffcf86', n > 1 ? 1 : 3);
      // 牆面碎屑：跟被打到的方塊同色（略深），落在底下的地板上
      if (res.box) { let fy = 0; for (const b of BOXES) if (_hit.x + res.n[0] * 0.1 > b.min[0] && _hit.x + res.n[0] * 0.1 < b.max[0] && _hit.z + res.n[2] * 0.1 > b.min[2] && _hit.z + res.n[2] * 0.1 < b.max[2] && b.max[1] <= _hit.y + 0.05) fy = Math.max(fy, b.max[1]);
        _debC2.set(TINT[res.box.c] || '#9a9488').multiplyScalar(0.75);
        spawnDebris(_hit, _v1, _debC2, n > 1 ? 2 : 6, 2.4, fy); }
    }
    if (k < 3) spawnTracer(_mz, _hit, '#ffe0a0', n > 1 ? 0.018 : 0.028);
  }
  if (anyHit) W.hits++;
  if (game.mode === 'duel') netShot(_mz, _hit, decals > 0);
  for (const [bot, e] of _pel) {
    player.dealt += Math.min(e.dmg, Math.max(0, bot.hp)); player.dealtHits++;
    damageBot(bot, e.dmg, e.part, e.dir, player, WP);
  }
  muzzleLight(_mz, WP.scope || n > 1 ? 1.8 : 1.3); player.firedAt = game.t;
  W.flashT = 0.045;
  W.kickV += WP.kick; CHARM.kick += 1; W.roll = (Math.random() - 0.5) * 0.04 * WP.kick / 2.2;
  W.vpv += WP.vkick + Math.random() * 3;
  if (n > 1) W.pumpT = 0.55;
  if (!(n > 1) && !WP.scope) ejectShell();
  sfx('shot', 1, { w: WP });
  try { if (S.vibrate && navigator.vibrate && INPUT.mode === 'touch') navigator.vibrate(WP.scope || n > 1 ? 18 : 8); } catch (e) { /* iPhone 不支援震動 */ }
  botsHearShot(player.body.pos, 'A');
}
// 一條射線：先找打到的牆，再看有沒有更近的機器人
function traceShot(o, d, range) {
  const w = rayWorld(o, d, range);
  let t = w ? w.t : range, bot = null, part = null;
  if (SMOKES.length) smokeBullet(o, d, t);   // 子彈穿過煙：打出一條短暫的洞
  for (const b of bots) {
    if (!b.active || !b.alive || b.team === player.team) continue;   // 子彈會穿過隊友（不會誤傷）；死鬥每個機器人自己一隊
    const h = rayBody(o, d, b.boxes, t);
    if (h) { t = h.t; bot = b; part = h.part; }
  }
  return { t, bot, part, n: bot ? null : (w ? w.n : null), box: w ? w.box : -1 };
}
function muzzleWorld(out) {
  gunRig.updateMatrixWorld(true); camera.updateMatrixWorld();
  const m = gun.localToWorld(_v3.copy(gun.userData.muzzle)).project(vmCam);
  return out.set(m.x, m.y, 0.5).unproject(camera).sub(camera.position).normalize().multiplyScalar(1.2).add(camera.position);
}

// ---------- 槍管冒煙：連續開火後，槍口飄出細細的白煙（手上槍的場景裡） ----------
// 每發 +1 熱度、每秒退 0.7；熱度超過 4 才開始冒，停火後慢慢變淡
const BSMOKE = [];
for (let i = 0; i < 14; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTex, transparent: true, depthWrite: false, color: 0xb8b4ae })); sp.visible = false; vmScene.add(sp); BSMOKE.push({ sp, life: 0, max: 1, vx: 0, vy: 0, vz: 0, a: 0 }); }
let bsI = 0, bsT = 0;
const _bsP = new V3();
function updateBarrelSmoke(dt, lookDX) {
  W.heat = Math.max(0, (W.heat || 0) - dt * 0.7);
  const k = clamp((W.heat - 4) / 10, 0, 1) * clamp((W.since - 0.08) / 0.3, 0, 1);
  bsT -= dt;
  if (k > 0.02 && bsT <= 0 && gun && gun.visible && !(WP.scope && player.adsT > 0.5) && !W.reloadT) {
    bsT = 0.07;
    gunRig.updateMatrixWorld(true); gun.localToWorld(_bsP.copy(gun.userData.muzzle));
    const q = BSMOKE[bsI++ % BSMOKE.length];
    q.sp.position.copy(_bsP); q.life = q.max = rand(0.9, 1.4); q.a = 0.5 * k; q.vx = rand(-0.01, 0.01); q.vy = rand(0.09, 0.15); q.vz = rand(-0.01, 0.01); q.sp.visible = true;
  }
  for (const q of BSMOKE) {
    if (!q.sp.visible) continue;
    q.life -= dt; if (q.life <= 0) { q.sp.visible = false; continue; }
    const t = 1 - q.life / q.max;
    // 往上飄、轉視角時往反方向拖（煙留在空氣裡，槍轉走了）
    q.sp.position.x += (q.vx + Math.sin(t * 9 + q.max * 7) * 0.012) * dt - (lookDX || 0) * 0.0015;
    q.sp.position.y += q.vy * dt; q.sp.position.z += q.vz * dt;
    const sc = 0.018 + t * 0.07; q.sp.scale.set(sc, sc, 1); q.sp.material.opacity = q.a * Math.sin(Math.PI * Math.min(1, t * 1.6 + 0.05)) * (1 - t);
  }
}

// ---------- 拋殼：黃銅小方塊從機匣右側彈出去（手上槍的場景裡） ----------
const shells = [];
(function () {
  const geo = new THREE.BoxGeometry(0.009, 0.009, 0.028), mat = new THREE.MeshLambertMaterial({ color: '#c99a3e', emissive: '#3a2608' });
  for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(geo, mat); m.visible = false; vmScene.add(m); shells.push({ m, v: new V3(), w: new V3(), life: 0 }); }
})();
let shellI = 0;
function ejectShell() {
  const s = shells[shellI++ % shells.length];
  gunRig.updateMatrixWorld(true);
  s.m.position.copy(gun.localToWorld(_v1.set(0.045, 0.035, -0.12)));
  s.v.set(rand(0.9, 1.3), rand(0.9, 1.4), rand(0.1, 0.4)); s.w.set(rand(-20, 20), rand(-20, 20), rand(-20, 20));
  s.life = 0.6; s.m.visible = true;
}
function updateShells(dt) {
  for (const s of shells) {
    if (!s.m.visible) continue;
    s.life -= dt; if (s.life <= 0) { s.m.visible = false; continue; }
    s.v.y -= 6 * dt; s.m.position.addScaledVector(s.v, dt);
    s.m.rotation.x += s.w.x * dt; s.m.rotation.y += s.w.y * dt; s.m.rotation.z += s.w.z * dt;
  }
}

// ---------- 手上的槍動畫：走路晃、跑步下沉、轉向甩、開火後座、落地下沉、出槍、換彈 ----------
const PICK_T = 0.55;   // 撿槍動作的長度
const VM = { bobT: 0, swayX: 0, swayY: 0, swVX: 0, swVY: 0, landY: 0, landV: 0, latV: 0, fwdV: 0, sprint: 0, breath: 0 };
const HIP = new V3(0.2, -0.205, -0.46), ADS = new V3(0, -0.078, -0.3);
// 各武器拿的位置（腰射、開鏡）
const VM_POS = {
  rifle: [HIP, ADS], smg: [new V3(0.19, -0.19, -0.42), new V3(0, -0.085, -0.3)], shotgun: [new V3(0.2, -0.2, -0.44), new V3(0, -0.095, -0.34)],
  sniper: [new V3(0.2, -0.21, -0.46), new V3(0, -0.11, -0.2)], pistol: [new V3(0.12, -0.13, -0.5), new V3(0, -0.085, -0.44)],
  he: [new V3(0.17, -0.13, -0.44), new V3(0.17, -0.13, -0.44)],
};
VM_POS.flash = VM_POS.smoke = VM_POS.molotov = VM_POS.he; VM_POS.carbine = VM_POS.assault = VM_POS.bullpup = VM_POS.dmr = VM_POS.rifle; VM_POS.lmg = [new V3(0.2, -0.215, -0.46), new V3(0, -0.12, -0.3)]; VM_POS.deagle = VM_POS.pistol;
function viewmodelLand(v) { VM.landV -= Math.min(0.5, v * 0.04); }
function updateViewmodel(dt, lookDX, lookDY) {
  VM_HI.value = S.quality === 'eco' ? 0 : 1;
  const sp = playerSpeed(), og = player.body.onGround, moving = og ? Math.min(1, sp / RUN_SPEED) : 0;
  // 擺動跟腳步同步：每一步（0.34×跑速/速度 秒）槍沉一次，左右兩步畫一個 8 字
  if (moving > 0.05) VM.bobT += dt * Math.PI * sp / (0.34 * RUN_SPEED);
  // 轉視角的慣性：彈簧（會稍微甩過頭再回來），不是單純跟隨
  const tx = clamp(-lookDX * 0.003, -0.045, 0.045), ty = clamp(lookDY * 0.003, -0.04, 0.04);
  VM.swVX += ((tx - VM.swayX) * 160 - VM.swVX * 17) * dt; VM.swayX += VM.swVX * dt;
  VM.swVY += ((ty - VM.swayY) * 160 - VM.swVY * 17) * dt; VM.swayY += VM.swVY * dt;
  // 身體移動的慣性：往右走槍落後到左邊、往前走槍稍微往後
  const v = player.body.vel, cy = Math.cos(player.yaw), sy = Math.sin(player.yaw);
  const lat = (v.x * cy - v.z * sy) / RUN_SPEED, fwd = (-v.x * sy - v.z * cy) / RUN_SPEED, fk = 1 - Math.exp(-7 * dt);
  VM.latV = lerp(VM.latV, og ? lat : lat * 0.5, fk); VM.fwdV = lerp(VM.fwdV, og ? fwd : 0, fk);
  // 全速往前跑、沒在開槍：槍斜拿往下（戰術跑）
  const wantSprint = moving > 0.92 && fwd > 0.8 && player.adsT < 0.05 && W.since > 0.45 && !W.reloadT && !W.isNade && !player.crouch;
  VM.sprint = lerp(VM.sprint, wantSprint ? 1 : 0, 1 - Math.exp(-(wantSprint ? 6 : 14) * dt));
  VM.breath += dt * 1.7;
  VM.landV += (-180 * VM.landY - 22 * VM.landV) * dt; VM.landY += VM.landV * dt;
  const k = player.adsT, bobA = moving * (1 - k * 0.85), sk = VM.sprint * (1 - k), ik = (1 - moving) * (1 - k * 0.7);
  const vp = VM_POS[W.isNade ? INV.nade : WP.vm] || VM_POS.rifle;
  gunRig.position.lerpVectors(vp[0], vp[1], k);
  const bs = Math.sin(VM.bobT), bc = Math.cos(VM.bobT), dip = Math.abs(bc);
  gunRig.position.x += bs * 0.013 * bobA + VM.swayX * (1 - k) * 0.6 - VM.latV * 0.022 * (1 - k * 0.8) + sk * 0.03;
  gunRig.position.y += (-dip * dip * 0.016 + 0.004) * bobA + VM.swayY * (1 - k) * 0.4 - (og ? 0 : 0.02)
    - 0.012 * moving * (1 - k) + VM.landY * (1 - k * 0.7) + Math.sin(VM.breath) * 0.0018 * ik - sk * 0.05;
  gunRig.position.z += W.kick * lerp(0.04, 0.02, k) + VM.fwdV * 0.012 * (1 - k) + sk * 0.02;
  // 側身：手上的槍跟著往那邊歪、往那邊移一點（看得出在探頭）
  const lnA = player.alive ? player.leanA || 0 : 0;
  gunRig.position.x += lnA * 0.035 * (1 - k * 0.6); gunRig.position.y -= Math.abs(lnA) * 0.012;
  gunRig.rotation.set(W.kick * lerp(0.06, 0.02, k) + VM.swayY + Math.sin(VM.breath * 0.5) * 0.004 * ik - sk * 0.24 - dip * 0.012 * bobA,
    VM.swayX * 1.5 + bs * 0.01 * bobA + sk * 0.36,
    W.roll + VM.latV * 0.06 * (1 - k * 0.8) + bs * 0.018 * bobA + sk * 0.3 - lnA * 0.32 * (1 - k * 0.5));
  // 出槍：從畫面下方抬起來
  if (W.deployT > 0) { const d = Math.min(1, W.deployT / 0.6); gunRig.position.y -= d * d * 0.25; gunRig.rotation.x -= d * d * 0.6; }
  // 撿槍：左手往前下方伸過去抓，新的槍從下面翻上來
  if (W.pickT > 0) {
    W.pickT -= dt; const p = 1 - Math.max(0, W.pickT) / PICK_T, e = p * p * (3 - 2 * p);
    gunRig.position.y -= (1 - e) * 0.2; gunRig.position.z -= Math.sin(p * Math.PI) * 0.05; gunRig.rotation.z += (1 - e) * 0.9; gunRig.rotation.x -= (1 - e) * 0.35;
  }
  // 換彈：槍往下歪、彈匣拔出再插回去
  const mag = gun.userData.mag, la = gun.userData.leftArm, my = gun.userData.magY;
  mag.position.y = my; mag.visible = true; la.position.set(0, 0, 0);
  if (W.pickT > 0) { const g = Math.sin(clamp((1 - W.pickT / PICK_T) / 0.7, 0, 1) * Math.PI); la.position.set(0.05 * g, -0.03 * g, -0.13 * g); }
  gunRig.rotation.x += k * (gun.userData.adsTilt ?? 0.05);
  gunRig.scale.z = lerp(1, gun.userData.adsSq || 1, k);   // 機械瞄具離眼睛遠的槍：開鏡時把槍前後壓短，照門才夠大、機匣不會擋半個畫面（瞄準線是平的，壓短不影響準度）
  gaArmUpdate(gun, dt, W.since < 0.2 && !W.reloadT);   // 烘焙的手：開槍時食指扣扳機
  // 手槍滑套（烘焙模型）：開槍後 0.03 秒退到底、0.07 秒回來；打空就停在後面，換彈插好彈匣才放回去
  const slide = gun.userData.slide;
  if (slide) {
    const t = W.since; let b = t < 0.03 ? t / 0.03 : t < 0.1 ? 1 - (t - 0.03) / 0.07 : 0;
    if (W.ammo === 0 && !(W.reloadT > 0 && 1 - W.reloadT / W.reloadDur > 0.72)) b = 1;
    slide.position.z = b * slide.userData.travel;
  }
  // 栓動槍（烘焙模型有獨立的拉機柄）：每發之後 0.6 秒 抬起→拉後→推回→壓下
  const bolt = gun.userData.bolt;
  if (bolt) {
    const t = (W.since - 0.15) / 0.6; let r = 0, b = 0;
    if (WP.scope && !W.reloadT && t > 0 && t < 1) {
      const e = (x) => x * x * (3 - 2 * x);
      r = t < 0.2 ? e(t / 0.2) : t < 0.8 ? 1 : e(1 - (t - 0.8) / 0.2);
      b = t < 0.2 ? 0 : t < 0.5 ? e((t - 0.2) / 0.3) : t < 0.8 ? e(1 - (t - 0.5) / 0.3) : 0;
      gunRig.rotation.z += 0.06 * Math.sin(Math.min(1, t * 1.25) * Math.PI); gunRig.position.y -= 0.012 * Math.sin(t * Math.PI);
    }
    if (W.reloadT > 0 && W.reloadEmpty) { const q = clamp((1 - W.reloadT / reloadDur() - 0.8) / 0.17, 0, 1), e = (x) => x * x * (3 - 2 * x); r = q < 0.2 ? e(q / 0.2) : q < 0.8 ? 1 : e((1 - q) / 0.2); b = q < 0.2 ? 0 : q < 0.5 ? e((q - 0.2) / 0.3) : q < 0.8 ? e((0.8 - q) / 0.3) : 0; }   // 打光換彈：最後拉一次槍機
    bolt.rotation.z = r * 1.05; bolt.position.z = b * 0.12;
  }
  // 拉機柄跟著槍機走的槍（突擊步槍）：每發往後、彈回來；打光換彈時由右手拉（vmMagHands）
  const chg = gun.userData.charge;
  if (chg && !chg.userData.still) { const t = W.since; chg.position.z = (t < 0.028 ? t / 0.028 : t < 0.085 ? 1 - (t - 0.028) / 0.057 : 0) * chg.userData.travel; }
  if (WP.belt) vmBelt(gun, dt);   // 彈鏈供彈：彈鏈一發一發往前走、換彈開蓋（79-gunasset）
  if (W.reloadT > 0 && !WP.belt) {
    // 分段：0–0.12 槍歪過來、0.12–0.32 退彈匣（左手抓著往下拉）、0.32–0.45 手去拿新的、
    // 0.45–0.58 插進去、0.62–0.72 拍一下底部（槍震一下）、打光的話再 0.8–0.95 拉槍機（右邊往後扯）
    const rd = reloadDur(), q = 1 - W.reloadT / rd, base = WP.reload / rd, p = Math.min(1, q / base);
    const tIn = Math.min(1, q / 0.1), tOut = W.reloadEmpty ? clamp((1 - q) / 0.07, 0, 1) : clamp((1 - p) / 0.16, 0, 1);
    const tilt = Math.min(tIn, tOut) * (W.reloadEmpty && p >= 1 ? 0.55 : 1);
    if (gun.userData.grab) {   // 烘焙的手：槍往右轉、往右倒，左邊的彈匣和手看得到
      const F = gun.userData.grab.frame || (WP.slot === 'secondary' ? GA_MAG_FRAME.pistol : GA_MAG_FRAME.long), r = gunRig.rotation, o = gunRig.position, tilt = _rz(q, 0, 0.1) * (1 - _rz(p, 0.62, 0.82));   // 彈匣插好就把槍擺正，再拍底板、拉槍機
      r.x += tilt * F[0]; r.y += tilt * F[1]; r.z += tilt * F[2]; o.x += tilt * F[3]; o.y += tilt * F[4]; o.z += tilt * F[5];
    } else { gunRig.rotation.z += tilt * 0.55; gunRig.rotation.x += tilt * 0.22; gunRig.position.y -= tilt * 0.06; }
    if (gun.userData.grab) vmMagHands(gun, p, q);   // 烘焙的手：伸過去真的抓住彈匣（79-gunasset）
    else if (p < 0.12) la.position.set(0.04 * p / 0.12, -0.04 * p / 0.12, 0.1 * p / 0.12);
    else if (p < 0.32) { const t = (p - 0.12) / 0.2; mag.position.y = my - t * t * 0.32; la.position.set(0.04, -0.04 - t * 0.26, 0.1 + t * 0.08); }
    else if (p < 0.45) { const t = (p - 0.32) / 0.13; mag.visible = false; la.position.set(0.04 + 0.04 * Math.sin(t * Math.PI), -0.3 + 0.05 * Math.sin(t * Math.PI), 0.18); }
    else if (p < 0.58) { const t = (p - 0.45) / 0.13, e = 1 - (1 - t) * (1 - t); mag.position.y = my - (1 - e) * 0.24; la.position.set(0.04, -0.04 - (1 - e) * 0.24, 0.1 + (1 - e) * 0.06); }
    else if (p < 0.74) { const t = (p - 0.58) / 0.16, s1 = Math.sin(t * Math.PI); la.position.set(0.04 * (1 - t), -0.04 - 0.07 * s1, 0.1 * (1 - t)); if (W.slap) gunRig.position.y += Math.sin(clamp((p - 0.68) / 0.06, 0, 1) * Math.PI) * 0.012; }
    if (W.reloadEmpty && q > 0.78 && !gun.userData.grab) {
      const t = clamp((q - 0.8) / 0.15, 0, 1), pull = t < 0.45 ? t / 0.45 : Math.max(0, 1 - (t - 0.45) / 0.15);
      gunRig.rotation.z -= 0.35 * Math.sin(Math.min(1, (q - 0.78) / 0.2) * Math.PI); gunRig.rotation.y += 0.25 * Math.sin(Math.min(1, (q - 0.78) / 0.2) * Math.PI);
      gunRig.position.z += 0.02 * pull; la.position.set(0.12 * pull, 0.05 * pull, -0.05 + 0.1 * pull);
    }
  }
  else if (gun.userData.grabOn) vmMagRest(gun);   // 換彈結束（或被打斷）：手和彈匣歸位
  // 檢視武器：舉起來轉到側面看、再翻過來看另一面、放回去
  if (W.inspectT > 0) {
    const p = 1 - W.inspectT / INSPECT_T, ease = (x) => x * x * (3 - 2 * x);
    const a = ease(clamp(p / 0.2, 0, 1)), b2 = ease(clamp((p - 0.42) / 0.18, 0, 1)), out = ease(clamp((1 - p) / 0.15, 0, 1));
    const w = Math.min(a, out);
    gunRig.position.x += -0.06 * w; gunRig.position.y += 0.03 * w; gunRig.position.z += 0.05 * w;
    gunRig.rotation.y += w * lerp(0.9, 0.25, b2); gunRig.rotation.z += w * lerp(0.35, -0.55, b2); gunRig.rotation.x += w * 0.12 * Math.sin(p * 9);
  }
  // 霰彈槍：開槍後拉一下泵動護木
  // 烘焙模型有獨立的護木（pump）：後座 0.07 秒後往後拉到底、停一下、再推回去，護木和左手一起動（真實行程 70 mm）
  const pump = gun.userData.pump;
  if (W.pumpT > 0 && WP.pellets > 1) {
    const q = 1 - W.pumpT / 0.55, e = (x) => x * x * (3 - 2 * x);
    const t = pump ? (q < 0.12 ? 0 : q < 0.42 ? e((q - 0.12) / 0.3) : q < 0.52 ? 1 : q < 0.88 ? e(1 - (q - 0.52) / 0.36) : 0) : Math.sin(q * Math.PI);
    la.position.z = (pump ? pump.userData.travel : 0.09) * t;
    if (pump) gunRig.rotation.z += 0.025 * Math.sin(q * Math.PI);
  }
  if (pump) pump.position.z = W.pumpT > 0 && WP.pellets > 1 ? la.position.z : 0;
  // 投擲物：往後拉、再往前甩出去
  if (W.isNade && W.throwT > 0) {
    const p = 1 - W.throwT / 0.42;
    if (p < 0.6) { const t = p / 0.6; gunRig.position.z += 0.12 * t; gunRig.position.y += 0.06 * t; gunRig.rotation.x += 0.5 * t; }
    else { const t = (p - 0.6) / 0.4; gunRig.position.z += 0.12 - 0.5 * t; gunRig.position.y += 0.06 - 0.3 * t; gunRig.rotation.x += 0.5 - 1.6 * t; }
    gun.visible = p < 0.68 || W.throwT <= 0;
  } else gun.visible = true;
  // 狙擊鏡：開鏡時看不到槍（畫瞄準鏡）
  if (WP.scope && !W.isNade && player.adsT > 0.85) gun.visible = false;
  gaScopeUpdate(gun, k);   // 朱雀：開鏡時看得寬的目鏡（79-gunasset）
  flash.visible = W.flashT > 0;
  if (flash.visible) { flash.material.depthTest = !!gun.userData.flashZ && player.adsT > 0.3; flash.rotation.z = Math.random() * 6.28; const s = rand(0.8, 1.3) * lerp(1, 0.4, player.adsT); flash.scale.set(s, s, 1); }
  updateShells(dt);
}
