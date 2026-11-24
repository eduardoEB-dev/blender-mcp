import numpy as np, dlib
from mathutils import Vector
NS = dlib.NS
PAIRS = [('Head','Body'),('Ear.L','Head'),('Ear.R','Head'),('Arm.L','Body'),('Arm.R','Body'),
         ('Leg.L','Body'),('Leg.R','Body'),('Arm.L','Leg.L'),('Arm.R','Leg.R'),('Tail','Body'),
         ('Eyes','Head'),('Nose','Head'),('SideNub.L','Leg.L'),('SideNub.L','Body')]
TOL = 0.5  # 0.05 mm

def side(A, B):
    V, F = dlib.arrays(A); tb = dlib.bvh(B)
    d = NS['fd'][A]; cap = d < -0.5
    cen, nn, area = dlib.tri_geo(V, F)
    # only test verts near B's bbox
    VB, _ = dlib.arrays(B); lo, hi = VB.min(0)-5, VB.max(0)+5
    near = np.all((V > lo) & (V < hi), 1)
    sv = np.full(len(V), np.inf); idx = np.where(near)[0]
    sv[idx] = dlib.signed_dist(tb, V[idx])
    inside = sv < -TOL
    # faces of A cap: distance to B
    capi = np.where(cap & np.all((cen > lo) & (cen < hi), 1))[0]
    sc = dlib.signed_dist(tb, cen[capi]) if len(capi) else np.array([])
    capA = area[capi].sum()
    coinc = area[capi][np.abs(sc) <= TOL].sum()
    gap = area[capi][sc > TOL].sum()
    pen = area[capi][sc < -TOL].sum()
    # exterior (non-cap) verts of A that are inside B
    vcap = np.zeros(len(V), bool); vcap[F[cap].ravel()] = True
    ext_in = inside & ~vcap
    return dict(capA_mm2=capA/100, cap_coincident_mm2=coinc/100, cap_gap_mm2=gap/100, cap_inside_mm2=pen/100,
                cap_gap_max_mm=(sc.max()/10 if len(sc) else 0), cap_pen_max_mm=(-sc.min()/10 if len(sc) else 0),
                verts_inside=int(inside.sum()), ext_verts_inside=int(ext_in.sum()),
                max_depth_mm=float(-sv[inside].min()/10) if inside.any() else 0.0,
                inside_pts=V[inside])

def interference_volume(A, B, P, step=4.0):
    """grid-sample bbox of penetrating verts; count points inside both."""
    if len(P) == 0: return 0.0, 0
    ta, tb = dlib.bvh(A), dlib.bvh(B)
    lo, hi = P.min(0)-step, P.max(0)+step
    g = [np.arange(lo[i], hi[i], step) for i in range(3)]
    G = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1,3)
    if len(G) > 400000:
        step *= (len(G)/400000)**(1/3); return interference_volume(A, B, P, step)
    sb = dlib.signed_dist(tb, G); m = sb < 0
    sa = dlib.signed_dist(ta, G[m]); n = int((sa < 0).sum())
    both = G[m][sa < 0]
    return n*step**3/1000.0, n, both  # mm^3 (U^3/1000)
