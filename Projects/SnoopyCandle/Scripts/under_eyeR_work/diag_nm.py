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
zone_verts = set(v for f in zf for v in f.verts)
bmesh.ops.delete(bm, geom=zf, context='FACES_ONLY')
for t in P['T']:
    bm.faces.new([verts[i] for i in t], ex if ex.is_valid else None)
loose = [v for v in zone_verts if v.is_valid and not v.link_faces]
nloose = len(loose); bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.normal_update()
bm.to_mesh(dup.data); dup.data.update(); bm.free()
print('APPLY zone faces removed', len(zf), 'new tris', len(P['T']), 'new verts', len(P['NP']) + len(P['EBV']), 'loose verts removed', nloose,
      '| verts', len(src.data.vertices), '->', len(dup.data.vertices))


bm=bmesh.new(); bm.from_mesh(dup.data)
c0=np.array([479.07,-53.40,245.14])
for e in bm.edges:
    if not e.is_manifold:
        p=[v.co for v in e.verts]; print('NM edge', [tuple(round(x,3) for x in q) for q in p], 'nfaces', len(e.link_faces), 'idx', [v.index for v in e.verts])
