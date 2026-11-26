# READ-ONLY proposal (display overlays only, head unchanged): fresh lip+slope rebuild patch around approved crease curve_new.npy.
# Patch = non-protected faces whose verts lie within RL mm of the curve (along-curve from low-left anchor x>=XA to end), grown over
# ring hubs (valence>10) / ring slivers. Sides split by curve. Reports boundary loops, ring soundness vs a reference band, hat overlap
# (hat seated = identity). Overlays: _TMP_EarL_LipPatchA/B, _TMP_EarL_StitchBoundary (green), _TMP_EarL_CurveNew (red).
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = 'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; ZT = 264.97; NW = Vector((-0.82, 0.57, 0)).normalized(); RL = float(globals().get('RL', 4.0)); XA = 414.5
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.new(); bm.from_mesh(D.data); L = bm.verts.layers.int['oid']
P = np.load(SD + 'curve_new.npy'); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
ss = np.arange(0, s[-1], 0.02); Q = np.c_[[np.interp(ss, s, P[:, k]) for k in range(3)]].T
T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
kd = KDTree(len(Q))
for i, p in enumerate(Q): kd.insert(p, i)
kd.balance()
sA = s[np.argmax(P[:, 0] >= XA)]
def W(n, loc=None):
    o = bpy.data.objects.get(n)
    if o is None: return None
    M = o.matrix_world if loc is None else Matrix.Translation(loc) @ o.matrix_world.to_3x3().to_4x4()
    return BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
eyes = [t for t in (W('_TMP_V5_EyeL_SmoothJoin'), W('V5_EyeL_dome')) if t]
ear = W('V5_PlushEarL', Vector((0, 0, 0))); hat = W('_TMP_Hat_GreenCurve', Vector((0, 0, 0)))
near = [v for v in bm.verts if 404 < v.co.x < 432 and -48 < v.co.y < -20 and 253 < v.co.z < 268]
info = {}
for v in near:
    _, i, d = kd.find(v.co); info[v] = (i, d)
onp = lambda v: abs(v.co.z - ZP) < 1e-4
pc = {}
def prot(f):
    if f in pc: return pc[f]
    r = None
    if all(onp(v) for v in f.verts): r = 'seat plane'
    elif all(v.co.z >= ZT for v in f.verts): r = 'flat top'
    elif abs(f.normal.dot(NW)) > 0.995: r = 'step wall'
    else:
        c = f.calc_center_median()
        if any(t.find_nearest(c, 1.5)[0] is not None for t in eyes): r = 'eye rim'
        elif ear and ear.find_nearest(c, 1.0)[0] is not None: r = 'ear fit'
    pc[f] = r; return r
cand = set(f for v in near for f in v.link_faces)
F = set(); pk = {}
for f in cand:
    if not all(v in info for v in f.verts): continue
    if any(info[v][1] > RL or ss[info[v][0]] < sA - 0.3 for v in f.verts): continue
    p = prot(f)
    if p: pk[p] = pk.get(p, 0) + 1; continue
    F.add(f)
def minang(f):
    p = [v.co for v in f.verts]; return min(math.degrees((p[(k + 1) % len(p)] - p[k]).angle(p[k - 1] - p[k], 0)) for k in range(len(p)))
def bedges(F): return [e for f in F for e in f.edges if sum(1 for g in e.link_faces if g in F) == 1]
RG = float(globals().get('RG', RL + 0.5))
inR = lambda g: all(v in info and info[v][1] <= RG for v in g.verts)
grow = 0
for it in range(4):
    B = set(v for e in bedges(F) for v in e.verts); add = set()
    for v in B:
        if len(v.link_edges) > 10 and not onp(v) and v.co.z < ZT:
            for g in v.link_faces:
                if g not in F and not prot(g) and inR(g): add.add(g)
    for e in bedges(F):
        for g in e.link_faces:
            if g not in F and minang(g) < 12 and not prot(g) and inR(g): add.add(g)
    if not add: break
    F |= add; grow += len(add)
# fill enclosed holes: flood non-patch faces from each boundary edge; small components that never leave the region join the patch
filled = 0; tried = set()
for e in bedges(F):
    for g0 in e.link_faces:
        if g0 in F or g0 in tried or prot(g0): continue
        comp = {g0}; st = [g0]; ok = True
        while st and ok:
            g = st.pop()
            for e2 in g.edges:
                for h in e2.link_faces:
                    if h in F or h in comp: continue
                    if prot(h) or not all(v in info for v in h.verts) or len(comp) > 400: ok = False; break
                    comp.add(h); st.append(h)
        tried |= comp
        if ok: F |= comp; filled += len(comp)
print('holes filled: %d faces' % filled)
BE = bedges(F); BV = set(v for e in BE for v in e.verts); PV = set(v for f in F for v in f.verts)
adj = {}
for e in BE:
    a, b = e.verts; adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
nonsimple = sum(1 for v, n in adj.items() if len(n) != 2)
seen = set(); loops = []
for v0 in adj:
    if v0 in seen: continue
    lp = [v0]; seen.add(v0); prev = None; cur = v0
    while True:
        nx = [w for w in adj[cur] if w is not prev and w not in seen]
        if not nx: break
        prev = cur; cur = nx[0]; lp.append(cur); seen.add(cur)
    loops.append(lp)
oid2v = {}
for v in PV: oid2v.setdefault(v[L], v)
path = pickle.load(open(SD + 'curve_path.pkl', 'rb')); crv = set(oid2v[o] for o in path if o in oid2v)
def side(v):
    i, d = info[v]; q = Q[i]; t = T[i]; n = np.array(tuple(v.normal)); return float((np.array(tuple(v.co)) - q) @ np.cross(n, t))
FA = set(); FB = set()
for f in F:
    sv = [side(v) for v in f.verts if v not in crv]
    (FA if (np.mean(sv) if sv else 0) > 0 else FB).add(f)
def stats(Fs):
    me = [max(e.calc_length() for e in f.edges) for f in Fs]
    return 'faces %d area %.1f mm2 median max-edge %.3f mean z %.2f' % (len(Fs), sum(f.calc_area() for f in Fs), np.median(me), np.mean([f.calc_center_median().z for f in Fs]))
print('PATCH faces %d verts %d (grown %d over ring hubs/slivers); protected faces excluded %s' % (len(F), len(PV), grow, pk))
print('  side A:', stats(FA)); print('  side B:', stats(FB))
Pc = np.array([tuple(v.co) for v in PV]); print('  bbox', Pc.min(0).round(2), Pc.max(0).round(2))
print('  along-curve %.2f..%.2f of %.2f mm; lateral max %.2f' % (min(ss[info[v][0]] for v in PV), max(ss[info[v][0]] for v in PV), s[-1], max(info[v][1] for v in PV)))
hubs = sorted([(len(v.link_edges), tuple(round(c, 2) for c in v.co)) for v in PV - BV if len(v.link_edges) > 10], reverse=True)
print('  interior hubs (val>10) replaced: %d' % len(hubs), hubs[:12])
print('  crease verts in patch %d (fixed low-left anchor verts on boundary/outside: %d)' % (len(crv), sum(1 for o in path if o not in oid2v or oid2v[o] in BV)))
for v in sorted([v for v in BV if len(v.link_edges) > 10 and v.co.z < ZT - 0.005], key=lambda v: -len(v.link_edges)):
    k = {}
    for g in v.link_faces:
        t = 'patch' if g in F else (prot(g) or 'skin'); k[t] = k.get(t, 0) + 1
    print('  boundary hub val %2d %s faces %s' % (len(v.link_edges), tuple(round(c, 2) for c in v.co), k))
print('BOUNDARY: edges %d, loops %d sizes %s, non-simple verts %d' % (len(BE), len(loops), [len(l) for l in loops], nonsimple))
cls = {}
for v in BV:
    k = 'seat' if onp(v) else 'flattop' if v.co.z >= ZT else 'crease' if v in crv else 'skin'
    cls[k] = cls.get(k, 0) + 1
print('  boundary verts by class', cls, '; boundary vert valence max', max(len(v.link_edges) for v in BV))
def dih(e): return math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) if len(e.link_faces) == 2 else 999
ring = set(g for e in BE for g in e.link_faces if g not in F); rp = {}
for g in ring: k = prot(g) or 'skin'; rp[k] = rp.get(k, 0) + 1
ref = [f for f in cand if f not in F and all(v in info and 4.5 < info[v][1] < 6.5 for v in f.verts) and not prot(f)]
def fq(Fs):
    es = set(e for f in Fs for e in f.edges if len(e.link_faces) == 2); a = [dih(e) for e in es]; m = [minang(f) for f in Fs]
    return 'n%d dihedral p95 %.1f max %.1f | min-angle p5 %.1f min %.1f | valence max %d' % (len(Fs), np.percentile(a, 95), max(a), np.percentile(m, 5), min(m), max(len(v.link_edges) for f in Fs for v in f.verts))
print('  outer ring faces by type', rp)
for nm, Fs in (('A', FA), ('B', FB)):
    r = list(set(g for e in BE for g in e.link_faces if g not in F and not prot(g) and any(h in Fs for h in e.link_faces)))
    print('  skin ring beside side %s:' % nm, fq(r) if r else 'none')
print('  reference band (4.5-6.5 mm off curve):', fq(ref))
bd = [dih(e) for e in BE if not (onp(e.verts[0]) and onp(e.verts[1]))]
print('  dihedral across stitch edges p95 %.1f max %.1f' % (np.percentile(bd, 95), max(bd)))
bad = sorted([(round(dih(e), 1), tuple(round(c, 2) for c in e.verts[0].co)) for e in BE if dih(e) > 25 and not (onp(e.verts[0]) and onp(e.verts[1]))], reverse=True)
print('  stitch edges >25 deg:', len(bad), bad[:10])
def pen(pts):
    o = []
    for p in pts:
        q = hat.find_nearest(Vector(tuple(p)), 3.0)
        if q[0] is not None and (Vector(tuple(p)) - q[0]).dot(q[1]) < -1e-4: o.append(q[3])
    return o
a = pen([tuple(v.co) for v in PV]); b = pen(P)
ab = pen([tuple(v.co) for v in BV]); print('  hat-inside verts on stitch boundary (stay fixed): %d max %.3f' % (len(ab), max(ab or [0])))
far = sorted([(len(v.link_edges), tuple(round(c, 2) for c in v.co)) for v in near if len(v.link_edges) > 10 and v not in PV and info[v][1] < 6 and v.co.z < ZT and not onp(v)], reverse=True)
print('  hubs val>10 left OUTSIDE patch (<6 mm of curve):', len(far), far[:10])
print('HAT seated (identity): current patch verts inside %d max %.3f | approved curve pts inside %d max %.3f; hat live loc %s' % (len(a), max(a or [0]), len(b), max(b or [0]), tuple(round(x, 3) for x in bpy.data.objects['_TMP_Hat_GreenCurve'].location)))
pickle.dump(dict(faces=[sorted(v[L] for v in f.verts) for f in F], A=[sorted(v[L] for v in f.verts) for f in FA], bverts=sorted(v[L] for v in BV), RL=RL), open(SD + 'lipslope_prop.pkl', 'wb'))
coll = D.users_collection[0]
def put(name, me):
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, me); o.data = me
    if o.name not in coll.objects: coll.objects.link(o)
    o.hide_set(False); return o
def show(name, faces, col, off):
    b2 = bmesh.new(); vm = {}
    for f in faces:
        vs = []
        for v in f.verts:
            if v not in vm: vm[v] = b2.verts.new(v.co + v.normal * off)
            vs.append(vm[v])
        try: b2.faces.new(vs)
        except ValueError: pass
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); b2.to_mesh(me); b2.free()
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name); mat.diffuse_color = col; me.materials.clear(); me.materials.append(mat)
    put(name, me)
def edges(name, E, col):
    b2 = bmesh.new(); vm = {}
    for e in E:
        vs = []
        for v in e.verts:
            if v not in vm: vm[v] = b2.verts.new(v.co + v.normal * 0.03)
            vs.append(vm[v])
        b2.edges.new(vs)
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); b2.to_mesh(me); b2.free()
    o = put(name, me); o.show_in_front = True; o.color = col
for o in bpy.data.objects:
    if o.name.startswith('_TMP_EarL_') and o.name != '_TMP_EarL_CurveNew': o.hide_set(True)
show('_TMP_EarL_LipPatchA', FA, (1, 0.45, 0.05, 1), 0.015); show('_TMP_EarL_LipPatchB', FB, (0.95, 0.85, 0.1, 1), 0.015)
edges('_TMP_EarL_StitchBoundary', BE, (0, 1, 0.2, 1)); bpy.data.objects['_TMP_EarL_CurveNew'].hide_set(False)
bm.free()
