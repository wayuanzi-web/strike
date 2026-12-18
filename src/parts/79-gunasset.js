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
  pistol: { r: GA_PRH(-0.058, -0.0156), l: GA_PLH(-0.058, -0.0156) }, deagle: { r: GA_PRH(-0.0668, -0.0101), l: GA_PLH(-0.0668, -0.0101) } };
for (const k in GA_HANDS) GA_GUNS[k].hands = GA_HANDS[k];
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
window.__armDbg = { GA_GUNS, armPose: (m) => armPose(m) };   // 測試用（擺姿勢檢查）
function armGroup(mesh) { const o = new THREE.Group(); o.scale.setScalar(GA_CS); o.position.copy(GA_CT); o.add(mesh); return o; }
// ---------- 換上 ----------
function gaInstall(kind, fp, tp) {
  const C = GA_GUNS[kind]; GA_CS = C.S || GA_S; GA_CT = C.T ? new V3(...C.T) : GA_T;
  // 第一人稱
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
  const mag = g.userData.mag; mag.geometry.dispose(); mag.geometry = gaToVM(fp.mag.geo); mag.material = mat; mag.position.set(0, 0, 0); g.userData.magY = 0;
  if (fp.bolt) {   // 拉機柄（栓動）：繞槍膛軸轉、往後拉，55-weapon 的 vmBoltCycle 每發之後動一次
    const bg = gaToVM(fp.bolt.geo); bg.translate(0, -GA_CT.y, 0);
    const bo = new THREE.Mesh(bg, mat); bo.position.set(0, GA_CT.y, 0); bo.userData.gunBody = true; g.add(bo);
    if (C.slide) { g.userData.slide = bo; bo.userData.travel = C.slide * GA_CS; }   // 手槍：滑套
    else if (C.pump) { g.userData.pump = bo; bo.userData.travel = C.pump * GA_CS; }   // 霰彈槍：泵動護木
    else g.userData.bolt = bo; }
  if (fp.lens) { const lm = new THREE.MeshStandardMaterial({ color: 0x0b1316, metalness: 0.1, roughness: 0.03, envMap: VM_ENV, envMapIntensity: 1.6, transparent: true, opacity: 0.14, depthWrite: false });
    const l = new THREE.Mesh(gaToVM(fp.lens.geo), lm); l.renderOrder = 2; g.add(l); }
  if (fp.dot) g.add(new THREE.Mesh(gaToVM(fp.dot.geo), new THREE.MeshBasicMaterial({ color: 0xff2a14, toneMapped: false, side: THREE.DoubleSide })));
  g.userData.ga = true; const tris = gaTris(fp.body.geo) + gaTris(fp.mag.geo) + (fp.bolt ? gaTris(fp.bolt.geo) : 0) + (fp.lens ? gaTris(fp.lens.geo) : 0) + (fp.dot ? gaTris(fp.dot.geo) : 0);
  VMODELS[kind] = g; gunRig.remove(old);
  if (gun === old) { gun = g; g.visible = true; g.add(flash); flash.position.copy(muzzle); }
  // 開鏡：瞄點（紅點／全像環）對到畫面中心（開鏡時槍會往上抬 0.05 弧度，一起算進去）
  const a = C.adsTilt ?? 0.05, dotY = GA_CT.y + C.sight[0] * GA_CS, dotZ = GA_CT.z - C.sight[1] * GA_CS; g.userData.adsTilt = a;
  VM_POS[kind] = [C.hip ? new V3(...C.hip) : VM_POS[kind][0], new V3(0, -(dotY * Math.cos(a) - dotZ * Math.sin(a)), C.adsZ || -0.27)];
  // 第三人稱：同一個「槍口對齊」的換算（60-bots 的 BOT_GUNS），手的握點跟著第一人稱的手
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
  if (window.ARMORY_READY) applyStickers(g);
  GUNASSET.guns[kind] = { tris, tp: gaTris(tp.body.geo) };
  if (kind === 'rifle') { GUNASSET.tris.fp = tris; GUNASSET.tris.tp = gaTris(tp.body.geo); }
}
// 地上的槍：每把一份材質（removeDrop 會 dispose），貼圖共用；調亮一點（地上的槍太暗看不到）
function gaDropMat(kind) { const m = GA_DROP_MAT[kind].clone(); m.color.setRGB(2.2, 2.15, 2.1); return m; }
async function gaStart() {
  if (GUNASSET.state !== 'idle' || typeof fetch === 'undefined' || location.protocol === 'about:') return;
  GUNASSET.state = 'loading'; const t0 = performance.now();
  // 每把槍各自載、各自換；有一把失敗就只有那把留著程式畫的版本
  // 手臂先載（每把槍裝的時候要用）；失敗就用程式畫的手
  const armsP = (window.__ARMS_OFF ? Promise.reject(new Error('off')) : gaLoadGLB('assets/guns/arms.glb')).then(armPrep).then(gaNadeArms).catch((e) => { GUNASSET.err += (GUNASSET.err ? '; ' : '') + 'arms: ' + String(e && e.message || e); });
  const one = async (kind) => {
    try {
      await armsP;
      const [fp, tp] = await Promise.all([gaLoadGLB(`assets/guns/${kind}_fp.glb`), gaLoadGLB(`assets/guns/${kind}_tp.glb`)]);
      if (!fp.body || !fp.mag || !tp.body) throw new Error(kind + ': missing nodes');
      gaInstall(kind, fp, tp); return true;
    } catch (e) { GUNASSET.err += (GUNASSET.err ? '; ' : '') + String(e && e.message || e); return false; }
  };
  const ok = await Promise.all(Object.keys(GA_GUNS).map(one));
  GUNASSET.state = ok.some(Boolean) ? 'ok' : 'fallback'; GUNASSET.ms = Math.round(performance.now() - t0);
}
if (!window.__GA_OFF) gaStart();
