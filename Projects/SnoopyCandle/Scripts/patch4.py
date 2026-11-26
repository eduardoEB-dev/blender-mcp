# Remix step 5: notch in front of mitten (user sel x -24.4..-26.8, y -21.6..-23.6, z 53.4..55.8, crease runs up) re-faired
# in place, both sides (after mirror): verts in capsule -> biharmonic solve (min ||L x||^2), 2 outer rings fixed
# -> blends tangent-smooth into surrounding surface. No topology change. Finger grooves (x ~-34, z 47-50) outside capsule.
import bmesh
import numpy as np
from mathutils import Vector
exec(open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\holefill.py", encoding="utf-8").read())
CAP = ((-25.6, -22.6, 53.6), (-25.4, -22.4, 58.0))   # capsule axis (right side), mirrored for left
CAP_R = 4.5
RINGS = 2


def in_capsule(p, a, b, r):
    a, b = Vector(a), Vector(b); ab = b - a
    t = min(max((p - a).dot(ab) / ab.length_squared, 0.0), 1.0)
    return (p - (a + ab * t)).length < r


def fair(bm, unk):
    uset = set(unk); fset = set(); frontier = uset; ring1 = set(); fixed = []
    for k in range(RINGS):
        nxt = {e.other_vert(v) for v in frontier for e in v.link_edges} - uset - fset
        if k == 0: ring1 = nxt
        fixed += list(nxt); fset |= nxt; frontier = nxt
    allv = unk + fixed; idx = {v: j for j, v in enumerate(allv)}; nu = len(unk)
    rows_v = unk + list(ring1)
    R_, C_, W_ = [], [], []
    for ri, v in enumerate(rows_v):
        nb = [o2 for o2 in (e.other_vert(v) for e in v.link_edges) if o2 in idx]
        R_.append(ri); C_.append(idx[v]); W_.append(1.0)
        for o2 in nb:
            R_.append(ri); C_.append(idx[o2]); W_.append(-1.0 / len(nb))
    R_, C_, W_ = np.array(R_), np.array(C_), np.array(W_); nr = len(rows_v)
    mI = C_ < nu; rI, cI, wI = R_[mI], C_[mI], W_[mI]; rF, cF, wF = R_[~mI], C_[~mI], W_[~mI]
    X = np.array([v.co[:] for v in allv])
    L_I = lambda x: np.stack([np.bincount(rI, wI * x[cI, d], minlength=nr) for d in range(3)], 1)
    LT_I = lambda q: np.stack([np.bincount(cI, wI * q[rI, d], minlength=nu) for d in range(3)], 1)
    bF = np.stack([np.bincount(rF, wF * X[cF, d], minlength=nr) for d in range(3)], 1)
    sol = _cg(lambda x: LT_I(L_I(x)), -LT_I(bF), X[:nu])
    mv = np.linalg.norm(sol - X[:nu], axis=1).max()
    for v, p in zip(unk, sol): v.co = Vector(p)
    return mv


o = bpy.data.objects["Remix"]
bm = bmesh.new(); bm.from_mesh(o.data)
for sx in (1, -1):
    a, b = [(sx * p[0], p[1], p[2]) for p in CAP]
    unk = [v for v in bm.verts if abs(v.co.x - a[0]) < CAP_R + 1 and in_capsule(v.co, a, b, CAP_R)]
    print("side", sx, "verts", len(unk), "max move", round(fair(bm, unk), 2))
bm.normal_update(); bm.to_mesh(o.data); bm.free()
