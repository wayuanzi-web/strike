"""Re-encode the textures inside a GLB (smaller download) and rebuild the binary chunk.
python3 glb_repack.py in.glb out.glb [--base 2048:85] [--orm 1024:85] [--nrm 2048:82]
Images are identified by their material slot (baseColor / metallicRoughness / occlusion / normal)."""
import sys, json, struct, io
from PIL import Image

A = sys.argv[1:]
src, dst = A[0], A[1]
def opt(k, d):
    if k in A:
        r, q = A[A.index(k) + 1].split(':'); return int(r), int(q)
    return d
FMT = opt("--fmt", None) if False else (A[A.index("--fmt") + 1] if "--fmt" in A else "jpeg")
QUANT = "--quant" in A
GRADE = float(A[A.index("--grade") + 1]) if "--grade" in A else 1.0   # base colour: compress unsaturated values above the anodise floor
SPEC = {'base': opt('--base', (2048, 85)), 'orm': opt('--orm', (1024, 85)), 'nrm': opt('--nrm', (2048, 82))}

data = open(src, 'rb').read()
assert data[:4] == b'glTF'
off = 12; J = B = None
while off < len(data):
    ln, ty = struct.unpack_from('<II', data, off)
    if ty == 0x4E4F534A: J = json.loads(data[off + 8: off + 8 + ln])
    elif ty == 0x004E4942: B = data[off + 8: off + 8 + ln]
    off += 8 + ln
role = {}
for m in J.get('materials', []):
    pb = m.get('pbrMetallicRoughness', {})
    for key, r in (('baseColorTexture', 'base'), ('metallicRoughnessTexture', 'orm')):
        if key in pb: role[J['textures'][pb[key]['index']]['source']] = r
    if 'occlusionTexture' in m: role.setdefault(J['textures'][m['occlusionTexture']['index']]['source'], 'orm')
    if 'normalTexture' in m: role[J['textures'][m['normalTexture']['index']]['source']] = 'nrm'
new_imgs = {}
for i, im in enumerate(J.get('images', [])):
    bv = J['bufferViews'][im['bufferView']]; raw = B[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
    r = role.get(i)
    if r is None: continue
    res, q = SPEC[r]
    if res == 0 and FMT != 'webp' and not (r == 'base' and GRADE != 1.0): continue      # keep as exported
    pic = Image.open(io.BytesIO(raw)).convert('RGB')
    if r == 'base' and GRADE != 1.0:
        import numpy as _np
        a = _np.asarray(pic).astype(_np.float64) / 255; lin = _np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
        mx = lin.max(-1, keepdims=True); mn = lin.min(-1, keepdims=True); keep = _np.clip(((mx - mn) / _np.maximum(mx, 1e-4) - 0.25) / 0.15, 0, 1)
        L = lin.mean(-1, keepdims=True); dark = 0.028
        comp = _np.where(L > dark, (dark + (L - dark) * GRADE) / _np.maximum(L, 1e-5), 1.0); lin = lin * (keep + (1 - keep) * comp)
        a = _np.where(lin <= 0.0031308, lin * 12.92, 1.055 * _np.power(_np.clip(lin, 0, 1), 1 / 2.4) - 0.055)
        pic = Image.fromarray(_np.clip(a * 255 + 0.5, 0, 255).astype(_np.uint8))
    if res and pic.size[0] > res: pic = pic.resize((res, res), Image.LANCZOS)
    o = io.BytesIO()
    if FMT == 'webp': pic.save(o, 'WEBP', quality=q, method=6)
    else: pic.save(o, 'JPEG', quality=q, optimize=True, subsampling=1 if r == 'nrm' else 2)
    new_imgs[im['bufferView']] = o.getvalue(); im['mimeType'] = 'image/webp' if FMT == 'webp' else 'image/jpeg'
    print(f'image {i} {r}: {len(raw) // 1024} KB -> {len(o.getvalue()) // 1024} KB at {pic.size[0]}')
# geometry quantization (read by 79-gunasset's GLB reader): POSITION int16 + accessor extras q=[offset xyz, scale xyz],
# NORMAL int8, TEXCOORD_0 uint16 (all 'normalized'), TANGENT dropped (the game derives the tangent frame per pixel)
import numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
if QUANT:
    for mesh in J['meshes']:
        for pr in mesh['primitives']:
            at = pr['attributes']
            def get(i):
                a = J['accessors'][i]; bv = J['bufferViews'][a['bufferView']]; o0 = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
                return np.frombuffer(B, CT[a['componentType']], a['count'] * NC[a['type']], o0).reshape(a['count'], NC[a['type']]).astype(np.float64), a
            def put(a, arr, ct):
                new_imgs[('acc', id(a))] = arr.tobytes(); J['bufferViews'].append({'buffer': 0, 'byteLength': 0, '_key': ('acc', id(a))})
                a['bufferView'] = len(J['bufferViews']) - 1; a['byteOffset'] = 0; a['componentType'] = ct; a['normalized'] = True
                a.pop('min', None); a.pop('max', None)
            P, a = get(at['POSITION']); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; h = np.maximum((hi - lo) / 2, 1e-6)
            put(a, np.round((P - c) / h * 32767).astype(np.int16), 5122); a['extras'] = {'q': list(map(float, c)) + list(map(float, h))}
            if 'NORMAL' in at: N, a = get(at['NORMAL']); put(a, np.round(np.clip(N, -1, 1) * 127).astype(np.int8), 5120)
            if 'TEXCOORD_0' in at: T, a = get(at['TEXCOORD_0']); put(a, np.round(np.clip(T, 0, 1) * 65535).astype(np.uint16), 5123)
            at.pop('TANGENT', None)
    used = set()
    for mesh in J['meshes']:
        for pr in mesh['primitives']:
            for i in list(pr['attributes'].values()) + ([pr['indices']] if 'indices' in pr else []): used.add(J['accessors'][i]['bufferView'])
    for im in J.get('images', []): used.add(im['bufferView'])
out = bytearray()
for k, bv in enumerate(J['bufferViews']):
    raw = new_imgs.get(bv.pop('_key', None)) if '_key' in bv else new_imgs.get(k)
    if QUANT and k not in used: raw = b''
    if raw is None: raw = B[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
    while len(out) % 4: out.append(0)
    bv['byteOffset'] = len(out); bv['byteLength'] = len(raw); out += raw
while len(out) % 4: out.append(0)
J['buffers'] = [{'byteLength': len(out)}]
js = json.dumps(J, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
glb = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + bytes(out)
open(dst, 'wb').write(glb); print(dst, len(glb) // 1024, 'KB')
