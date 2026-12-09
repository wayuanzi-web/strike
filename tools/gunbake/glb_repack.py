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
    if res == 0: continue                       # keep as exported
    pic = Image.open(io.BytesIO(raw)).convert('RGB')
    if pic.size[0] > res: pic = pic.resize((res, res), Image.LANCZOS)
    o = io.BytesIO(); pic.save(o, 'JPEG', quality=q, optimize=True, subsampling=1 if r == 'nrm' else 2)
    new_imgs[im['bufferView']] = o.getvalue(); im['mimeType'] = 'image/jpeg'
    print(f'image {i} {r}: {len(raw) // 1024} KB -> {len(o.getvalue()) // 1024} KB at {pic.size[0]}')
out = bytearray()
for k, bv in enumerate(J['bufferViews']):
    raw = new_imgs.get(k)
    if raw is None: raw = B[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
    while len(out) % 4: out.append(0)
    bv['byteOffset'] = len(out); bv['byteLength'] = len(raw); out += raw
while len(out) % 4: out.append(0)
J['buffers'] = [{'byteLength': len(out)}]
js = json.dumps(J, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
glb = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + bytes(out)
open(dst, 'wb').write(glb); print(dst, len(glb) // 1024, 'KB')
