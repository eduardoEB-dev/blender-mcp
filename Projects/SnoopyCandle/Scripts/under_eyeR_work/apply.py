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
PATCH = os.environ.get('UE_PATCH', 'patch_f.pkl'); TAG = os.environ.get('UE_TAG', '')
P = pickle.load(open(SD + PATCH, 'rb'))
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
for vi, p in P.get('MOVE', {}).items(): verts[vi].co = Vector(p)
if os.environ.get('UE_RIMMOVE'):
    _rm = np.load(SD + os.environ['UE_RIMMOVE'])
    for vi, p in zip(_rm['idx'], _rm['pos']): verts[int(vi)].co = Vector(p)
    print('APPLY rim-smooth moved verts', len(_rm['idx']))
print('APPLY moved original verts', len(P.get('MOVE', {})))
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

# ---- helpers (world space)
def wverts(o):
    M = o.matrix_world; return [M @ v.co for v in o.data.vertices]
def bvh(o):
    vs = wverts(o); return BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in o.data.polygons]), vs
C0 = Vector((479.07, -53.40, 245.14)); AX = Vector((0.371, -0.863, 0.344)).normalized()
Teye = {n: bvh(bpy.data.objects[n]) for n in EYE}
TA, VA = bvh(src); TB, VB = bvh(dup)

# 1. socket/rim: every surviving original vertex identical
bmS = dup.data.vertices
moved = max(((bmS[i].co - src.data.vertices[i].co).length for i in range(min(nV, len(bmS))) if i < nV), default=0)
print('CHECK surviving original verts max move (index-aligned, pre-removal indices) — see SURV line')
# index-aligned compare is invalid after loose removal; compare by kd lookup instead
from mathutils.kdtree import KDTree
kd = KDTree(len(VB));
for i, v in enumerate(VB): kd.insert(v, i)
kd.balance()
near_src = [i for i, v in enumerate(VA) if (v - C0).length < 25]
dmax = 0; missing = 0
for i in near_src:
    co, j, d = kd.find(VA[i])
    if d > 1e-6: missing += 1
    else: dmax = max(dmax, d)
rem=[VA[i] for i in near_src if kd.find(VA[i])[2] > 1e-6]
rd=[TB.find_nearest(v, 5.0)[3] for v in rem]
ed_rem=[min(Teye[n][0].find_nearest(v, 5.0)[3] or 9 for n in EYE) for v in rem]
print('REMOVED verts %d: dist to repaired surface p50 %.3f p95 %.3f max %.3f | removed verts within 0.15 mm of eye: %d' % (len(rem), np.median(rd), np.percentile(rd,95), max(rd), sum(d < 0.15 for d in ed_rem)))
print('SURV local checkpoint verts', len(near_src), 'not present unchanged in dup', missing, '(= removed interior zone verts expected', nloose, ')')

# 2. contacts + penetration vs eye parts, both heads
def eye_stats(vs, tag):
    loc = [v for v in vs if (v - C0).length < 22]
    out = {}
    for n, (T, _) in Teye.items():
        cont = []; pen = []
        for v in loc:
            co, nrm, idx, d = T.find_nearest(v, 1.0)
            if co is None: continue
            if d < 0.05: cont.append(v.copy())
            if (v - co).dot(nrm) < 0 and d > 1e-5: pen.append((d, v.copy()))
        out[n] = (cont, pen)
        print('EYE %s %-26s contacts(<0.05) %4d  inside %3d  max depth %.4f' % (tag, n, len(cont), len(pen), max([p[0] for p in pen], default=0)))
    return out
eA = eye_stats(VA, 'checkpoint'); eB = eye_stats(VB, 'repair    ')
for n in EYE:
    ca, cb = eA[n][0], eB[n][0]
    if ca:
        kb = KDTree(max(len(cb), 1));
        for i, v in enumerate(cb): kb.insert(v, i)
        kb.balance()
        dd = [kb.find(v)[2] if cb else 99 for v in ca]
        print('CONTACT %s: checkpoint contacts with a repair contact within 0.01 mm: %d/%d, worst %.4f' % (n, sum(d < 0.01 for d in dd), len(ca), max(dd)))
    ka = KDTree(max(len(ca), 1))
    for i, v in enumerate(ca): ka.insert(v, i)
    ka.balance()
    newc = [v for v in cb if not ca or ka.find(v)[2] > 0.01]
    print('CONTACT %s: new contact locations in repair: %d %s' % (n, len(newc), [tuple(round(x, 2) for x in v) for v in newc[:5]]))
# eye verts inside head (local)
def eye_in_head(T, tag):
    for n in EYE:
        cnt = 0; mx = 0
        for v in wverts(bpy.data.objects[n]):
            co, nrm, idx, d = T.find_nearest(v, 1.0)
            if co is not None and (v - co).dot(nrm) < 0 and d > 1e-5: cnt += 1; mx = max(mx, d)
        print('EYEVERTS-IN-HEAD %s %-26s %d max %.4f' % (tag, n, cnt, mx))
eye_in_head(TA, 'checkpoint'); eye_in_head(TB, 'repair    ')


# ---- DIAG: where are new penetrations / self-ints
import math
B1=Vector((0.919,0.395,0)).normalized(); B2=AX.cross(B1)
def tpos(v):
    y=v-C0; return '(th %.1f r %.2f h %.2f)' % (math.degrees(math.atan2(y.dot(B2), y.dot(B1))), math.hypot(y.dot(B1), y.dot(B2)), y.dot(AX))
J='_TMP_V5_EyeR_SmoothJoin'
pa={tuple(round(x,5) for x in p[1]) for p in eA[J][1]}
for d,v in sorted(eB[J][1], key=lambda x: -x[0]):
    if tuple(round(x,5) for x in v) not in pa: print('DIAG new head vert inside eye join depth %.3f %s' % (d, tpos(v)))
def inside_list(T):
    out={}
    for i,v in enumerate(wverts(bpy.data.objects[J])):
        co,nrm,idx,d=T.find_nearest(v,1.0)
        if co is not None and (v-co).dot(nrm)<0 and d>1e-5: out[i]=(d,v)
    return out
ia=inside_list(TA); ib=inside_list(TB)
newin=[(ib[i][0],ib[i][1]) for i in ib if i not in ia]
print('DIAG eye-join verts newly inside head: %d' % len(newin))
for d,v in sorted(newin,key=lambda x:-x[0])[:15]: print('DIAG   depth %.3f %s' % (d, tpos(v)))
gone=[i for i in ia if i not in ib]; print('DIAG eye-join verts no longer inside head: %d' % len(gone))

# 3. exposure: ortho ray grid from several view dirs, first hit eye vs head
def exposure(Th, d):
    d = Vector(d).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); w = u.cross(d)
    hits = []
    for a in np.arange(-16, 16.01, 0.1):
        for b in np.arange(-16, 16.01, 0.1):
            o = C0 + u * a + w * b - d * 60
            hh = Th.ray_cast(o, d, 200)
            best = (hh[3] if hh[0] else 1e9, 'H')
            for n, (T, _) in Teye.items():
                r = T.ray_cast(o, d, 200)
                if r[0] and r[3] < best[0]: best = (r[3], 'E')
            hits.append(best[1] == 'E')
    return np.array(hits)
for dv in [(0, 0.913, -0.407), tuple(-AX), (-0.35, 0.9, -0.2), (0.35, 0.9, -0.2), (0, 0.75, 0.63)]:
    ea = exposure(TA, dv); eb = exposure(TB, dv)
    print('EXPOSURE view %s: eye rays checkpoint %d repair %d  changed rays %d (eye->head %d, head->eye %d)' % (
        tuple(round(x, 2) for x in dv), ea.sum(), eb.sum(), (ea != eb).sum(), (ea & ~eb).sum(), (~ea & eb).sum()))

# 4. eye poses untouched
for n, m in eye_mw0.items():
    assert [list(r) for r in bpy.data.objects[n].matrix_world] == m
print('EYE poses unchanged: yes')

# 5. mesh quality (global + local box) and self-intersection (local)
def mq(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    M = o.matrix_world
    nm = sum(1 for e in bm.edges if not e.is_manifold); op = sum(1 for e in bm.edges if e.is_boundary)
    wn = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
    lo = sum(1 for v in bm.verts if not v.link_faces)
    F = [f for f in bm.faces if (M @ f.calc_center_median() - C0).length < 22]
    deg = sum(1 for f in F if f.calc_area() < 1e-6)
    vs = [M @ v.co for v in bm.verts]; fl = [tuple(v.index for v in f.verts) for f in F]
    T = BVHTree.FromPolygons(vs, fl); pairs = T.overlap(T)
    si = sum(1 for i, j in pairs if i < j and not (set(fl[i]) & set(fl[j])))
    bm.free(); return nm, op, wn, lo, deg, si, len(F)
for o in (src, dup):
    print('MESH %-36s nonmanifold %d open %d inconsistent-winding %d loose %d | local(22mm) faces %d degenerate %d self-int pairs %d' % ((o.name,) + mq(o)[:4] + (mq(o)[6], mq(o)[4], mq(o)[5])))

# 6. displacement of new verts from checkpoint surface
dd = []
for p in list(P['NP']) + list(P['EBV']):
    co, nrm, idx, d = TA.find_nearest(Vector(p), 5.0); dd.append(d if co else 5)
dd = np.array(dd); print('DISP new verts to checkpoint surface p50 %.3f p95 %.3f max %.3f' % tuple(np.percentile(dd, [50, 95, 100])))

# ---- renders (same camera/shading both)
sc = bpy.context.scene
cam = bpy.data.objects.new('_UE_Cam', bpy.data.cameras.new('_UE_Cam')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 1400, 1000; sc.render.resolution_percentage = 100
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = False; sh.show_object_outline = False; sh.show_specular_highlight = True
for o in (src, dup):
    o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons)); o.color = (0.78, 0.78, 0.78, 1)
bpy.data.objects['_TMP_V5_EyeR_SmoothJoin'].color = (0.06, 0.06, 0.07, 1); bpy.data.objects['V5_EyeR_dome'].color = (0.55, 0.7, 0.85, 1)
SHOWN = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome', '_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome', 'V5_PlushNose']
pc = np.vstack([P['NP']]).mean(0)
VIEWS = {'tight_nw': (tuple(pc), (0, -0.913, 0.407), 17), 'tight_axis': (tuple(pc), tuple(AX), 17),
         'graze_low': (tuple(pc), (0.25, -0.62, -0.74), 17), 'context_nw': ((478, -60, 234), (0, -0.913, 0.407), 36)}
for tag, head in (('before', src), ('after', dup)):
    show = set(SHOWN) | {head.name, '_UE_Cam'}
    for o in sc.objects: o.hide_render = o.name not in show
    for name, (tgt, d, ortho) in VIEWS.items():
        tgt = Vector(tgt); d = Vector(d).normalized()
        cam.location = tgt + d * 190; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho; cam.data.clip_start = 1; cam.data.clip_end = 5000
        sc.render.filepath = OUT + '%s_%s%s.png' % (name, tag, TAG if tag == 'after' else ''); bpy.ops.render.render(write_still=True)
print('RENDERS done', OUT)
print('NOT SAVED (script never calls save)')
