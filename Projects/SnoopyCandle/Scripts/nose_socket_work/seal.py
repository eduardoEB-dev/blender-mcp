# Close old nose socket on a dup of the approved two-eye head; smooth patch fitted to surrounding skin. NEVER saves.
# Globals: BAND (mm beyond nose outline removed), RING (fit ring width), H (spacing), LAM (TPS smoothing), DRY (True = report only)
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
SRC = "_TMP_Head_V5SmoothEyes_EyesMirrorClean"; DST = "_TMP_Head_V5SmoothEyes_NoseSealed"
NOSE = "_TMP_V5_PlushNose_BackSmooth"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)
def fr(P): P = np.asarray(P) - cen; return np.stack([P @ u, P @ w, P @ n], -1)
def to3(x, y, z): return cen + x * u + y * w + z * n
src = bpy.data.objects[SRC]; assert src.matrix_world == src.matrix_world.Identity(4)
# nose outline radius per angle (max rho of nose verts with z in [-3,0])
NV = fr([bpy.data.objects[NOSE].matrix_world @ v.co for v in bpy.data.objects[NOSE].data.vertices])
m = NV[:, 2] > -3.0; ph = np.arctan2(NV[m, 1], NV[m, 0]); rr = np.hypot(NV[m, 0], NV[m, 1])
NB = 72; Rn = np.zeros(NB)
for i in range(NB):
    a = -np.pi + 2 * np.pi * i / NB; d = np.angle(np.exp(1j * (ph - a))); k = np.abs(d) < 2 * np.pi / NB
    Rn[i] = rr[k].max()
def RN(phi):
    t = (np.asarray(phi) + np.pi) / (2 * np.pi) * NB; return np.interp(t, np.r_[np.arange(NB), NB], np.r_[Rn, Rn[0]], period=NB + 0)
print("nose outline (z>-3) rho %.2f..%.2f" % (Rn.min(), Rn.max()))
bm = bmesh.new(); bm.from_mesh(src.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
VA = fr([v.co for v in bm.verts]); rhoV = np.hypot(VA[:, 0], VA[:, 1]); phV = np.arctan2(VA[:, 1], VA[:, 0])
def band_of(phi):
    d = np.abs(np.angle(np.exp(1j * (np.asarray(phi) - np.pi / 2))))   # distance from groove direction (phi=90)
    t = np.clip((d - GS) / 0.35, 0, 1); t = t * t * (3 - 2 * t)
    return BAND + (BANDW - BAND) * t
lim = RN(phV) + band_of(phV)
inz = (rhoV < lim) & (VA[:, 2] > -8) & (VA[:, 2] < 6)
# seed: floor face nearest cen
cand = [f for f in bm.faces if all(inz[v.index] for v in f.verts)]
cs = set(cand)
seed = min(cand, key=lambda f: np.linalg.norm(fr(f.calc_center_median())))
Z = {seed}; st = [seed]
while st:
    f = st.pop()
    for e in f.edges:
        for g in e.link_faces:
            if g in cs and g not in Z: Z.add(g); st.append(g)
print("zone faces", len(Z), "of candidates", len(cs))
zv = set(v for f in Z for v in f.verts)
# boundary loops of zone
be = [e for f in Z for e in f.edges if sum(1 for g in e.link_faces if g in Z) == 1]
adj = {}
for e in be:
    a, b = e.verts; adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
pins = [v for v, l in adj.items() if len(l) != 2]
seen = set(); loops = []
for v in adj:
    if v in seen: continue
    comp = [v]; seen.add(v); q = [v]
    while q:
        x = q.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); q.append(y); comp.append(y)
    loops.append(comp)
print("boundary loops", [len(l) for l in loops], "pinch verts", len(pins))
ZF = fr([v.co for v in zv]); print("zone z range %.2f..%.2f rho max %.2f" % (ZF[:, 2].min(), ZF[:, 2].max(), np.hypot(ZF[:, 0], ZF[:, 1]).max()))
# eye/other part clearance check: distance of zone verts to eye objects
from mathutils.bvhtree import BVHTree
for nm in ["_TMP_V5_EyeR_SmoothJoin", "V5_EyeR_dome", "_TMP_V5_EyeL_SmoothJoin", "V5_EyeL_dome"]:
    o = bpy.data.objects.get(nm)
    if o:
        T = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
        print("min dist zone->%s %.2f" % (nm, min(T.find_nearest(v.co)[3] for v in zv)))
OK = (not DRY) and len(loops) == 1 and not pins
print("OK to build" if OK else "STOP: dry run or bad loops")
def stage2():
    global bm
    # reference objects: head key pockets (faces of zone with any vert z>0.01) + seat plane
    KB = []
    for kn in ["V5_GlueKey12", "V5_GlueKey13"]:
        KQ = fr([bpy.data.objects[kn].matrix_world @ v.co for v in bpy.data.objects[kn].data.vertices]); KB.append((KQ[:, 0].min() - 1, KQ[:, 0].max() + 1, KQ[:, 1].min() - 1, KQ[:, 1].max() + 1))
    def inK(c): return any(a < c[0] < b and e < c[1] < d for a, b, e, d in KB)
    pk = [f for f in Z if all(inK(fr(v.co)) and fr(v.co)[2] > -0.01 for v in f.verts) and any(fr(v.co)[2] > 0.01 for v in f.verts)]
    pv = list(set(v for f in pk for v in f.verts)); ix = {v: i for i, v in enumerate(pv)}
    for nm in ["_REF_NoseSocket_KeyPockets", "_REF_NoseSeatPlane"]:
        o = bpy.data.objects.get(nm)
        if o: me_ = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me_)
    meP = bpy.data.meshes.new("_REF_NoseSocket_KeyPockets"); meP.from_pydata([tuple(v.co) for v in pv], [], [[ix[v] for v in f.verts] for f in pk])
    oP = bpy.data.objects.new("_REF_NoseSocket_KeyPockets", meP)
    NO = 96; ring = [tuple(to3(RN(t) * np.cos(t), RN(t) * np.sin(t), 0.0)) for t in np.linspace(-np.pi, np.pi, NO, endpoint=False)]
    meS = bpy.data.meshes.new("_REF_NoseSeatPlane"); meS.from_pydata(ring + [tuple(cen)], [], [[i, (i + 1) % NO, NO] for i in range(NO)])
    oS = bpy.data.objects.new("_REF_NoseSeatPlane", meS)
    for o in (oP, oS):
        for c in src.users_collection: c.objects.link(o)
        o.display_type = 'WIRE'; o.hide_set(True)
    print("ref pockets faces", len(pk))
    # fit samples: ring verts outside zone with rho in [lim, lim+RING], connected skin (z in -8..8)
    outer = (~np.isin(np.arange(len(VA)), [v.index for v in zv])) & (rhoV >= lim) & (rhoV < lim + RING) & (np.abs(VA[:, 2]) < 8)
    S = VA[outer]; print("fit samples", len(S))
    def tps_fit(X, z, lam):
        d = np.linalg.norm(X[:, None] - X[None], axis=2); K = np.where(d > 0, d * d * np.log(d + 1e-12), 0) + lam * np.eye(len(X))
        Pm = np.c_[np.ones(len(X)), X]; A = np.block([[K, Pm], [Pm.T, np.zeros((3, 3))]])
        sol = np.linalg.solve(A, np.r_[z, np.zeros(3)]); return X, sol
    def tps_eval(model, Y):
        X, sol = model; d = np.linalg.norm(Y[:, None] - X[None], axis=2); K = np.where(d > 0, d * d * np.log(d + 1e-12), 0)
        return K @ sol[:len(X)] + sol[len(X)] + Y @ sol[len(X) + 1:]
    if len(S) > 2500: S = S[np.random.default_rng(0).choice(len(S), 2500, replace=False)]
    model = tps_fit(S[:, :2], S[:, 2], LAM)
    res = S[:, 2] - tps_eval(model, S[:, :2]); print("fit resid rms %.3f max %.3f" % (np.sqrt((res ** 2).mean()), np.abs(res).max()))
    # remove zone, CDT fill
    loopv = loops[0]
    bmesh.ops.delete(bm, geom=list(Z), context='FACES')
    for v in [v for v in zv if v.is_valid and not v.link_faces]: bm.verts.remove(v)
    loopv = [v for v in loopv if v.is_valid]
    LB = fr([v.co for v in loopv])
    order = {}
    # order loop by walking boundary edges
    bnd_e = [e for v in loopv for e in v.link_edges if e.is_boundary]
    nb = {}
    for e in set(bnd_e):
        a, b = e.verts; nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    start = loopv[0]; seq = [start]; prev = None; cur = start
    while True:
        nx = [x for x in nb[cur] if x is not prev][0]
        if nx is start: break
        seq.append(nx); prev, cur = cur, nx
    assert len(seq) == len(loopv), (len(seq), len(loopv))
    co2 = [Vector(tuple(fr(v.co)[:2])) for v in seq]; ids = list(seq)
    cons = [(i, (i + 1) % len(seq)) for i in range(len(seq))]
    from mathutils.kdtree import KDTree
    kd = KDTree(len(co2))
    for i, c in enumerate(co2): kd.insert((c.x, c.y, 0), i)
    kd.balance()
    B2 = np.array([[c.x, c.y] for c in co2])
    return seq, co2, cons, kd, B2, model
if not OK:
    bm.free()
else:
    seq, co2, cons, kd, B2, model = stage2()
    exec(open("G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/nose_socket_work/seal_fill.py", encoding="utf-8").read())
