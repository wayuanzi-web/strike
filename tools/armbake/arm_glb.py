"""把烘好的手臂寫成遊戲讀的 GLB（自己寫，不經過 Blender 的匯出器）：
一個網格 'arm'（右手；左手在遊戲裡鏡射），屬性 POSITION（int16 量化＋extras.q）、NORMAL（int8）、TEXCOORD_0（uint16）、
JOINTS_0（uint8×4）、WEIGHTS_0（uint8×4 正規化）、索引 uint16；材質：底色、ORM（R=AO G=粗糙 B=金屬）、法線（OpenGL +Y）都是 WebP；
骨架放在 json.extras.arm：骨頭名、父骨頭、綁定時頭的位置（所有骨頭綁定時都不轉）、彎曲軸 ax1／ax2（綁定座標）。
用法：python3 arm_glb.py arm_geo.npz arm_src.npz tex_dir out.glb"""
import sys, json, struct, io
import numpy as np
from PIL import Image

GEO, SRC, TEX, OUT = sys.argv[1:5]
G = np.load(GEO); S = np.load(SRC)
V, N, UV, F, J4, W4 = G['V'], G['N'], G['UV'], G['F'], G['J4'], G['W4']
bin_ = bytearray(); views = []; accs = []


def add_view(b, target=None):
    while len(bin_) % 4: bin_.append(0)
    off = len(bin_); bin_.extend(b); v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(b)}
    if target: v['target'] = target
    views.append(v); return len(views) - 1


def add_acc(arr, ctype, typ, norm=False, target=34962, extras=None, minmax=False):
    vi = add_view(arr.tobytes(), target); a = {'bufferView': vi, 'componentType': ctype, 'count': int(arr.shape[0]), 'type': typ}
    if norm: a['normalized'] = True
    if extras: a['extras'] = extras
    if minmax: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    accs.append(a); return len(accs) - 1


c = (V.max(0) + V.min(0)) / 2; r = (V.max(0) - V.min(0)) / 2 * 1.0001
qp = np.round((V - c) / r * 32767).astype(np.int16)
qn = np.round(N / np.linalg.norm(N, axis=1, keepdims=True) * 127).astype(np.int8)
qn4 = np.zeros((len(qn), 4), np.int8); qn4[:, :3] = qn        # glTF 要求頂點屬性 4 位元組對齊：int8×3 用 stride 4
uv = np.clip(np.round(UV * [1, -1] + [0, 1], 6), 0, 1); quv = np.round(uv * 65535).astype(np.uint16)
w8 = np.round(W4 * 255).astype(np.int32); w8[:, 0] += 255 - w8.sum(1); w8 = w8.astype(np.uint8)
attrs = {
    'TEXCOORD_0': add_acc(quv, 5123, 'VEC2', True),
    'JOINTS_0': add_acc(J4.astype(np.uint8), 5121, 'VEC4'),
    'WEIGHTS_0': add_acc(w8, 5121, 'VEC4', True),
}
vi = add_view(qn4.tobytes(), 34962); views[vi]['byteStride'] = 4
accs.append({'bufferView': vi, 'componentType': 5120, 'count': len(qn), 'type': 'VEC3', 'normalized': True}); attrs['NORMAL'] = len(accs) - 1
# 位置也要 4 位元組對齊的 stride：int16×3 = 6 位元組 → 改成 stride 8
qp4 = np.zeros((len(qp), 4), np.int16); qp4[:, :3] = qp
vi = add_view(qp4.tobytes(), 34962); views[vi]['byteStride'] = 8
accs.append({'bufferView': vi, 'componentType': 5122, 'count': len(qp), 'type': 'VEC3', 'normalized': True, 'extras': {'q': c.tolist() + r.tolist()},
             'min': (-r).tolist(), 'max': r.tolist()}); attrs['POSITION'] = len(accs) - 1
idx = add_acc(F.astype(np.uint16).ravel(), 5123, 'SCALAR', target=34963)
imgs = []
for k in ('base', 'orm', 'nrm'):
    im = Image.open(f'{TEX}/arm_{k}.png').convert('RGB'); b = io.BytesIO(); im.save(b, 'WEBP', quality=86 if k == 'base' else 90, method=6)
    imgs.append({'bufferView': add_view(b.getvalue()), 'mimeType': 'image/webp'}); print(k, len(b.getvalue()) // 1024, 'KB')
J = {'asset': {'version': '2.0', 'generator': 'strike armbake'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
     'nodes': [{'name': 'arm', 'mesh': 0}],
     'meshes': [{'name': 'arm', 'primitives': [{'attributes': attrs, 'indices': idx, 'material': 0}]}],
     'materials': [{'name': 'arm', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicRoughnessTexture': {'index': 1}},
                    'normalTexture': {'index': 2}, 'occlusionTexture': {'index': 1}}],
     'textures': [{'source': 0}, {'source': 1}, {'source': 2}], 'images': imgs,
     'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': 0}],
     'extras': {'arm': {'bones': [str(b) for b in S['BONES']], 'parent': S['PARENT'].tolist(), 'head': np.round(S['HEAD'], 5).tolist(),
                        'ax1': np.round(S['AX1'], 4).tolist(), 'ax2': np.round(S['AX2'], 4).tolist()}}}
while len(bin_) % 4: bin_.append(0)
J['buffers'][0]['byteLength'] = len(bin_)
js = json.dumps(J, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_)
open(OUT, 'wb').write(out)
print(OUT, len(out) // 1024, 'KB', 'verts', len(V), 'tris', len(F))
