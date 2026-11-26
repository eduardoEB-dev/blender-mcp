# Background: collar cutter wall R(theta, t) measured on the PRISTINE re-decimated mesh (pristine.npz from
# knight_original_redecimate_bg.py). Ray from r 8.3 (inside collar) outward at each height: first hit exiting solid = wall r1;
# if air behind (next hit r2 > r1 + 0.25) R = r1 + 0.1 capped r2 - 0.05, else R = first-cut wall (r_wall + pad).
# Smoothing only outward (max of 3x3 neighbours) then re-capped, so the cutter never grazes the wall.
# argv after --: pristine.npz out.json
import bpy, bmesh, json, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
SD = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts"
J = json.load(open(SD + r"\knight_collar_cut.json")); NJ = json.load(open(SD + r"\knight_neck_seam.json"))
L = np.array(NJ['loop']); lc = L.mean(0); ln = np.linalg.svd(L - lc)[2][2]; ln *= np.sign(ln[2])
cx, cy = J['centre']; th0 = np.array(J['theta_deg']); rw0 = np.array(J['r_wall']) + J['pad']; D = J['depth_below_neck_cap']; ZT = J['zt']
def zb(x, y): return lc[2] - (ln[0] * (x - lc[0]) + ln[1] * (y - lc[1])) / ln[2] - D / ln[2]
def rcut(a): return float(np.interp(a, th0, rw0, period=360))
p = np.load(src); V = p['V']; Lf, St, T = p['L'], p['S'], p['T']
bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]
for s, t in zip(St, T):
    try: bm.faces.new([vs[i] for i in Lf[s:s + t]])
    except ValueError: pass
bm.normal_update(); print('faces', len(bm.faces), 'of', len(St))
bvh = BVHTree.FromBMesh(bm)
NA, NZ = 180, 110
ths = np.linspace(-180, 180, NA, endpoint=False); ts = np.linspace(0, 1, NZ)
R = np.zeros((NA, NZ)); CAP = np.full((NA, NZ), 99.0); RC = np.array([rcut(a) for a in ths])
for i, a in enumerate(ths):
    u = Vector((np.cos(np.radians(a)), np.sin(np.radians(a)), 0)); x0, y0 = cx + 8.3 * u.x, cy + 8.3 * u.y
    for k, t in enumerate(ts):
        z = zb(x0, y0) + t * (ZT - zb(x0, y0)); o = Vector((x0, y0, z)); Rv = RC[i]
        h = bvh.ray_cast(o, u, 4.0)
        if h[0] is not None and h[1].dot(u) > 0:
            r1 = 8.3 + h[3]; h2 = bvh.ray_cast(h[0] + u * 1e-4, u, 4.0); r2 = r1 + (h2[3] if h2[0] is not None else 9)
            if r1 < 10.4 and r2 - r1 > 0.25:
                CAP[i, k] = r2 - 0.05; Rv = max(RC[i], min(r1 + 0.1, r2 - 0.05))
        R[i, k] = Rv
Rd = R.copy()
for di in (-1, 0, 1):
    for dk in (-1, 0, 1):
        sh = np.roll(R, di, 0)
        if dk: sh = np.roll(sh, dk, 1); sh[:, 0 if dk > 0 else -1] = R[:, 0 if dk > 0 else -1]
        Rd = np.maximum(Rd, sh)
Rd = np.minimum(Rd, CAP); Rd = np.maximum(Rd, R)
print('bulge samples', int((R > RC[:, None] + 1e-6).sum()), 'max extra', float((Rd - RC[:, None]).max()))
json.dump({'theta': ths.tolist(), 't': ts.tolist(), 'R': Rd.round(4).tolist(), 'source': 'pristine re-decimate'}, open(out, 'w'))
print('wrote', out)
