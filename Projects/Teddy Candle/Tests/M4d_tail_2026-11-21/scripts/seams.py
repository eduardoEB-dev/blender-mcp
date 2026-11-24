# Proposed Seam Cut picks for arms/legs from Tripo rims. Read-only. Units: GLB U (0.1 mm); exported in mm.
import numpy as np, dlib, plan
from mathutils import Vector
from mathutils.kdtree import KDTree
NS = dlib.NS

def kd_orig():
    if 'kdo' in NS: return NS['kdo']
    V, F = dlib.arrays('TeddyOrig_Ref'); VN = dlib.vert_normals(V, F)
    kd = KDTree(len(V))
    for i, v in enumerate(V): kd.insert(Vector(v), i)
    kd.balance(); NS['kdo'] = (kd, V, VN); return NS['kdo']

def concavity(q, nq, r=15.0):
    kd, V, VN = kd_orig()
    pts = kd.find_range(Vector(q), r)
    if len(pts) < 5: return 0.0
    P = np.array([p[0] for p in pts]); return float(((P - q) @ nq).mean())   # >0 => concave (valley)

def resample(L, step):
    seg = np.linalg.norm(np.roll(L, -1, 0) - L, axis=1); s = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, s[-1], step); Lc = np.vstack([L, L[:1]])
    return np.stack([np.interp(t, s, Lc[:, k]) for k in range(3)], 1)

def propose(part, step=20.0, snap_r=10.0):
    To = dlib.bvh('TeddyOrig_Ref'); kd, V, VN = kd_orig()
    L = max(plan.rim_loops(part), key=len); Ls = plan.smooth(L, 25); R = resample(Ls, step)
    raw, snapped, conc_raw, conc_snap = [], [], [], []
    for q in R:
        hit, nq, idx, dist = To.find_nearest(Vector(q)); h = np.array(hit); n = np.array(nq)
        raw.append(h); conc_raw.append(concavity(h, n))
        best, bc = h, concavity(h, n)
        for co, i, d in kd.find_range(Vector(h), snap_r):
            c = concavity(np.array(co), VN[i])
            if c > bc: best, bc = np.array(co), c
        snapped.append(best); conc_snap.append(bc)
    raw, snapped = np.array(raw), np.array(snapped)
    gaps = np.linalg.norm(np.roll(snapped, -1, 0) - snapped, axis=1)
    return dict(part=part, n=len(R), loop_len_mm=float(np.linalg.norm(np.roll(Ls, -1, 0) - Ls, axis=1).sum() / 10),
                concave_frac_raw=float((np.array(conc_raw) > 0).mean()), concave_frac_snap=float((np.array(conc_snap) > 0).mean()),
                max_gap_mm=float(gaps.max() / 10), snap_shift_max_mm=float(np.linalg.norm(snapped - raw, axis=1).max() / 10),
                picks=snapped, raw=raw, conc=np.array(conc_snap))

def triple_points(arm, leg, tol=5.0):
    L = max(plan.rim_loops(arm), key=len)
    tl, tb = dlib.bvh(leg), dlib.bvh('Body')
    dl = np.array([tl.find_nearest(Vector(p))[3] for p in L]); db = np.array([tb.find_nearest(Vector(p))[3] for p in L])
    leg_seg = dl < tol; body_seg = db < tol
    trip = leg_seg & body_seg
    # transitions along loop between leg-contact and body-only segments
    lab = np.where(leg_seg & ~body_seg, 1, np.where(body_seg & ~leg_seg, 2, np.where(trip, 3, 0)))
    ch = np.where(lab != np.roll(lab, 1))[0]
    return dict(arm_rim_on_leg_mm=float(np.linalg.norm(np.roll(L, -1, 0) - L, axis=1)[leg_seg & ~body_seg].sum() / 10),
                arm_rim_on_body_mm=float(np.linalg.norm(np.roll(L, -1, 0) - L, axis=1)[body_seg & ~leg_seg].sum() / 10),
                triple_pts=L[trip], transitions=L[ch])
