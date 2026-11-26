# READ-ONLY: under-brim junction near P0 on current sealed preview: verts within R, crease membership, hat contact/overlap, dihedral, slivers
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
P0 = Vector((424.5, -40.0, 264.6)); R = 2.5
CH = pickle.load(open(SD + 'crease_hub.pkl', 'rb')); crest = set(CH['crest'])
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.new(); bm.from_mesh(D.data); L = bm.verts.layers.int['oid']
def T(n):
    o = bpy.data.objects[n]; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
hats = {n: T(n) for n in ['V5_HatRest', '_TMP_Hat_GreenCurve']}; TB = T('V5_Brim')
vs = [v for v in bm.verts if (v.co - P0).length < R]
print('verts within %.1f mm: %d; crease %d; z max %.3f; verts at z>=264.97 (top flat) %d' % (R, len(vs), sum(1 for v in vs if v[L] in crest), max(v.co.z for v in vs), sum(1 for v in vs if v.co.z >= 264.97)))
for n, t in hats.items():
    c = 0; pen = []
    for v in vs:
        h = t.find_nearest(v.co, 0.5)
        if h[0] is None: continue
        if h[3] < 0.05: c += 1
        if (v.co - h[0]).dot(h[1]) < -1e-4: pen.append(h[3])
    print('  %-20s contact<0.05 %d, head verts inside hat %d (max depth %.3f)' % (n, c, len(pen), max(pen) if pen else 0))
fs = set(f for v in vs for f in v.link_faces)
def minang(f):
    p = [v.co for v in f.verts]; return min(math.degrees((p[(k + 1) % len(p)] - p[k]).angle(p[k - 1] - p[k], 0)) for k in range(len(p)))
dh = sorted([(math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)), tuple(round(x, 2) for x in (e.verts[0].co + e.verts[1].co) / 2)) for f in fs for e in f.edges if len(e.link_faces) == 2], reverse=True)
print('faces %d; min angle <5 deg %d (min %.2f); top dihedrals %s' % (len(fs), sum(1 for f in fs if minang(f) < 5), min(minang(f) for f in fs), dh[:6:2]))
bm.free()
