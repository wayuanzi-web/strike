/* ===== 79-gunasset：烘焙好的槍模型（GLB）——第一把是步槍「曙七」
   美術母模在 Blender 做（真實尺寸、全部倒角、磨損與積碳），烘成遊戲用的兩個 LOD：
     assets/guns/rifle_fp.glb  第一人稱：約 2 萬三角形、2048 貼圖（底色、法線、ORM），彈匣是獨立節點（換彈動畫用），鏡片、紅點另外一層
     assets/guns/rifle_tp.glb  第三人稱／地上：約 2,600 三角形、512 貼圖（機器人手上的槍改用頂點色，跟人物同一個材質）
   載不到（Artifact 單頁版、離線第一次開）就留著原本程式畫的槍，什麼都不用改。
   座標：GLB 是真實尺寸、Y 朝上、槍口朝 -Z、原點在槍膛軸線上機匣後端；手上的槍放大 1.5 倍（第一人稱慣例）再對到握把與護木。 */
const GUNASSET = { state: 'idle', ms: 0, bytes: 0, tris: { fp: 0, tp: 0 }, mat: null, mats: [], err: '', guns: {} };
// 每把槍：手的位置（vmRightArm／vmLeftArm 參數）、槍口與瞄點（真實尺寸、槍座標：Y 往槍口、Z 往上）
const GA_GUNS = {
  rifle: { right: [0.012, -0.112, 0.03], left: [-0.005, -0.045, -0.47], muzzle: 0.565, sight: [0.0675, 0.1325], oldMz: [0, 0.018, -0.88] },
  carbine: { right: [0.012, -0.112, 0.03], left: [-0.004, -0.072, -0.385], muzzle: 0.458, sight: [0.0625, 0.1150], oldMz: [0, 0.02, -0.72] },   // 嵐式：左手握斜握把、全像瞄具
  sniper: { right: [0.012, -0.112, 0.03], left: [-0.005, -0.069, -0.554], muzzle: 0.878, sight: [0.068, -0.060], oldMz: [0, 0.022, -0.99], hip: [0.215, -0.235, -0.57],
    botDz: 0.045, botLeft: [-0.005, -0.069, -0.40] },   // 機器人：整把往後 4.5 cm 讓槍托抵肩、左手握近一點（手臂彎著）
  // 手槍：真實尺寸 ×1.35、握把對到原本的右手；開鏡不往上抬（機械瞄具：準星對進照門）；滑套每發後座、打空停在後面
  pistol: { S: 1.35, T: [0, 0.0033, 0.0366], right: [0.015, -0.075, 0.015], left: [-0.02, -0.08, 0.0], muzzle: 0.186, sight: [0.0265, 0.171],
    oldMz: [0, 0.035, -0.21], hip: [0.115, -0.108, -0.45], adsZ: -0.36, adsTilt: 0, slide: 0.030, bright: 1.45 },
  deagle: { S: 1.35, T: [0, 0.0155, 0.0285], right: [0.015, -0.075, 0.015], left: [-0.02, -0.08, 0.0], muzzle: 0.200, sight: [0.0310, 0.190],
    oldMz: [0, 0.042, -0.25], hip: [0.115, -0.116, -0.45], adsZ: -0.36, adsTilt: 0, slide: 0.038, bright: 1.3 },
  smg: { right: [0.012, -0.112, 0.03], left: [-0.005, -0.050, -0.336], muzzle: 0.360, sight: [0.0475, 0.0890], oldMz: [0, 0.022, -0.48] },   // 蜂式：小紅點、護木前端擋手   // 鷲式：瞄點是目鏡（開鏡後換成瞄準鏡畫面）
  // 犀式霰彈槍：左手握泵動護木（獨立節點 pump，每發之後往後拉 70 mm 再推回）；開鏡對準鬼環照門（準星頂端同高）
  shotgun: { right: [0.012, -0.112, 0.03], left: [-0.005, -0.086, -0.548], muzzle: 0.650, sight: [0.0400, 0.0250], oldMz: [0, 0.032, -0.86], pump: 0.070,
    hip: [0.19, -0.182, -0.45], bright: 1.15, botDz: 0.04, botLeft: [-0.005, -0.086, -0.43] },   // 機器人：槍托抵肩、左手握近一點
  // 虎賁突擊步槍：機械瞄具（方缺口照門＋罩框準星，開鏡不往上抬）；bolt 節點＝槍機＋右側拉機柄，每發跟著往後 75 mm；彈匣繞前卡榫往前轉著卸（rock）
  assault: { right: [0.012, -0.112, 0.03], left: [-0.005, -0.048, -0.44], muzzle: 0.608, sight: [0.0465, 0.2000], oldMz: [0, 0.018, -0.92], adsZ: -0.23, adsSq: 0.27, adsTilt: 0, dotCol: 0xe6dfc0, charge: 0.075, rock: [0.165, -0.028, 0.62], bright: 1.15 },
  // 玄武無托步槍：內建 1.5 倍瞄具（鏡筒長，開鏡時前後壓短才看得寬）；bolt 節點＝左前方的拉機柄，平常不動、打光換彈才拉（still）
  bullpup: { right: [0.012, -0.112, 0.03], left: [-0.005, -0.110, -0.271], muzzle: 0.430, sight: [0.0790, 0.1440], oldMz: [0, 0.018, -0.604], adsZ: -0.20, adsSq: 0.2, dotCol: 0xffa02a, charge: 0.068, still: true, flashZ: true, bright: 1.5, botDz: -0.03 },
  // 朱雀射手步槍：開鏡直接看槍上的瞄準鏡（鏡筒前後壓短、畫面放大 2.8 倍，槍還看得到）；bolt 節點＝槍機＋右側拉機柄，每發在拋殼口裡動
  dmr: { right: [0.012, -0.112, 0.03], left: [-0.005, -0.050, -0.46], muzzle: 0.815, sight: [0.0660, 0.1450], oldMz: [0, 0.018, -1.1815], adsZ: -0.135, adsSq: 0.08, dotCol: 0xff5a30, scopeView: { y: -0.0560, z: 0.0660, clear: 0.0174, ring: 0.0217 }, charge: 0.062, flashZ: true, bright: 1.3, botLeft: [-0.005, -0.050, -0.40] },
  // 磐式輕機槍：bolt 之外的獨立節點——cover（上蓋，繞前面的鉸鏈掀開）、belt（一發子彈＋鏈節，沿 path 排成彈鏈，每發往前走一格、剩幾發就只剩幾節）
  lmg: { right: [0.012, -0.112, 0.03], left: [-0.005, -0.082, -0.46], muzzle: 0.705, sight: [0.0718, 0.0600], oldMz: [0, 0.018, -1.01],
    hip: [0.19, -0.205, -0.47], adsZ: -0.25, bright: 1.45, botDz: 0.05, botLeft: [-0.005, -0.082, -0.40], cover: { y: 0.2400, z: 0.0205, open: 1.2 },
    belt: { y: 0.1180, x0: 0.30, pitch: 0.0122, end: 0.0110, n: 9, path: [[-0.0300, -0.0660], [-0.0317, -0.0617], [-0.0337, -0.0569], [-0.0349, -0.0523], [-0.0356, -0.0474], [-0.0360, -0.0422], [-0.0364, -0.0360], [-0.0366, -0.0301], [-0.0366, -0.0242], [-0.0363, -0.0176], [-0.0358, -0.0118], [-0.0349, -0.0063], [-0.0334, -0.0002], [-0.0317, 0.0046], [-0.0294, 0.0087], [-0.0265, 0.0120], [-0.0229, 0.0149], [-0.0191, 0.0164], [-0.0150, 0.0172], [-0.0103, 0.0178], [-0.0059, 0.0179], [-0.0015, 0.0178], [0.0026, 0.0178], [0.0071, 0.0178], [0.0110, 0.0178]] } },
};
// 手的姿勢（烘焙手臂用）：長槍共用的右手（AR 式握把：食指平放在機匣側面、開槍時扣扳機，拇指從左邊包過來）、各自的左手（從下面托住護木）
const GA_RH = { w: [0.030, -0.076, 0.070], f: [0, -0.30, -0.95], n: [1, 0, 0], e: [0.3, -0.1, 0.95],   // 指根在握把右前角，三指橫過前面、包到左邊
  c: [[-10, 40, 35, -20], [8, 12, 8, 0], [55, 80, 45, 0], [58, 82, 45, 0], [60, 85, 45, 0]], ct: [28, 55, 25] };
const GA_LH = (z, y = 0) => ({ w: [-0.09, -0.037 + y, z], f: [1, 0, 0], n: [0, -1, 0], e: [-0.35, -0.55, 0.75],
  c: [[20, 10, 10, 10], [55, 60, 35, 0], [55, 60, 35, 0], [55, 60, 35, 0], [55, 60, 35, 0]] });
// 手槍：右手握把（拇指往前貼著槍身左側）；左手 cup-and-wrap（手掌貼握把左側、四指包住右手手指、拇指往前）
const GA_PRH = (gy, gz) => ({ w: [0.030, gy + 0.0104, gz + 0.0773], f: [0, -0.30, -0.95], n: [1, 0, 0], e: [0.3, -0.85, 0.45],
  c: [[-25, 15, 10, -30], [6, 10, 6, 0], [55, 80, 45, 0], [58, 82, 45, 0], [60, 85, 45, 0]], ct: [26, 50, 22] });
const GA_PLH = (gy, gz) => ({ w: [-0.046, gy + 0.047, gz + 0.025], f: [0.2, -0.85, -0.45], n: [-0.9, -0.2, 0.35], e: [-0.35, -0.85, 0.4],
  c: [[-10, 10, 10, -10], [60, 70, 40, 0], [62, 70, 40, 0], [64, 70, 40, 0], [66, 70, 40, 0]] });
const GA_HANDS = { rifle: { r: GA_RH, l: GA_LH(-0.33) }, carbine: { r: GA_RH, l: GA_LH(-0.283, -0.02) }, sniper: { r: GA_RH, l: GA_LH(-0.40, -0.03) },
  smg: { r: GA_RH, l: GA_LH(-0.255, -0.02) }, shotgun: { r: GA_RH, l: GA_LH(-0.3825, -0.028) },
  assault: { r: GA_RH, l: GA_LH(-0.322, -0.018) }, dmr: { r: GA_RH, l: GA_LH(-0.335, -0.020) },
  bullpup: { r: GA_RH, l: { w: [-0.034, -0.070, -0.128], f: [0.10, -0.12, -0.98], n: [-0.99, 0.02, -0.10], e: [-0.42, -0.62, 0.66], c: [[-8, 32, 28, -14], [50, 74, 44, 0], [54, 78, 45, 0], [57, 80, 45, 0], [60, 82, 45, 0]] } },   // 左手握住前面的直握把
  lmg: { r: GA_RH, l: { w: [-0.094, -0.066, -0.338], f: [1, 0, 0], n: [0, -1, 0], e: [-0.35, -0.55, 0.75], c: [[20, 10, 10, 10], [48, 55, 35, 0], [48, 55, 35, 0], [48, 55, 35, 0], [48, 55, 35, 0]] } },
  pistol: { r: GA_PRH(-0.058, -0.0156), l: GA_PLH(-0.058, -0.0156) }, deagle: { r: GA_PRH(-0.0668, -0.0101), l: GA_PLH(-0.0668, -0.0101) } };
for (const k in GA_HANDS) GA_GUNS[k].hands = GA_HANDS[k];
// ---------- 換彈時抓彈匣的手（有彈匣的槍共用；輕機槍另外有自己的一套） ----------
// GA_GRAB[槍]：side＝從左側握住彈匣（手指繞過前緣、拇指貼左側）、under＝手掌從下面托著底板（手槍、短彈匣、霰彈）；
//   [上下微調, 前後微調]（公尺，槍座標）；抓的位置從模型的彈匣自己算（最底下 6 公分的中心）
// rack：打光換彈最後拉槍機——left 左手在 at 這一點勾住往後拉 back 公尺；right 右手離開握把去拉（虎賁）
const GA_RACK_P = [0.10, 0.80, 0, -0.02, 0.05, -0.13];
const GA_GRAB = {
  rifle: { kind: 'side', d: [0.012, 0], rack: { at: [-0.012, 0.022, 0.012], back: 0.06 } }, carbine: { kind: 'side', d: [0.012, 0], rack: { at: [-0.012, 0.022, 0.012], back: 0.06 } },
  smg: { kind: 'side', d: [0.03, 0], rack: { at: [-0.032, 0.006, -0.150], back: 0.055, front: true, rig: [0.05, 0.45, -0.12, -0.04, 0.02, -0.17] } }, assault: { kind: 'side', d: [0.02, 0], rack: { hand: 'right', at: [0.040, 0.0085, -0.153] } },
  bullpup: { kind: 'side', d: [0.02, 0], frame: [0.59, 0.47, -0.57, 0, 0.23, -0.31], rack: { at: [-0.040, 0.019, -0.216], back: 0.068, chg: true, front: true, rig: [0.05, 0.45, -0.12, -0.04, 0.02, -0.17] } },
  dmr: { kind: 'side', d: [0.02, 0], rack: { hand: 'right', at: [0.034, 0.002, -0.128] } },
  sniper: { kind: 'under', d: [0, 0] }, shotgun: { kind: 'under', d: [0.004, 0.01] },
  pistol: { kind: 'under', d: [0, 0.012], rack: { at: [0, 0.020, -0.012], back: 0.03, over: true, rig: GA_RACK_P } }, deagle: { kind: 'under', d: [0, 0.012], rack: { at: [0, 0.025, -0.012], back: 0.038, over: true, rig: GA_RACK_P } },
};
const GA_MAG_FRAME = { long: [0.44, 0.12, -0.52, -0.02, 0.12, -0.11], pistol: [0.5, 0.3, -0.5, -0.02, 0.1, -0.08] };   // 換彈時整把槍的姿勢：轉 x、y、z，移 x、y、z
const GA_RACK_C = [[-6, 22, 18, -6], [46, 62, 38, 0], [50, 64, 40, 0], [55, 66, 40, 0], [59, 68, 40, 0]];
const GA_RACK_R = [0.10, 0.55, 0.30, -0.17, 0.08, -0.15];   // 右手拉的（虎賁、朱雀）
const GA_RACK_RIG = [0.05, 0.55, -0.07, -0.10, 0.04, -0.26];   // 拉槍機時整把槍再轉、移多少（rack.rig 可以每把各自寫；換彈匣時的 GA_MAG_FRAME 也可以用 frame 每把各自寫）
function gaGrabPoses(kind, geo) {   // geo：彈匣的幾何（還是真實尺寸的槍座標）
  const G = GA_GRAB[kind]; if (!G) return null;
  geo.computeBoundingBox(); const b = geo.boundingBox, a = geo.attributes.position.array; let z = 0, n = 0;
  for (let i = 0; i < a.length; i += 3) if (a[i + 1] < b.min.y + 0.06) { z += a[i + 2]; n++; }
  z = z / Math.max(1, n) + G.d[1]; const y0 = b.min.y + G.d[0], o = {};
  const side = { w: [-0.058, y0 + 0.034, z + 0.066], f: [0.26, 0.10, -0.96], n: [-0.96, 0.02, -0.26], e: [-0.42, -0.80, 0.42], c: [[-5, 18, 15, -8], [52, 62, 38, 0], [55, 64, 40, 0], [58, 66, 40, 0], [60, 66, 40, 0]] };
  const under = { w: [-0.012, y0 - 0.026, z + 0.074], f: [0.12, 0.10, -0.98], n: [-0.10, -0.99, -0.10], e: [-0.32, -0.88, 0.36], c: [[0, 15, 10, 10], [38, 42, 28, 0], [40, 45, 30, 0], [42, 46, 30, 0], [44, 48, 30, 0]] };
  const palm = { w: [-0.030, b.min.y - 0.030, z + 0.070], f: [0.25, 0.08, -0.96], n: [-0.10, -0.99, -0.10], e: [-0.35, -0.85, 0.40], c: [[0, 5, 5, 20], [12, 14, 10, 0], [12, 14, 10, 0], [13, 15, 10, 0], [15, 16, 10, 0]] };
  o.hold = G.kind === 'side' ? side : under; o.palm = palm; o.frame = G.frame;
  if (G.rack) {
    const [x, y, zz] = G.rack.at; o.rack = G.rack;
    o.pull = G.rack.hand === 'right' ? { w: [x + 0.056, y + 0.004, zz + 0.066], f: [-0.60, 0.15, -0.78], n: [0.62, 0.78, -0.05], e: [0.40, -0.78, 0.48], c: GA_RACK_C }   // 右手：從右上方過去勾，手肘低、手臂在槍的另一邊
      // 從左後上方握住往後拉：手背朝左上、四指繞過頂面、手肘在下面——槍往左轉（rack.rig），滑套和機匣都看得到，手臂不會橫在畫面上
      : G.rack.front ? { w: [x - 0.040, y - 0.030, zz + 0.066], f: [0.45, 0.45, -0.77], n: [-0.80, 0.60, 0], e: [-0.30, -0.85, 0.42], c: GA_RACK_C }
      : { w: [x - (G.rack.over ? 0.058 : 0.056), y - (G.rack.over ? 0.004 : 0.006), zz + (G.rack.over ? 0.070 : 0.068)], f: [0.42, 0.42, -0.80], n: [-0.72, 0.66, -0.05], e: [-0.30, -0.80, 0.52], c: GA_RACK_C };
  }
  return o;
}
// 彈鏈供彈的換彈：左手的幾個姿勢＋時間軸（0–1，整段 WP.reload 秒）。別把彈鏈槍要用時改 GA_GUNS[kind].track 就好
const GA_LMG_POSE = {
  cover: { w: [-0.078, 0.066, -0.060], f: [0.86, -0.2, -0.46], n: [0.15, 0.97, -0.1], e: [-0.36, -0.92, 0.0], c: [[5, 20, 15, 0], [30, 35, 20, 0], [32, 38, 22, 0], [35, 40, 24, 0], [38, 42, 26, 0]] },
  open: { w: [-0.085, 0.128, -0.135], f: [0.86, -0.1, -0.5], n: [0.1, 0.9, 0.4], e: [-0.36, -0.92, 0.0], c: [[5, 20, 15, 0], [30, 35, 20, 0], [32, 38, 22, 0], [35, 40, 24, 0], [38, 42, 26, 0]] },
  box: { w: [-0.112, -0.160, -0.140], f: [1, 0.12, -0.05], n: [0, -1, 0], e: [-0.35, -0.85, 0.3], c: [[10, 15, 10, 20], [22, 25, 15, 0], [22, 25, 15, 0], [22, 25, 15, 0], [22, 25, 15, 0]] },
  out: { w: [-0.20, -0.46, -0.02], f: [1, 0.12, -0.05], n: [0, -1, 0], e: [-0.3, -0.7, 0.6], c: [[10, 15, 10, 20], [22, 25, 15, 0], [22, 25, 15, 0], [22, 25, 15, 0], [22, 25, 15, 0]] },
  link: { w: [-0.128, 0.012, -0.075], f: [0.85, -0.05, -0.5], n: [-0.35, 0.92, 0], e: [-0.4, -0.9, 0.0], c: [[0, 35, 30, -10], [48, 45, 25, 0], [52, 50, 30, 0], [62, 60, 35, 0], [68, 65, 35, 0]] },
  lay: { w: [-0.090, 0.056, -0.088], f: [0.85, -0.2, -0.5], n: [-0.1, 0.98, 0], e: [-0.4, -0.9, 0.0], c: [[0, 35, 30, -10], [42, 40, 25, 0], [46, 45, 30, 0], [58, 55, 35, 0], [64, 60, 35, 0]] },
};
const GA_BELT_FRAME = [0.24, 0.22, -0.42, 0.02, 0.05, -0.12];   // 換彈時整把槍的姿勢：轉 x、y、z，移 x、y、z
const GA_BELT_TRACK = [[0, 'rest'], [0.08, 'cover'], [0.16, 'open'], [0.24, 'box'], [0.27, 'box'], [0.36, 'out'], [0.44, 'out'], [0.56, 'box'], [0.60, 'box'], [0.68, 'link'], [0.77, 'lay'], [0.80, 'lay'], [0.84, 'open'], [0.90, 'cover'], [0.93, 'cover'], [1, 'rest']];
const GA_S = 1.5, GA_T = new V3(0, 0.018, 0.046);   // 手上的槍：真實尺寸 → 手上座標（放大、平移）
// ---------- 極簡 GLB 讀取（只讀我們自己匯出的格式：三角形、POSITION／NORMAL／TEXCOORD_0／TANGENT、索引、JPEG/PNG 貼圖）----------
async function gaLoadGLB(url) {
  const r = await fetch(url, { cache: 'force-cache' }); if (!r.ok) throw new Error(url + ' ' + r.status);
  const buf = await r.arrayBuffer(); GUNASSET.bytes += buf.byteLength;
  const dv = new DataView(buf); if (dv.getUint32(0, true) !== 0x46546C67) throw new Error('not glb');
  let off = 12, json = null, bin = null;
  while (off < buf.byteLength) {
    const len = dv.getUint32(off, true), type = dv.getUint32(off + 4, true);
    if (type === 0x4E4F534A) json = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, off + 8, len)));
    else if (type === 0x004E4942) bin = buf.slice(off + 8, off + 8 + len);
    off += 8 + len;
  }
  const CT = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
  const NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
  // 量化過的屬性（glb_repack --quant）：int16／int8／uint16 正規化，位置另外帶 extras.q = [中心 xyz, 半徑 xyz]；讀進來還原成 Float32
  const NORM = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };
  const acc = (i) => {
    const a = json.accessors[i], raw = accRaw(i);
    if (!a.normalized) return raw;
    const out = new Float32Array(raw.length), k = 1 / NORM[a.componentType], q = a.extras && a.extras.q, n = NC[a.type];
    for (let j = 0; j < raw.length; j++) out[j] = Math.max(-1, raw[j] * k);
    if (q) for (let j = 0; j < raw.length; j++) out[j] = q[j % n] + out[j] * q[3 + j % n];
    return out;
  };
  const accRaw = (i) => {
    const a = json.accessors[i], bv = json.bufferViews[a.bufferView], T = CT[a.componentType], n = NC[a.type];
    const start = (bv.byteOffset || 0) + (a.byteOffset || 0), stride = bv.byteStride || 0;
    if (!stride || stride === n * T.BYTES_PER_ELEMENT) return new T(bin.slice(start, start + a.count * n * T.BYTES_PER_ELEMENT));
    const out = new T(a.count * n), src = new T(bin, (bv.byteOffset || 0)), es = stride / T.BYTES_PER_ELEMENT, eo = (a.byteOffset || 0) / T.BYTES_PER_ELEMENT;
    for (let k = 0; k < a.count; k++) for (let j = 0; j < n; j++) out[k * n + j] = src[eo + k * es + j];
    return out;
  };
  const imgs = await Promise.all((json.images || []).map(async (im) => {
    const bv = json.bufferViews[im.bufferView], blob = new Blob([new Uint8Array(bin, bv.byteOffset || 0, bv.byteLength)], { type: im.mimeType });
    const u = URL.createObjectURL(blob), el = new Image(); el.src = u; await el.decode(); URL.revokeObjectURL(u); return el;
  }));
  const texCache = {};
  const tex = (info, srgb) => {
    if (!info) return null; const key = info.index + (srgb ? 's' : 'l'); if (texCache[key]) return texCache[key];
    const t = new THREE.Texture(imgs[json.textures[info.index].source]); t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping;   // JPEG 或 WebP（瀏覽器自己解）
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 4; t.needsUpdate = true; return (texCache[key] = t);
  };
  const out = {};
  for (const nd of json.nodes || []) {
    if (nd.mesh === undefined) continue;
    const pr = json.meshes[nd.mesh].primitives[0], at = pr.attributes, g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(acc(at.POSITION), 3));
    if (at.NORMAL !== undefined) g.setAttribute('normal', new THREE.BufferAttribute(acc(at.NORMAL), 3));
    if (at.TEXCOORD_0 !== undefined) g.setAttribute('uv', new THREE.BufferAttribute(acc(at.TEXCOORD_0), 2));
    if (at.TANGENT !== undefined) g.setAttribute('tangent', new THREE.BufferAttribute(acc(at.TANGENT), 4));
    if (at.JOINTS_0 !== undefined) { g.setAttribute('skinIndex', new THREE.BufferAttribute(accRaw(at.JOINTS_0), 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(acc(at.WEIGHTS_0), 4)); }   // 手臂：蒙皮
    if (pr.indices !== undefined) g.setIndex(new THREE.BufferAttribute(acc(pr.indices), 1));
    const md = json.materials ? json.materials[pr.material] || {} : {}, pb = md.pbrMetallicRoughness || {};
    out[nd.name] = { geo: g, mat: { base: tex(pb.baseColorTexture, true), orm: tex(pb.metallicRoughnessTexture, false), nrm: tex(md.normalTexture, false),
      ao: tex(md.occlusionTexture, false), color: pb.baseColorFactor || [1, 1, 1, 1], rough: pb.roughnessFactor ?? 1, metal: pb.metallicFactor ?? 1,
      emissive: md.emissiveFactor || [0, 0, 0], alpha: md.alphaMode === 'BLEND', tangents: at.TANGENT !== undefined } };
  }
  out.__extras = json.extras || {};
  return out;
}
const gaTris = (g) => (g.index ? g.index.count : g.attributes.position.count) / 3;
// 真實尺寸 → 手上座標
let GA_CS = GA_S, GA_CT = GA_T;   // 目前在換的那把槍的縮放、位移（手槍另外設）
function gaToVM(g) { g.scale(GA_CS, GA_CS, GA_CS); g.translate(GA_CT.x, GA_CT.y, GA_CT.z); g.computeBoundingSphere(); g.computeBoundingBox(); return g; }
// 手上的槍的材質：貼圖 PBR ＋ 塗裝（花紋畫在貼圖上、純色塗裝乘在底色上；ORM 的金屬值分開機匣與塑膠件）
const GA_U = { uTP: { value: new THREE.Color(1, 1, 1) }, uTM: { value: new THREE.Color(1, 1, 1) }, uTK: { value: 0 } };
function gaVmMat(d) {
  const m = new THREE.MeshStandardMaterial({ map: d.base, normalMap: d.nrm, roughnessMap: d.orm, metalnessMap: d.orm, aoMap: d.ao || d.orm, aoMapIntensity: 0.9,
    roughness: 1, metalness: 1, envMap: VM_ENV, envMapIntensity: 0.7 });
  if (!d.tangents) m.normalScale.set(1, -1);   // 沒帶切線：用螢幕導數算切線框，glTF 的 UV 方向要把綠色反過來（同 GLTFLoader）
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, PAT_U, GA_U); sh.uniforms.uPK = { value: 1 };
    sh.vertexShader = 'varying vec3 vGP; varying vec3 vGN;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvGP = position; vGN = normal;');
    sh.fragmentShader = PAT_GLSL + '\nuniform vec3 uTP; uniform vec3 uTM; uniform float uTK;\n' + sh.fragmentShader
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
  { float l = dot(diffuseColor.rgb, vec3(0.299, 0.587, 0.114));
    if (uPat > 0.5) { float pGlow; vec3 pCol = patColor(pGlow); diffuseColor.rgb = pCol * clamp(0.45 + l * 9.0, 0.35, 1.5); gaGlow = pGlow; }
    else { float mm = smoothstep(0.12, 0.2, metalnessFactor); vec3 tc = mix(uTP, uTM, mm);
      diffuseColor.rgb = mix(diffuseColor.rgb, tc * clamp(0.25 + l * 6.0, 0.25, 1.2), uTK * mix(0.9, 0.55, mm)); } }`)
      .replace('void main() {', 'float gaGlow = 0.0;\nvoid main() {')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += gaGlow * mix(uPB, uPC, 0.5) * 0.9;');
  };
  m.customProgramCacheKey = () => 'gavm1';
  return m;
}
// 每格（40-scene 的明暗）：手上的槍跟著走進陰影變暗；塗裝的顏色
function gaVmLight(f) {
  if (!GUNASSET.mats.length) return;
  for (const m of GUNASSET.mats) m.color.setScalar(f * (m.userData.bright || 1)); if (GA_ARM) GA_ARM.mat.color.setScalar(f * GA_ARM.mat.userData.bright); gaTintSync();
}
function gaTintSync() {
  if (PAT_U.uPat.value > 0.5) { GA_U.uTP.value.setRGB(1, 1, 1); GA_U.uTM.value.setRGB(1, 1, 1); }
  else { const t = VM_TINT.poly; GA_U.uTP.value.copy(VM_TINT.poly).multiplyScalar(0.35); GA_U.uTM.value.copy(VM_TINT.metal).multiplyScalar(0.2);
    GA_U.uTK.value = t.r === 1 && t.g === 1 && t.b === 1 ? 0 : 1; }   // 純色塗裝：塑膠件換成塗裝色、金屬件淡淡上色，保留烘進去的磨損明暗
}
// ---------- 第三人稱：機器人手上的槍、地上的槍 ----------
// 機器人用人物的材質（頂點色＋aRM），所以把 512 貼圖取樣到頂點上；地上的槍直接用貼圖
function gaSample(img) {
  const cv = document.createElement('canvas'); cv.width = img.naturalWidth || img.width; cv.height = img.naturalHeight || img.height;
  const c = cv.getContext('2d'); c.drawImage(img, 0, 0); const d = c.getImageData(0, 0, cv.width, cv.height).data;
  return (u, v) => { const x = Math.min(cv.width - 1, Math.max(0, Math.floor(u * cv.width))), y = Math.min(cv.height - 1, Math.max(0, Math.floor(v * cv.height))), i = (y * cv.width + x) * 4; return [d[i] / 255, d[i + 1] / 255, d[i + 2] / 255]; };
}
function gaBotGeo(tp, mapP) {
  const src = tp.geo.index ? tp.geo.toNonIndexed() : tp.geo, pa = src.attributes.position.array, na = src.attributes.normal.array, ua = src.attributes.uv.array;
  const sb = gaSample(tp.mat.base.image), so = gaSample(tp.mat.orm.image), P = [], N = [], C = [], RM = [];
  for (let i = 0, k = 0; i < pa.length; i += 3, k += 2) {
    const q = mapP(pa[i] * GA_CS + GA_CT.x, pa[i + 1] * GA_CS + GA_CT.y, pa[i + 2] * GA_CS + GA_CT.z); P.push(q[0], q[1], q[2]); N.push(na[i], na[i + 1], na[i + 2]);
    const c = sb(ua[k], ua[k + 1]), o = so(ua[k], ua[k + 1]), lin = (x) => Math.pow(x, 2.2) * 1.25;   // 跟人物的槍一樣稍微調亮（遠看才看得到形狀）
    C.push(lin(c[0]), lin(c[1]), lin(c[2])); RM.push(Math.max(0.3, o[1]), o[2]);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aRM', new THREE.Float32BufferAttribute(RM, 2)); g.computeBoundingSphere(); return g;
}
const GA_DROP_MAT = {};
// ---------- 第一人稱手臂：烘焙的戰術手套＋迷彩袖子（MakeHuman 的前臂與手，17 根骨頭：前臂、手掌、五指各三節）----------
// assets/guns/arms.glb 只有右手；左手在這裡鏡射。每把槍在 GA_GUNS[kind].hands 擺：手腕位置 w、手指方向 f（手腕→指根）、手背法線 n、
// 手肘方向 e（手腕→手肘）、五指彎曲 c[拇、食、中、無名、小] = [第一節, 第二節, 第三節, 張開／拇指內收]（度）；右手食指開槍時換成 ct。
// 座標：槍的真實尺寸 GLB 座標（x 右、y 上、-z 槍口），跟槍一起縮放（GA_CS）、平移（GA_CT）。
let GA_ARM = null;
function armPrep(d) {
  const a = d.arm, sk = d.__extras && d.__extras.arm;
  if (!a || !sk || !a.geo.attributes.skinIndex) throw new Error('arms: no skin');
  const geoR = a.geo, geoL = geoR.clone();
  for (const k of ['position', 'normal']) { const arr = geoL.attributes[k].array; for (let i = 0; i < arr.length; i += 3) arr[i] = -arr[i]; }
  const ix = geoL.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = t; }
  for (const g of [geoR, geoL]) { g.computeBoundingSphere(); }
  const md = a.mat, m = new THREE.MeshStandardMaterial({ map: md.base, normalMap: md.nrm, roughnessMap: md.orm, metalnessMap: md.orm, aoMap: md.orm, aoMapIntensity: 1,
    roughness: 1, metalness: 1, envMap: VM_ENV, envMapIntensity: 0.4 });
  m.normalScale.set(1, -1); m.userData.bright = 1;
  GA_ARM = { geoR, geoL, mat: m, sk, tris: gaTris(geoR) };
}
const _aq = new THREE.Quaternion(), _aq2 = new THREE.Quaternion(), _av = new V3(), _am = new THREE.Matrix4();
function armBuild(side, P) {
  const A = GA_ARM, sk = A.sk, L = side === 'l';
  const heads = sk.head.map((h) => new V3(L ? -h[0] : h[0], h[1], h[2]));
  const ax = (v) => new V3(v[0], L ? -v[1] : v[1], L ? -v[2] : v[2]);   // 鏡射後的轉軸（偽向量）
  const bones = sk.bones.map((n) => { const b = new THREE.Bone(); b.name = n; return b; });
  bones.forEach((b, i) => { const p = sk.parent[i]; if (p >= 0) { bones[p].add(b); b.position.copy(heads[i]).sub(heads[p]); } else b.position.copy(heads[i]); });
  const mesh = new THREE.SkinnedMesh(L ? A.geoL : A.geoR, A.mat);
  mesh.add(bones[0]);
  mesh.bind(new THREE.Skeleton(bones, heads.map((h) => new THREE.Matrix4().makeTranslation(-h.x, -h.y, -h.z))), new THREE.Matrix4());
  mesh.frustumCulled = false; mesh.userData.arm = { bones, heads, ax1: sk.ax1.map(ax), ax2: sk.ax2.map(ax), side, P, trig: 0 };
  armPose(mesh); return mesh;
}
function armFingers(u, f, c) {
  for (let k = 0; k < 3; k++) {
    const i = 2 + f * 3 + k, b = u.bones[i];
    b.quaternion.setFromAxisAngle(u.ax1[i], (c[k] || 0) * Math.PI / 180);
    if (k === 0 && c[3]) b.quaternion.premultiply(_aq2.setFromAxisAngle(u.ax2[i], c[3] * Math.PI / 180));
  }
}
function armPose(mesh) {
  const u = mesh.userData.arm, P = u.P, B = u.bones;
  const f = new V3(...P.f).normalize(), n = new V3(...P.n); n.addScaledVector(f, -n.dot(f)).normalize();
  const z = f.clone().negate(), x = new V3().crossVectors(n, z);
  const Qh = new THREE.Quaternion().setFromRotationMatrix(_am.makeBasis(x, n, z));
  const zf = new V3(0, 0, 1).applyQuaternion(Qh), e = new V3(...P.e).normalize();
  const Qf = new THREE.Quaternion().setFromUnitVectors(zf, e).multiply(Qh);
  // 手腕扭太多會把手套擠壞：前臂只跟到 e 的一部分（P.ek，預設全部）
  if (P.ek !== undefined) Qf.slerp(Qh, 1 - P.ek);
  B[0].quaternion.copy(Qf); B[0].position.copy(u.heads[0]).sub(u.heads[1]).applyQuaternion(Qf).add(new V3(...P.w));
  B[1].quaternion.copy(Qf).invert().multiply(Qh);
  for (let fi = 0; fi < 5; fi++) armFingers(u, fi, fi === 1 && P.ct && u.trig > 0 ? P.c[1].map((v, k) => v + ((P.ct[k] ?? v) - v) * u.trig) : P.c[fi]);
}
// 每格：右手食指——開槍時扣扳機、平常伸直放在機匣側面
function gaArmUpdate(g, dt, fire) {
  const r = g.userData.armR; if (!r) return;
  const u = r.userData.arm; if (!u.P.ct) return;
  const t = u.trig + ((fire ? 1 : 0) - u.trig) * Math.min(1, dt * 22);
  if (Math.abs(t - u.trig) > 0.002) { u.trig = t; armFingers(u, 1, u.P.c[1].map((v, k) => v + ((u.P.ct[k] ?? v) - v) * t)); }
}
// 投擲物（程式畫的手榴彈，手上座標 ×1.5）：右手托住彈體、左手放在旁邊；換掉方塊手套
const GA_NADE_HANDS = { r: { w: [0.10, -0.036, 0.0], f: [-1, 0, 0], n: [0, -1, 0], e: [0.5, -0.5, 0.7],   // 掌心朝上托住、四指從左邊包上來
    c: [[10, 30, 25, 20], [55, 65, 40, 0], [58, 68, 40, 0], [60, 70, 42, 0], [62, 72, 44, 0]] },
  l: { w: [-0.085, -0.045, 0.03], f: [0.35, 0.15, -1], n: [-0.8, 0.4, 0], e: [-0.4, -0.6, 0.7],
    c: [[10, 15, 10, 0], [25, 30, 20, 0], [28, 32, 20, 0], [30, 35, 22, 0], [32, 38, 24, 0]] } };
function gaNadeArms() {
  const cs = GA_CS, ct = GA_CT; GA_CS = 1.5; GA_CT = new V3(0, 0, 0);
  for (const k of ['he', 'flash', 'smoke', 'molotov']) {
    const g = VMODELS[k]; if (!g || g.userData.armR) continue;
    for (const m of g.children) if (m.material === VM_MATS.cloth && m !== g.userData.leftArm) { g.remove(m); m.geometry.dispose(); break; }
    const la0 = g.userData.leftArm; g.remove(la0); la0.geometry.dispose();
    const rm = armBuild('r', GA_NADE_HANDS.r), lm = armBuild('l', GA_NADE_HANDS.l), la = new THREE.Group();
    g.add(armGroup(rm)); la.add(armGroup(lm)); g.add(la); g.userData.leftArm = la; g.userData.armR = rm; g.userData.armL = lm;
  }
  GA_CS = cs; GA_CT = ct;
}
window.__armDbg = { GA_MAG_FRAME, GA_GRAB, GA_GUNS, GA_BELT_FRAME, GA_LMG_POSE, armPose: (m) => armPose(m) };   // 測試用（擺姿勢檢查）
function armGroup(mesh) { const o = new THREE.Group(); o.scale.setScalar(GA_CS); o.position.copy(GA_CT); o.add(mesh); return o; }
// ---------- 看得寬的瞄準鏡（朱雀） ----------
// 真的鏡筒從後面看只剩中間一小圈。開鏡時在目鏡口放一片「只寫深度」的圓片：後面的鏡筒內壁、機匣全部不畫，直接看到外面的世界，
// 看得到的圓就跟目鏡一樣大；目鏡口再套一圈 72 段的圓環（模型的圓環看得出稜角），圓內邊緣和鏡外的世界稍微壓暗。一般槍不用這些
const GA_SHADE = { m: null };
function gaRing(r0, r1, n, c0, c1) {   // 平面圓環，內外圈各自的透明度（頂點色 rgba）
  const P = [], K = [], I = []; for (let i = 0; i <= n; i++) { const a = i / n * 6.28319, c = Math.cos(a), s = Math.sin(a); P.push(c * r0, s * r0, 0, c * r1, s * r1, 0); K.push(0, 0, 0, c0, 0, 0, 0, c1); if (i < n) { const k = i * 2; I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 4)); g.setIndex(I); return g;
}
function gaScopeView(g, V) {
  const c = new V3(0, GA_CT.y + V.z * GA_CS, GA_CT.z - V.y * GA_CS), R = V.clear * GA_CS, O = V.ring * GA_CS, grp = new THREE.Group(); grp.position.copy(c); g.add(grp);
  const pts = [[R, -0.010], [R, 0.0006], [R + (O - R) * 0.18, 0.0022], [O - (O - R) * 0.25, 0.0022], [O, 0.0002], [O, -0.016]].map((q) => new THREE.Vector2(q[0], q[1]));
  const rg = new THREE.LatheGeometry(pts, 72); rg.rotateX(Math.PI / 2);
  const ring = new THREE.Mesh(rg, new THREE.MeshStandardMaterial({ color: 0x1b1d20, roughness: 0.52, metalness: 0.25, envMap: VM_ENV, envMapIntensity: 1.0, side: THREE.DoubleSide })); grp.add(ring);
  const hole = new THREE.Mesh(new THREE.CircleGeometry(R * 1.01, 72), new THREE.MeshBasicMaterial({ colorWrite: false })); hole.renderOrder = -10; hole.position.z = 0.0004; hole.visible = false; grp.add(hole);
  const mk = (geo, op) => new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: op, depthWrite: false, toneMapped: false }));
  const vig = mk(gaRing(R * 0.80, R * 1.01, 72, 0, 0.75), 1); vig.position.z = 0.0008; vig.renderOrder = 3; vig.visible = false; grp.add(vig);
  if (!GA_SHADE.m) { GA_SHADE.m = mk(gaRing(1, 40, 72, 1, 1), 0); GA_SHADE.m.frustumCulled = false; GA_SHADE.m.visible = false; vmScene.add(GA_SHADE.m); }
  return { grp, hole, vig, O };
}
const _svP = new V3();
function gaScopeUpdate(g, k) {   // k：開鏡 0–1
  const V = g.userData.scopeView, on = !!V && k > 0.7 && g.visible, m = GA_SHADE.m;
  if (V) { V.hole.visible = V.vig.visible = on; V.vig.material.opacity = clamp((k - 0.7) / 0.3, 0, 1); const d = g.userData.dotM; if (d) { d.material.depthTest = !on; d.renderOrder = on ? 4 : 0; } }
  if (!m) return; m.visible = on;
  if (on) {   // 鏡外壓暗：放在很遠的平面，被槍擋住的地方不會蓋到
    gunRig.updateMatrixWorld(true); V.grp.getWorldPosition(_svP); const D = 4, s = D / Math.max(0.02, -_svP.z); m.position.set(_svP.x * s, _svP.y * s, -D); m.scale.setScalar(V.O * 0.93 * s); m.material.opacity = 0.42 * V.vig.material.opacity;
  }
}
// ---------- 換上：第一人稱、第三人稱各自裝（第一人稱要用到才載） ----------
function gaInstallFP(kind, fp) {
  const C = GA_GUNS[kind]; GA_CS = C.S || GA_S; GA_CT = C.T ? new V3(...C.T) : GA_T;
  const old = VMODELS[kind], muzzle = new V3(0, GA_CT.y, GA_CT.z - C.muzzle * GA_CS);
  const arms = !!(GA_ARM && C.hands);   // 烘焙的手臂載到了：不用程式畫的方塊手套
  const right = arms ? [] : vmRightArm(...C.right), left = arms ? [] : vmLeftArm(...C.left);
  const g = vmAssemble([], [], right, left, [partBox(0.001, 0.001, 0.001, 0, 0, 0, '#000')], new V3(0, 0, 0), muzzle);
  if (arms) {
    const la0 = g.userData.leftArm; g.remove(la0); la0.geometry.dispose();
    const rm = armBuild('r', C.hands.r), lm = armBuild('l', C.hands.l), la = new THREE.Group();
    g.add(armGroup(rm)); la.add(armGroup(lm)); g.add(la); g.userData.leftArm = la; g.userData.armR = rm; g.userData.armL = lm;
  }
  const mat = gaVmMat(fp.body.mat); mat.userData.bright = C.bright || 1; GUNASSET.mats.push(mat);   // 手槍離鏡頭近、在畫面下緣偏暗：亮一點 if (kind === 'rifle') GUNASSET.mat = mat;
  const body = new THREE.Mesh(gaToVM(fp.body.geo), mat); body.userData.gunBody = true; body.onBeforeRender = gaTintSync; body.name = 'gaBody'; g.add(body);
  const mag = g.userData.mag; mag.geometry.dispose(); const magGeo0 = arms ? fp.mag.geo.clone() : null; mag.geometry = gaToVM(fp.mag.geo); mag.material = mat; mag.position.set(0, 0, 0); g.userData.magY = 0;
  if (arms) { g.userData.grab = gaGrabPoses(kind, magGeo0); g.userData.rock = C.rock ? { y: GA_CT.y + C.rock[1] * GA_CS, z: GA_CT.z - C.rock[0] * GA_CS, a: C.rock[2] } : null; }
  if (fp.bolt) {   // 拉機柄（栓動）：繞槍膛軸轉、往後拉，55-weapon 的 vmBoltCycle 每發之後動一次
    const bg = gaToVM(fp.bolt.geo); bg.translate(0, -GA_CT.y, 0);
    const bo = new THREE.Mesh(bg, mat); bo.position.set(0, GA_CT.y, 0); bo.userData.gunBody = true; g.add(bo);
    if (C.slide) { g.userData.slide = bo; bo.userData.travel = C.slide * GA_CS; }   // 手槍：滑套
    else if (C.charge) { g.userData.charge = bo; bo.userData.travel = C.charge * GA_CS; bo.userData.still = !!C.still; }   // 跟著槍機走的拉機柄
    else if (C.pump) { g.userData.pump = bo; bo.userData.travel = C.pump * GA_CS; }   // 霰彈槍：泵動護木
    else g.userData.bolt = bo; }
  if (fp.cover) {   // 上蓋：繞前面的鉸鏈轉
    const hy = GA_CT.y + C.cover.z * GA_CS, hz = GA_CT.z - C.cover.y * GA_CS, cg = gaToVM(fp.cover.geo); cg.translate(0, -hy, -hz);
    const cm = new THREE.Mesh(cg, mat); cm.position.set(0, hy, hz); cm.userData.gunBody = false; g.add(cm); g.userData.cover = cm; }
  if (fp.belt) {   // 彈鏈：一發的模型排成一串
    const B = C.belt, bg = fp.belt.geo; bg.translate(B.x0, 0, 0); bg.scale(GA_CS, GA_CS, GA_CS); bg.computeBoundingSphere();
    const im = new THREE.InstancedMesh(bg, mat, B.n); im.frustumCulled = false; g.add(im);
    const pts = B.path.map((q) => [q[0] * GA_CS, q[1] * GA_CS + GA_CT.y]), len = [0]; for (let i = 1; i < pts.length; i++) len.push(len[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    g.userData.belt = { im, pts, len, L: len[len.length - 1] - B.end * GA_CS, pitch: B.pitch * GA_CS, z: GA_CT.z - B.y * GA_CS, n: B.n, key: '' }; gaBeltSet(g.userData.belt, B.n, 0, 1); }
  if (fp.lens) { const lm = new THREE.MeshStandardMaterial({ color: 0x0b1316, metalness: 0.1, roughness: 0.03, envMap: VM_ENV, envMapIntensity: 1.6, transparent: true, opacity: 0.14, depthWrite: false });
    const l = new THREE.Mesh(gaToVM(fp.lens.geo), lm); l.renderOrder = 2; g.add(l); }
  if (fp.dot) { const dm = new THREE.Mesh(gaToVM(fp.dot.geo), new THREE.MeshBasicMaterial({ color: C.dotCol || 0xff2a14, toneMapped: !!C.dotCol, side: THREE.DoubleSide })); g.add(dm); g.userData.dotM = dm; }
  if (C.scopeView) g.userData.scopeView = gaScopeView(g, C.scopeView);
  g.userData.ga = true; const tris = gaTris(fp.body.geo) + gaTris(fp.mag.geo) + (fp.bolt ? gaTris(fp.bolt.geo) : 0) + (fp.cover ? gaTris(fp.cover.geo) : 0) + (fp.belt ? gaTris(fp.belt.geo) * C.belt.n : 0) + (fp.lens ? gaTris(fp.lens.geo) : 0) + (fp.dot ? gaTris(fp.dot.geo) : 0);
  VMODELS[kind] = g; gunRig.remove(old);
  if (gun === old) { gun = g; g.visible = true; g.add(flash); flash.position.copy(muzzle); }
  // 開鏡：瞄點（紅點／全像環）對到畫面中心（開鏡時槍會往上抬 0.05 弧度，一起算進去）
  const a = C.adsTilt ?? 0.05, dotY = GA_CT.y + C.sight[0] * GA_CS, dotZ = GA_CT.z - C.sight[1] * GA_CS; g.userData.adsTilt = a; g.userData.adsSq = C.adsSq; g.userData.flashZ = C.flashZ;
  VM_POS[kind] = [C.hip ? new V3(...C.hip) : VM_POS[kind][0], new V3(0, -(dotY * Math.cos(a) - dotZ * Math.sin(a)), C.adsZ || -0.27)];
  if (window.ARMORY_READY) { applyStickers(g); if (ARM.open) armPreviewPrep(); }
  GUNASSET.guns[kind] = Object.assign(GUNASSET.guns[kind] || {}, { tris }); if (kind === 'rifle') GUNASSET.tris.fp = tris;
}
// 第三人稱：同一個「槍口對齊」的換算（60-bots 的 BOT_GUNS），手的握點跟著第一人稱的手
function gaInstallTP(kind, tp) {
  const C = GA_GUNS[kind]; GA_CS = C.S || GA_S; GA_CT = C.T ? new V3(...C.T) : GA_T;
  const muzzle = new V3(0, GA_CT.y, GA_CT.z - C.muzzle * GA_CS);
  const K = 0.72, bm = BOT_GUNS[kind].muzzle.clone(), mz = new V3(...C.oldMz);
  const mapP = (x, y, z) => [bm.x + (x - mz.x) * K, bm.y + (y - mz.y) * K, bm.z + (z - mz.z) * K + (C.botDz || 0)];
  const oldGeo = BOT_GUNS[kind].geo, ng = gaBotGeo(tp.body, mapP);
  BOT_GUNS[kind].geo = ng; BOT_GUNS[kind].muzzle = new V3(...mapP(muzzle.x, muzzle.y, muzzle.z));
  HAND_T[kind] = [mapP(...C.right), mapP(...(C.botLeft || C.left))];
  for (const b of bots) if (b.gunM && b.gunM.geometry === oldGeo) { b.gunM.geometry = ng; b.fl.position.copy(BOT_GUNS[kind].muzzle); }
  // 地上：貼圖版（置中）
  const dg = tp.body.geo.clone(); dg.scale(GA_CS * K, GA_CS * K, GA_CS * K); dg.computeBoundingBox(); const c = new V3(); dg.boundingBox.getCenter(c); dg.translate(-c.x, -c.y, -c.z);   // 跟原本地上的槍一樣大（1.08 倍真實尺寸）
  _dropGeo[kind] = dg;
  GA_DROP_MAT[kind] = new THREE.MeshLambertMaterial({ map: tp.body.mat.base, color: 0xffffff });
  for (const d of DROPS) if (d.def && d.def.id === kind) { d.mesh.geometry = dg; d.mesh.material.dispose(); d.mesh.material = gaDropMat(kind); }
  GUNASSET.guns[kind] = Object.assign(GUNASSET.guns[kind] || {}, { tp: gaTris(tp.body.geo) }); if (kind === 'rifle') GUNASSET.tris.tp = gaTris(tp.body.geo);
}
// ---------- 彈鏈供彈 ----------
const _bm = new THREE.Matrix4(), _bq = new THREE.Quaternion(), _bp = new V3(), _b1 = new V3(1, 1, 1), _bz = new V3(0, 0, 1);
// n：還剩幾發；shift：這一發往前走了多少（0＝剛打完、1＝走到定位）；front：彈鏈鋪到哪（換彈時從彈箱那頭往前長，1＝到膛）
function gaBeltSet(B, n, shift, front) {
  const key = n + '|' + shift.toFixed(2) + '|' + front.toFixed(3); if (key === B.key) return; B.key = key;
  let k = 0;
  for (let i = 0; i < Math.min(B.n, n); i++) {
    const s = B.L - (i + 1 - shift) * B.pitch; if (s < 0 || s > B.L * front + 1e-6) continue;
    let j = 1; while (j < B.len.length - 1 && B.len[j] < s) j++;
    const a = B.pts[j - 1], b = B.pts[j], t = (s - B.len[j - 1]) / (B.len[j] - B.len[j - 1]);
    _bq.setFromAxisAngle(_bz, Math.atan2(b[1] - a[1], b[0] - a[0]));
    B.im.setMatrixAt(k++, _bm.compose(_bp.set(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, B.z), _bq, _b1));
  }
  B.im.count = k; B.im.visible = k > 0; B.im.instanceMatrix.needsUpdate = true;
}
// ---------- 換彈的手（有彈匣的槍）：p 是插彈匣那段的進度 0–1，q 是整段（打光時後面還有拉槍機） ----------
// 0–0.12 手伸過去握住 → 0.12–0.32 連彈匣一起拿走 → 0.32–0.45 畫面外換新的 → 0.45–0.58 插回去 → 0.58–0.72 手掌拍底板（轉進去的彈匣沒有）→ 回護木。
// 握著的時候左手整隻跟彈匣用同一個剛體變換，所以手指不會滑掉
const _rz = (x, a, b) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
function magOff(g, k) {   // k：0 裝好、1 拿走
  const U = g.userData, m = U.mag, R = U.rock;
  if (R) { const a = R.a * _rz(k, 0, 0.45), d = _rz(k, 0.3, 1), c = Math.cos(a), s = Math.sin(a);   // 繞前卡榫轉：底部往前甩、再往左下拿走
    m.rotation.x = a; m.position.set(-0.05 * d, R.y - (R.y * c - R.z * s) - 0.36 * d, R.z - (R.y * s + R.z * c) + 0.02 * d); }
  else { m.rotation.x = 0; m.position.set(0, U.magY - 0.32 * k * (U.magY === 0 ? 1 : 1), 0); }
}
function vmMagHands(g, p, q) {
  const U = g.userData, G = U.grab, mag = U.mag, la = U.leftArm, L = U.armL, rest = L.userData.arm.P; U.grabOn = true;
  const k = p < 0.12 ? 0 : p < 0.32 ? Math.pow((p - 0.12) / 0.2, 1.6) : p < 0.45 ? 1 : p < 0.58 ? 1 - _rz(p, 0.45, 0.58) : 0;
  magOff(g, k); mag.visible = !(p > 0.33 && p < 0.44);
  const held = p >= 0.12 && p < 0.58; la.rotation.x = held ? mag.rotation.x : 0; if (held) la.position.copy(mag.position); else la.position.set(0, 0, 0);
  if (p > 0.32 && p < 0.45) { const s = Math.sin((p - 0.32) / 0.13 * Math.PI); la.position.y -= 0.1 * s; la.position.x -= 0.05 * s; }   // 去拿新的
  // 打光：左手勾拉機柄／滑套，或右手去拉（虎賁）
  let ra = 0, pull = 0; if (W.reloadEmpty && G.pull) { ra = _rz(q, 0.77, 0.83) - _rz(q, 0.93, 0.99); pull = q < 0.89 ? _rz(q, 0.835, 0.885) : 1 - clamp((q - 0.89) / 0.018, 0, 1); }
  const right = G.rack && G.rack.hand === 'right';
  if (p < 0.12) armPoseMix(L, rest, G.hold, _rz(p, 0, 0.11)); else if (p < 0.58) armPoseMix(L, G.hold, G.hold, 0);
  else if (!U.rock && p < 0.7) { armPoseMix(L, G.hold, G.palm, _rz(p, 0.58, 0.64)); la.position.y -= 0.05 * Math.sin(_rz(p, 0.6, 0.69) * Math.PI); }
  else if (!right && ra > 0) armPoseMix(L, rest, G.pull, ra);
  else {
    armPoseMix(L, U.rock ? G.hold : G.palm, rest, _rz(p, U.rock ? 0.62 : 0.7, U.rock ? 0.8 : 0.86));
  }
  if (W.slap && !U.rock) gunRig.position.y += Math.sin(clamp((p - 0.68) / 0.06, 0, 1) * Math.PI) * 0.012;
  if (U.rock) gunRig.rotation.x -= 0.05 * Math.sin(clamp((p - 0.53) / 0.08, 0, 1) * Math.PI);   // 卡進去的那一下
  if (ra > 0) {
    const K = G.rack.rig || (right ? GA_RACK_R : GA_RACK_RIG), r = gunRig.rotation, o = gunRig.position; r.x += ra * K[0]; r.y += ra * K[1]; r.z += ra * K[2]; o.x += ra * K[3]; o.y += ra * K[4]; o.z += ra * K[5];
    const bk = pull * (right ? U.charge.userData.travel : G.rack.back * U.armL.parent.scale.x);
    if (right) { armPoseMix(U.armR, U.armR.userData.arm.P, G.pull, ra); U.armR.position.z = bk / U.armR.parent.scale.x; U.charge.position.z = bk;
      gunRig.position.z += pull * 0.012; U.armRon = true; }
    else { la.position.z = bk; if (U.slide) U.slide.position.z = pull * U.slide.userData.travel; if (G.rack.chg && U.charge) U.charge.position.z = bk; gunRig.position.z += pull * 0.012;  }
  } else if (U.armRon) { armPose(U.armR); U.armR.position.z = 0; U.armRon = false; }
}
function vmMagRest(g) {
  const U = g.userData; U.grabOn = false; U.mag.rotation.x = 0; U.mag.position.set(0, U.magY, 0); U.mag.visible = true; U.leftArm.rotation.x = 0; U.leftArm.position.set(0, 0, 0); armPose(U.armL);
  if (U.armRon) { armPose(U.armR); U.armR.position.z = 0; U.armRon = false; }
}
const _mixA = { w: [0, 0, 0], f: [0, 0, 0], n: [0, 0, 0], e: [0, 0, 0], c: [[], [], [], [], []] };
function armPoseMix(mesh, A, B, k) {
  const m = _mixA; for (const q of ['w', 'f', 'n', 'e']) for (let i = 0; i < 3; i++) m[q][i] = A[q][i] + (B[q][i] - A[q][i]) * k;
  for (let f = 0; f < 5; f++) for (let i = 0; i < 4; i++) m.c[f][i] = (A.c[f][i] || 0) + ((B.c[f][i] || 0) - (A.c[f][i] || 0)) * k;
  const u = mesh.userData.arm, P = u.P; u.P = m; armPose(mesh); u.P = P;
}
// 每格：開火時彈鏈前進；換彈：開蓋 → 拿下彈箱 → 換上新的 → 鋪彈鏈 → 關蓋（左手跟著走）
function vmBelt(g, dt) {
  const U = g.userData, B = U.belt, cov = U.cover, mag = U.mag, re = W.reloadT > 0, q = re ? 1 - W.reloadT / reloadDur() : 0;
  if (U.magX === undefined) { U.magX = mag.position.x; U.magZ = mag.position.z; }
  mag.position.x = U.magX; mag.position.z = U.magZ;
  const seg = (a, b) => { const t = clamp((q - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  if (re) {
    const tilt = seg(0, 0.08) - seg(0.92, 1), slap = Math.sin(clamp((q - 0.885) / 0.05, 0, 1) * Math.PI), set = Math.sin(clamp((q - 0.555) / 0.04, 0, 1) * Math.PI);
    // 槍往右轉、往右倒一點：左邊的彈鏈和掀開的上蓋都看得到
    const F = GA_BELT_FRAME;
    gunRig.rotation.x += tilt * F[0]; gunRig.rotation.y += tilt * F[1]; gunRig.rotation.z += tilt * F[2]; gunRig.position.x += tilt * F[3]; gunRig.position.y += tilt * F[4] - slap * 0.014 + set * 0.01; gunRig.position.z += tilt * F[5];
  }
  const lm = U.armL;
  if (lm && (re || U.beltRe)) {   // 左手沿時間軸走
    const T = GA_GUNS[WP.id] && GA_GUNS[WP.id].track || GA_BELT_TRACK, rest = lm.userData.arm.P, pose = (n) => (n === 'rest' ? rest : GA_LMG_POSE[n]);
    let i = 1; while (i < T.length - 1 && T[i][0] < q) i++;
    const t = clamp((q - T[i - 1][0]) / (T[i][0] - T[i - 1][0]), 0, 1), k = t * t * (3 - 2 * t);
    if (re) armPoseMix(lm, pose(T[i - 1][1]), pose(T[i][1]), k); else armPose(lm);
  }
  // 彈箱跟著手：拿走（0.27→0.36）、裝上（0.44→0.56）
  let off = 0; if (re) { off = q < 0.4 ? seg(0.27, 0.36) : 1 - seg(0.44, 0.56); mag.position.y = U.magY - off * 0.45; mag.position.x = U.magX - off * 0.13; mag.position.z = U.magZ + off * 0.18; mag.visible = off < 0.999; }
  if (cov) cov.rotation.x = -GA_GUNS[WP.id].cover.open * (re ? seg(0.085, 0.16) - seg(0.84, 0.90) : 0);
  if (B) {
    if (!re) gaBeltSet(B, W.ammo, Math.min(1, W.since / 0.06), 1);
    else if (q < 0.27) gaBeltSet(B, W.ammo, 1, 1); else if (q < 0.60) gaBeltSet(B, 0, 1, 0); else gaBeltSet(B, 99, 1, 0.3 + 0.7 * seg(0.64, 0.79));
  }
  U.beltRe = re;
}
// 地上的槍：每把一份材質（removeDrop 會 dispose），貼圖共用；調亮一點（地上的槍太暗看不到）
function gaDropMat(kind) { const m = GA_DROP_MAT[kind].clone(); m.color.setRGB(2.2, 2.15, 2.1); return m; }
// ---------- 載入：要用到才載（9 把槍全部先載要 9 MB 以上） ----------
// 順序：手臂＋手上這把 → 手槍、全部第三人稱（小，機器人和地上要用）→ 其他第一人稱等閒下來一把一把載。
// gaNeed(kind)：現在就要這把的第一人稱（換槍、買槍、武器點放了這把、軍械庫看這把都會叫）；載不到 15 秒後再叫才會重試，期間用程式畫的版本
const GA_VER = '__GA_VER__', gaUrl = (n) => `assets/guns/${n}.glb${GA_VER[n] ? '?v=' + GA_VER[n] : ''}`;   // 建置時填入每個檔的內容雜湊
const GA_ST = {}; let gaArms = null, gaQuick = 0;
function gaLoadPart(kind, part) {
  if (!GA_GUNS[kind] || window.__GA_OFF || GUNASSET.state === 'idle') return Promise.resolve(false);
  const key = kind + '_' + part, st = GA_ST[key]; if (st && (st.ok !== false || performance.now() - st.at < 15000)) return st.p;
  const o = GA_ST[key] = { ok: null, at: performance.now(), p: null };
  o.p = (async () => {
    try {
      if (part === 'fp') await gaArms;
      const m = await gaLoadGLB(gaUrl(key));
      if (!m.body || (part === 'fp' && !m.mag)) throw new Error(key + ': missing nodes');
      (part === 'fp' ? gaInstallFP : gaInstallTP)(kind, m); return (o.ok = true);
    } catch (e) { o.at = performance.now(); GUNASSET.err += (GUNASSET.err ? '; ' : '') + String(e && e.message || e); return (o.ok = false); }
  })();
  return o.p;
}
function gaNeed(kind) { return gaLoadPart(kind, 'fp'); }
function gaNeedTP(kind) { return gaLoadPart(kind, 'tp'); }
const gaIdle = () => new Promise((r) => { const f = () => (typeof requestIdleCallback === 'function' ? requestIdleCallback(() => r(), { timeout: 1500 }) : setTimeout(r, 200)); if (gaQuick) r(); else setTimeout(f, 250); });
async function gaStart() {
  if (GUNASSET.state !== 'idle' || typeof fetch === 'undefined' || location.protocol === 'about:') return;
  GUNASSET.state = 'loading'; const t0 = performance.now(), kinds = Object.keys(GA_GUNS);
  gaQuick = window.__STRIKE_TEST ? 1 : 0;   // 測試頁不用等閒置
  // 手臂先載（每把槍裝的時候要用）；失敗就用程式畫的手
  gaArms = (window.__ARMS_OFF ? Promise.reject(new Error('off')) : gaLoadGLB(gaUrl('arms'))).then(armPrep).then(gaNadeArms).catch((e) => { GUNASSET.err += (GUNASSET.err ? '; ' : '') + 'arms: ' + String(e && e.message || e); });
  window.GA_LAZY = true;
  await gaNeed(WP.vm); GUNASSET.firstMs = Math.round(performance.now() - t0); GUNASSET.firstKb = Math.round(GUNASSET.bytes / 1024);
  await Promise.all([gaNeed('pistol')].concat(kinds.map(gaNeedTP)));
  const save = navigator.connection && navigator.connection.saveData;   // 開了省流量：只載用到的
  if (!save) for (const k of kinds) { await gaIdle(); await gaNeed(k); }
  const ok = kinds.some((k) => GA_ST[k + '_fp'] && GA_ST[k + '_fp'].ok);
  GUNASSET.state = ok ? 'ok' : 'fallback'; GUNASSET.ms = Math.round(performance.now() - t0);
  // 叫離線快取把這次載過的都收好（從瀏覽器快取拿，不會重新下載）
  if (navigator.serviceWorker && navigator.serviceWorker.controller) navigator.serviceWorker.controller.postMessage({ t: 'warm', list: kinds.flatMap((k) => [gaUrl(k + '_fp'), gaUrl(k + '_tp')]).concat(gaUrl('arms')) });
}
if (!window.__GA_OFF) gaStart();
