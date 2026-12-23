"""bmesh helpers (lathe, cylinders, helix, sweeps) and SDF extras (knurled / lobed cylinders, hex sockets)."""
import math
import numpy as np
import bmesh
from mathutils import Vector, Matrix
import sdf as S


def basis(d):
    d = np.asarray(d, float); d = d / np.linalg.norm(d)
    a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    e1 = np.cross(d, a); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    return d, e1, e2


def knurl_sdf(p0, p1, R, lobes, depth, r=0.0, diamond=0, phase=0.0):
    """cylinder with axial ribs (lobes) or, with diamond>0, a diamond knurl."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); d, e1, e2 = basis(p1 - p0); L = np.linalg.norm(p1 - p0)
    def f(x, y, z):
        wx, wy, wz = x - p0[0], y - p0[1], z - p0[2]
        t = wx * d[0] + wy * d[1] + wz * d[2]
        u = wx * e1[0] + wy * e1[1] + wz * e1[2]; v = wx * e2[0] + wy * e2[1] + wz * e2[2]
        rho = np.sqrt(u * u + v * v); th = np.arctan2(v, u) + phase
        if diamond:
            k = diamond; s = 2 * math.pi * R / k
            g1 = np.abs(np.sin(k * th / 2 + math.pi * t / s)); g2 = np.abs(np.sin(k * th / 2 - math.pi * t / s))
            rr = R - depth * (1 - np.minimum(g1, g2)) ** 4
        else:
            rr = R - depth * (0.5 + 0.5 * np.cos(lobes * th)) ** 3
        return S.extrude(rho - rr, t - L / 2, L / 2, r)
    return f


def hex2d(u, v, r):
    kx, ky, kz = -0.866025404, 0.5, 0.577350269
    u = np.abs(u); v = np.abs(v)
    m = 2 * np.minimum(kx * u + ky * v, 0.0)
    u = u - m * kx; v = v - m * ky
    u = u - np.clip(u, -kz * r, kz * r); v = v - r
    return np.sqrt(u * u + v * v) * np.sign(v)


def hex_socket(p, d, r, depth):
    """hexagonal socket (SDF, to subtract) of inradius r going 'depth' into the part from face point p along -d."""
    p = np.asarray(p, float); d, e1, e2 = basis(d)
    def f(x, y, z):
        wx, wy, wz = x - p[0], y - p[1], z - p[2]
        t = wx * d[0] + wy * d[1] + wz * d[2]
        u = wx * e1[0] + wy * e1[1] + wz * e1[2]; v = wx * e2[0] + wy * e2[1] + wz * e2[2]
        return S.extrude(hex2d(u, v, r), t + depth / 2 - 0.001, depth / 2 + 0.001)
    return f


def hex_prism(p, d, r, L, rr=0.0):
    """hex nut / hex head of inradius r, length L from p along d."""
    p = np.asarray(p, float); d, e1, e2 = basis(d)
    def f(x, y, z):
        wx, wy, wz = x - p[0], y - p[1], z - p[2]
        t = wx * d[0] + wy * d[1] + wz * d[2]
        u = wx * e1[0] + wy * e1[1] + wz * e1[2]; v = wx * e2[0] + wy * e2[1] + wz * e2[2]
        return S.extrude(hex2d(u, v, r), t - L / 2, L / 2, rr)
    return f


def lathe(bm, prof, n=48, axis_pt=(0, 0, 0), axis='Y', cap0=True, cap1=True, M=None):
    ax = Vector(axis_pt); rings = []
    for r, s in prof:
        ring = []
        for k in range(n):
            t = 2 * math.pi * k / n
            if axis == 'Y': p = Vector((r * math.cos(t), s, r * math.sin(t)))
            elif axis == 'X': p = Vector((s, r * math.cos(t), r * math.sin(t)))
            else: p = Vector((r * math.cos(t), r * math.sin(t), s))
            p = p + ax
            if M is not None: p = M @ p
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            try: bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            except ValueError: pass
    if cap0 and prof[0][0] > 1e-7: bm.faces.new(rings[0][::-1])
    if cap1 and prof[-1][0] > 1e-7: bm.faces.new(rings[-1])
    return rings


def cyl(bm, p0, p1, r, n=24, r1=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    M = Matrix.Translation(p0) @ q.to_matrix().to_4x4()
    return lathe(bm, [(r, 0.0), (r if r1 is None else r1, L)], n=n, M=M)


def sweep_circle(bm, path, rad, n=10):
    path = [Vector(p) for p in path]; rings = []
    prev_u = None
    for i, p in enumerate(path):
        tg = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        a = Vector((0, 0, 1)) if prev_u is None else prev_u
        u = (a - tg * a.dot(tg)).normalized(); prev_u = u; w = tg.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * rad) for k in range(n)])
    for i in range(len(rings) - 1):
        for k in range(n):
            k2 = (k + 1) % n; bm.faces.new((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])


def helix(bm, start, length, R, wire, turns, n=10):
    st = Vector(start); pts = []
    N = int(turns * 24)
    for i in range(N + 1):
        t = i / N; a = 2 * math.pi * turns * t
        pts.append(st + Vector((R * math.cos(a), length * t, R * math.sin(a))))
    sweep_circle(bm, pts, wire, n)


def box(bm, x0, x1, y0, y1, z0, z1, M=None):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
        if M is not None: v.co = M @ v.co
    return r['verts']
