"""Signed-distance modelling for forged / machined parts of the hero rifle.
Parts are closures f(x, y, z) -> signed distance (m, negative inside), evaluated on broadcastable numpy arrays.
mesh_sdf() evaluates in sparse blocks (skipping blocks far from the surface), runs marching cubes per block,
welds the block seams and returns verts/faces plus gradient normals (for perfectly smooth shading).
Rifle-local frame: X right, Y muzzle, Z up; metres."""
import math
import numpy as np
from skimage.measure import marching_cubes

F32 = np.float32


# ------------------------------------------------------------------ 2D
def poly2d(u, v, P):
    """exact signed distance to a closed polygon P (N,2) (any winding), u/v broadcastable arrays."""
    P = np.asarray(P, dtype=np.float64)
    n = len(P)
    d = (u - P[0, 0]) ** 2 + (v - P[0, 1]) ** 2
    s = np.ones(np.broadcast(u, v).shape, dtype=bool)
    for i in range(n):
        j = i - 1
        ex, ey = P[j, 0] - P[i, 0], P[j, 1] - P[i, 1]
        wx, wy = u - P[i, 0], v - P[i, 1]
        ee = ex * ex + ey * ey
        if ee < 1e-18: continue
        t = np.clip((wx * ex + wy * ey) / ee, 0.0, 1.0)
        bx, by = wx - ex * t, wy - ey * t
        d = np.minimum(d, bx * bx + by * by)
        c1 = v >= P[i, 1]; c2 = v < P[j, 1]; c3 = ex * wy > ey * wx
        flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
        s = s ^ flip
    return np.where(s, 1.0, -1.0) * np.sqrt(d)


def fillet(pts, r, seg=6):
    """round the corners of a closed polygon. r: scalar or per-vertex list (0 = sharp)."""
    pts = [np.array(p, float) for p in pts]; n = len(pts)
    rs = r if isinstance(r, (list, tuple, np.ndarray)) else [r] * n
    out = []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        ri = rs[i]
        if ri <= 0: out.append(p1); continue
        a = p0 - p1; b = p2 - p1
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        a /= la; b /= lb
        ang = math.acos(max(-1.0, min(1.0, float(a @ b))))
        if ang < 1e-3 or ang > math.pi - 1e-3: out.append(p1); continue
        t = ri / math.tan(ang / 2); t = min(t, la * 0.49, lb * 0.49); rr = t * math.tan(ang / 2)
        q0 = p1 + a * t; q1 = p1 + b * t
        bis = (a + b); bis /= np.linalg.norm(bis)
        c = p1 + bis * (rr / math.sin(ang / 2))
        a0 = math.atan2(*(q0 - c)[::-1]); a1 = math.atan2(*(q1 - c)[::-1])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(seg + 1):
            aa = a0 + da * k / seg
            out.append(c + rr * np.array((math.cos(aa), math.sin(aa))))
    return np.array(out)


def rrect2d(u, v, cu, cv, hu, hv, r):
    qu = np.abs(u - cu) - (hu - r); qv = np.abs(v - cv) - (hv - r)
    return np.sqrt(np.maximum(qu, 0) ** 2 + np.maximum(qv, 0) ** 2) + np.minimum(np.maximum(qu, qv), 0) - r


def circle2d(u, v, cu, cv, r):
    return np.sqrt((u - cu) ** 2 + (v - cv) ** 2) - r


# ------------------------------------------------------------------ 3D primitives
def extrude(d2, w, h, r=0.0):
    """combine a 2D distance d2 with a slab |w|<=h; r rounds the rim edges (and convex 2D corners)."""
    a = d2 + r; b = np.abs(w) - (h - r)
    return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r


def box(c, h, r=0.0):
    c = np.asarray(c, float); h = np.asarray(h, float)
    def f(x, y, z):
        qx = np.abs(x - c[0]) - (h[0] - r); qy = np.abs(y - c[1]) - (h[1] - r); qz = np.abs(z - c[2]) - (h[2] - r)
        out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
        return out + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0) - r
    return f


def boxr(x0, x1, y0, y1, z0, z1, r=0.0):
    return box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), r)


def prism(P, plane, a0, a1, r=0.0):
    """polygon P in plane 'yz' (u=y,v=z, extruded along x), 'xz' (u=x,v=z along y) or 'xy' (u=x,v=y along z)."""
    P = np.asarray(P, float); m = (a0 + a1) / 2; hh = (a1 - a0) / 2
    def f(x, y, z):
        if plane == 'yz': u, v, w = y, z, x
        elif plane == 'xz': u, v, w = x, z, y
        else: u, v, w = x, y, z
        return extrude(poly2d(u, v, P), w - m, hh, r)
    return f


def cyl(p0, p1, rad, r=0.0):
    """capped cylinder between points p0,p1 (any direction), rim rounding r."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); d = p1 - p0; L = np.linalg.norm(d); d = d / L
    def f(x, y, z):
        wx, wy, wz = x - p0[0], y - p0[1], z - p0[2]
        t = wx * d[0] + wy * d[1] + wz * d[2]
        px, py, pz = wx - t * d[0], wy - t * d[1], wz - t * d[2]
        rho = np.sqrt(px * px + py * py + pz * pz)
        return extrude(rho - rad, t - L / 2, L / 2, r)
    return f


def revolve(P, axis_pt=(0, 0, 0), axis='y'):
    """profile polygon P in (rho, s) revolved about an axis-aligned axis through axis_pt."""
    P = np.asarray(P, float); a = np.asarray(axis_pt, float)
    def f(x, y, z):
        if axis == 'y': rho = np.sqrt((x - a[0]) ** 2 + (z - a[2]) ** 2); s = y - a[1]
        elif axis == 'x': rho = np.sqrt((y - a[1]) ** 2 + (z - a[2]) ** 2); s = x - a[0]
        else: rho = np.sqrt((x - a[0]) ** 2 + (y - a[1]) ** 2); s = z - a[2]
        return poly2d(rho, s, P)
    return f


def xform(f, M):
    """evaluate f in a frame: p_local = M @ p (M is 4x4 numpy, rigid)."""
    M = np.asarray(M, float)
    def g(x, y, z):
        lx = M[0, 0] * x + M[0, 1] * y + M[0, 2] * z + M[0, 3]
        ly = M[1, 0] * x + M[1, 1] * y + M[1, 2] * z + M[1, 3]
        lz = M[2, 0] * x + M[2, 1] * y + M[2, 2] * z + M[2, 3]
        return f(lx, ly, lz)
    return g


def rot_y(deg, about=(0, 0, 0)):
    """world -> local matrix for a frame rotated by +deg about the Y axis through 'about' (+deg turns +Z toward +X)."""
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    R = np.array([[c, 0, -s, 0], [0, 1, 0, 0], [s, 0, c, 0], [0, 0, 0, 1.0]])
    T = np.eye(4); T[:3, 3] = -np.asarray(about, float)
    Tb = np.eye(4); Tb[:3, 3] = np.asarray(about, float)
    return Tb @ R @ T


def rot_x(deg, about=(0, 0, 0)):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    R = np.array([[1, 0, 0, 0], [0, c, s, 0], [0, -s, c, 0], [0, 0, 0, 1.0]])
    T = np.eye(4); T[:3, 3] = -np.asarray(about, float)
    Tb = np.eye(4); Tb[:3, 3] = np.asarray(about, float)
    return Tb @ R @ T


# ------------------------------------------------------------------ CSG
def U(*fs):
    def f(x, y, z):
        out = fs[0](x, y, z)
        for g in fs[1:]: out = np.minimum(out, g(x, y, z))
        return out
    return f


def I(*fs):
    def f(x, y, z):
        out = fs[0](x, y, z)
        for g in fs[1:]: out = np.maximum(out, g(x, y, z))
        return out
    return f


def D(a, *bs):
    def f(x, y, z):
        out = a(x, y, z)
        for b in bs: out = np.maximum(out, -b(x, y, z))
        return out
    return f


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def SU(k, *fs):
    """smooth union with fillet ~k."""
    def f(x, y, z):
        out = fs[0](x, y, z)
        for g in fs[1:]: out = smin(out, g(x, y, z), k)
        return out
    return f


def SD(k, a, *bs):
    """smooth difference (rounded cut edges ~k)."""
    def f(x, y, z):
        out = a(x, y, z)
        for b in bs: out = -smin(-out, b(x, y, z), k)
        return out
    return f


def SI(k, *fs):
    def f(x, y, z):
        out = fs[0](x, y, z)
        for g in fs[1:]: out = -smin(-out, -g(x, y, z), k)
        return out
    return f


def offset(f, d):
    return lambda x, y, z: f(x, y, z) - d


def shell(f, t):
    return lambda x, y, z: np.abs(f(x, y, z)) - t / 2


# ------------------------------------------------------------------ meshing
def mesh_sdf(f, bmin, bmax, h, block=32, verbose=True, name=''):
    """sparse-block marching cubes. returns verts (N,3) float64, faces (M,3) int (outward winding), normals (N,3)."""
    import time
    t0 = time.time()
    bmin = np.asarray(bmin, float) - 2 * h; bmax = np.asarray(bmax, float) + 2 * h
    n = np.ceil((bmax - bmin) / h).astype(int) + 1
    nb = np.ceil((n - 1) / block).astype(int)
    ci = [(np.arange(nb[k]) * block + block / 2) * h + bmin[k] for k in range(3)]
    CX, CY, CZ = np.meshgrid(*ci, indexing='ij')
    dc = f(CX.ravel(), CY.ravel(), CZ.ravel())
    half = block * h * math.sqrt(3) / 2
    active = np.abs(dc) < half * 1.35 + 2.0 * h + 0.0012   # SDFs with sheared coordinates over-estimate distance
    idx = np.argwhere(active.reshape(nb))
    V, Fc = [], []; nv = 0
    for bi, bj, bk in idx:
        i0, j0, k0 = bi * block, bj * block, bk * block
        i1, j1, k1 = min(i0 + block, n[0] - 1), min(j0 + block, n[1] - 1), min(k0 + block, n[2] - 1)
        xs = bmin[0] + np.arange(i0, i1 + 1) * h
        ys = bmin[1] + np.arange(j0, j1 + 1) * h
        zs = bmin[2] + np.arange(k0, k1 + 1) * h
        cx, cy, cz = xs[::8], ys[::8], zs[::8]                  # cheap look first: a 5x5x5 sample tells most empty blocks apart
        co = f(cx[:, None, None], cy[None, :, None], cz[None, None, :])
        if np.abs(co).min() > 4 * h * math.sqrt(3) * 1.35 + 2.0 * h + 0.0012: continue
        vol = f(xs[:, None, None], ys[None, :, None], zs[None, None, :])
        vol = np.broadcast_to(vol, (len(xs), len(ys), len(zs))).astype(F32)
        if vol.min() > 0 or vol.max() < 0: continue
        try:
            v, fa, _, _ = marching_cubes(vol, 0.0, spacing=(h, h, h), gradient_direction='ascent', allow_degenerate=False)
        except (ValueError, RuntimeError):
            continue
        v = v + np.array([xs[0], ys[0], zs[0]])
        V.append(v); Fc.append(fa + nv); nv += len(v)
    if not V:
        raise RuntimeError(f'empty sdf mesh {name}')
    V = np.vstack(V); Fc = np.vstack(Fc)
    q = np.round((V - bmin) / (h * 1e-3)).astype(np.int64)
    _, uniq, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    V = V[uniq]; Fc = inv[Fc]
    good = (Fc[:, 0] != Fc[:, 1]) & (Fc[:, 1] != Fc[:, 2]) & (Fc[:, 0] != Fc[:, 2])
    Fc = Fc[good][:, ::-1].copy()          # outward winding (skimage 'ascent' gives inward for SDF<0 inside)
    Nn = normals(f, V, h * 0.35)
    if verbose:
        print(f'  sdf {name}: {len(Fc)} tris, {len(idx)}/{nb.prod()} blocks, {time.time() - t0:.1f}s', flush=True)
    return V, Fc, Nn


def normals(f, V, e):
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    gx = f(x + e, y, z) - f(x - e, y, z)
    gy = f(x, y + e, z) - f(x, y - e, z)
    gz = f(x, y, z + e) - f(x, y, z - e)
    G = np.stack([np.broadcast_to(gx, x.shape), np.broadcast_to(gy, x.shape), np.broadcast_to(gz, x.shape)], 1)
    L = np.linalg.norm(G, axis=1, keepdims=True); L[L < 1e-12] = 1
    return G / L


def curvature(f, V, e=0.0004):
    """Laplacian of the SDF at the vertices ~ sum of principal curvatures (1/m): >0 convex edges, <0 concave."""
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    c = np.broadcast_to(f(x, y, z), x.shape)
    acc = -6.0 * c
    for dx, dy, dz in ((e, 0, 0), (-e, 0, 0), (0, e, 0), (0, -e, 0), (0, 0, e), (0, 0, -e)):
        acc = acc + np.broadcast_to(f(x + dx, y + dy, z + dz), x.shape)
    return (acc / (e * e)).astype(np.float32)


def to_blender(name, V, Fc, Nn, col, parent, mats):
    import bpy
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(F32).ravel())
    me.loops.add(len(Fc) * 3); me.loops.foreach_set('vertex_index', Fc.astype(np.int32).ravel())
    me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(0, len(Fc) * 3, 3, dtype=np.int32))
    me.update(calc_edges=True); me.validate(clean_customdata=False)
    me.shade_smooth()
    if len(me.vertices) == len(Nn):
        me.normals_split_custom_set_from_vertices([tuple(n) for n in Nn.astype(F32)])
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); ob.parent = parent
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    return ob
