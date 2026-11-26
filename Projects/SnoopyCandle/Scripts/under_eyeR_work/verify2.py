# Headless: dup checkpoint (own mesh) -> apply patch_f.pkl -> verify vs checkpoint -> before/after renders. NEVER saves.
import bpy, bmesh, sys, pickle, os, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work/'
OUT = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Renders/2026-11-24_under-eyeR-strip/'
sys.path.insert(0, SD)
import tri_common
os.makedirs(OUT, exist_ok=True)
SRC = '_TMP_Head_V5SmoothEyes_UpperFace'; DUP = '_TMP_Head_V5SmoothEyes_UnderEyeR'
EYE = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome']
src = bpy.data.objects[SRC]
eye_mw0 = {n: [list(r) for r in bpy.data.objects[n].matrix_world] for n in EYE + ['_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']}
P = pickle.load(open(SD + 'patch_f.pkl', 'rb'))
nV = P['nV']

# ---- duplicate with own mesh data
dup = src.copy(); dup.data = src.data.copy(); dup.name = DUP; dup.data.name = DUP
for c in src.users_collection: c.objects.link(dup)
assert dup.data != src.data and dup.data.users == 1

# ---- apply
bm, ntri, skip = tri_common.local_triangulate(dup.data)
H = np.load(SD + 'head_tri.npz')
assert len(bm.verts) == nV and len(bm.faces) == len(H['lt']), 'triangulation differs from dump'
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
for fi in list(P['Z'][:50]) + list(P['Z'][-50:]):
    s, t = H['ls'][fi], H['lt'][fi]
    assert [v.index for v in bm.faces[fi].verts] == list(H['lv'][s:s + t]), 'face order mismatch'
zf = [bm.faces[i] for i in P['Z']]
ex = zf[0]
verts = list(bm.verts)
for p in list(P['EBV']) + list(P['NP']):
    verts.append(bm.verts.new(Vector(p)))
# split kept faces at inserted boundary verts
zset = set(zf)
for (a, b), ids in P['splits'].items():
    e = bm.edges.get((verts[a], verts[b]))
    kept = [f for f in e.link_faces if f not in zset]
    assert len(kept) == 1
    f = kept[0]; vs = [v for v in f.verts]
    k = vs.index(verts[a])
    ins = [verts[i] for i in ids]
    if vs[(k + 1) % len(vs)] == verts[b]: seq = vs[:k + 1] + ins + vs[k + 1:]
    else:
        k = vs.index(verts[b]); seq = vs[:k + 1] + ins[::-1] + vs[k + 1:]
    if len(vs) == 3:
        opp = [v for v in vs if v not in (verts[a], verts[b])][0]
        j = seq.index(opp); seq = seq[j:] + seq[:j]
        newf = [(seq[0], seq[q], seq[q + 1]) for q in range(1, len(seq) - 1)]
    else:
        newf = [tuple(seq)]
    for nf in newf: bm.faces.new(nf, f)
    bm.faces.remove(f)
zone_verts = set(v for f in zf for v in f.verts); nz_v = len(zone_verts)
bmesh.ops.delete(bm, geom=zf, context='FACES')
for t in P['T']:
    bm.faces.new([verts[i] for i in t], ex if ex.is_valid else None)
loose = [v for v in bm.verts if not v.link_faces]
nloose = len(loose); bmesh.ops.delete(bm, geom=loose, context='VERTS'); nloose = nV - (len(bm.verts) - len(P['NP']) - len(P['EBV']))
bm.normal_update()
bm.to_mesh(dup.data); dup.data.update(); bm.free()
print('APPLY zone faces removed', len(zf), 'new tris', len(P['T']), 'new verts', len(P['NP']) + len(P['EBV']), 'loose verts removed', nloose,
      '| verts', len(src.data.vertices), '->', len(dup.data.vertices))


import math
C0 = Vector((479.07, -53.40, 245.14)); AX = Vector((0.371, -0.863, 0.344)).normalized()
B1=Vector((0.919,0.395,0)).normalized(); B2=AX.cross(B1)
def tpos(v):
    y=v-C0; return '(th %.1f r %.2f h %.2f)' % (math.degrees(math.atan2(y.dot(B2), y.dot(B1))), math.hypot(y.dot(B1), y.dot(B2)), y.dot(AX))
# baseline object: checkpoint with the same local triangulation, no patch
base = src.copy(); base.data = src.data.copy(); base.name = '_UE_TriBase'
for c in src.users_collection: c.objects.link(base)
bb, _, _ = tri_common.local_triangulate(base.data); bb.to_mesh(base.data); bb.free()
def wverts(o):
    M = o.matrix_world; return [M @ v.co for v in o.data.vertices]
def bvh(o):
    vs = wverts(o); return BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in o.data.polygons]), vs
DIRS=[Vector(d).normalized() for d in [(0.31,0.52,0.79),(-0.62,0.21,0.75),(0.43,-0.81,0.39)]]
def parity_inside(T, p):
    votes=0
    for d in DIRS:
        n=0; o=p.copy()
        for _ in range(200):
            hit=T.ray_cast(o, d, 500)
            if hit[0] is None: break
            n+=1; o=hit[0]+d*1e-5
        votes += n % 2
    return votes>=2
J='_TMP_V5_EyeR_SmoothJoin'; DOME='V5_EyeR_dome'
for n in (J, DOME):
    o=bpy.data.objects[n]; b=bmesh.new(); b.from_mesh(o.data); print('EYEPART %s open %d nonmanifold %d' % (n, sum(e.is_boundary for e in b.edges), sum(not e.is_manifold for e in b.edges))); b.free()
TE={n: bvh(bpy.data.objects[n])[0] for n in (J, DOME)}
res={}
for tag,o in (('base',base),('repair',dup)):
    T,vs=bvh(o)
    loc=[v for v in vs if (v-C0).length<22]
    for n in (J,DOME):
        ins=[v for v in loc if TE[n].find_nearest(v,1.5)[0] is not None and parity_inside(TE[n], v)]
        dep=[TE[n].find_nearest(v)[3] for v in ins]
        print('PARITY %-6s head verts inside %-24s %3d  max depth %.3f' % (tag, n, len(ins), max(dep, default=0)))
        res[(tag,'h_in',n)]=ins
    for n in (J,DOME):
        ev=[v for v in wverts(bpy.data.objects[n]) if T.find_nearest(v,1.5)[0] is not None]
        ins=[v for v in ev if parity_inside(T, v)]
        dep=[T.find_nearest(v)[3] for v in ins]
        print('PARITY %-6s %-24s verts inside head %3d  max depth %.3f' % (tag, n, len(ins), max(dep, default=0)))
        res[(tag,'e_in',n)]=ins
def key(v): return tuple(round(x,4) for x in v)
for n in (J,DOME):
    a={key(v) for v in res[('base','e_in',n)]}; b=[v for v in res[('repair','e_in',n)] if key(v) not in a]
    print('PARITY new %s verts inside head: %d' % (n, len(b)), [tpos(v) for v in b[:8]])
    a={key(v) for v in res[('base','h_in',n)]}; b=[v for v in res[('repair','h_in',n)] if key(v) not in a]
    print('PARITY new head verts inside %s: %d' % (n, len(b)), [tpos(v) for v in b[:8]])
# self-int + degenerate breakdown
newset=set()
def faces_local(o):
    b=bmesh.new(); b.from_mesh(o.data); M=o.matrix_world
    F=[f for f in b.faces if (M @ f.calc_center_median() - C0).length < 22]
    vs=[M @ v.co for v in b.verts]; fl=[tuple(v.index for v in f.verts) for f in F]
    ar=[f.calc_area() for f in F]; cen=[M @ f.calc_center_median() for f in F]
    b.free(); return vs,fl,ar,cen
PT=np.vstack([P['NP']]); 
for tag,o in (('base',base),('repair',dup)):
    vs,fl,ar,cen=faces_local(o)
    T=BVHTree.FromPolygons(vs,fl); pairs=[(i,j) for i,j in T.overlap(T) if i<j and not (set(fl[i])&set(fl[j]))]
    deg=[k for k,a in enumerate(ar) if a<1e-6]
    if tag=='repair':
        isnew=lambda k: any(x>=len(vs)-len(P['NP']) for x in fl[k])
        print('SELFINT repair pairs %d  involving patch faces %d' % (len(pairs), sum(isnew(i) or isnew(j) for i,j in pairs)))
        for i,j in pairs:
            if isnew(i) or isnew(j): print('SELFINT   patch pair at', tpos(cen[i]))
        print('DEGEN repair %d  in patch faces %d' % (len(deg), sum(isnew(k) for k in deg)))
    else:
        print('SELFINT base pairs %d | DEGEN base %d' % (len(pairs), len(deg)))
