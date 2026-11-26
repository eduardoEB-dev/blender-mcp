# READ-ONLY prediction: fit cubic height field (frame ns) to the sound ring + lip-crease verts around the proposed patch; predicted displacement
# of patch-interior verts; predicted overlap vs hats at SEATED transforms (GreenCurve translation 0 recorded; V5_HatRest identity).
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
S = pickle.load(open(SD + 'slope.pkl', 'rb')); c0 = Vector(S['c0']); ns = Vector(S['ns'])
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.from_edit_mesh(D.data); L = bm.verts.layers.int['oid']
by = {v[L]: v for v in bm.verts}
patchv = set(by[o] for o in S['oids'] if o in by)
fs = set()
for fo in S['faces']:
    vs = [by[o] for o in fo if o in by]
    if len(vs) == len(fo):
        c = set(vs[0].link_faces)
        for x in vs[1:]: c &= set(x.link_faces)
        fs |= c
bnd = set(v for f in fs for e in f.edges if sum(1 for g in e.link_faces if g in fs) == 1 for v in e.verts)
inner = [v for v in patchv if v not in bnd]
ring = set(w for v in bnd for e in v.link_edges for w in [e.other_vert(v)] if w not in patchv)
ring |= set(w for v in list(ring) for e in v.link_edges for w in [e.other_vert(v)] if w not in patchv)
samp = list(ring | bnd)
e1 = ns.orthogonal().normalized(); e2 = ns.cross(e1)
def uvh(p): q = p - c0; return q.dot(e1), q.dot(e2), q.dot(ns)
U = np.array([uvh(v.co) for v in samp]); x, y, z = U.T
def basis(x, y): return np.c_[np.ones_like(x), x, y, x * x, x * y, y * y, x ** 3, x * x * y, x * y * y, y ** 3]
cf, *_ = np.linalg.lstsq(basis(x, y), z, rcond=None); r = np.abs(basis(x, y) @ cf - z)
print('fit samples %d (sound ring 2 rows + patch boundary); residual p50 %.3f p95 %.3f max %.3f' % (len(samp), np.median(r), np.percentile(r, 95), r.max()))
UI = np.array([uvh(v.co) for v in inner]); dz = basis(UI[:, 0], UI[:, 1]) @ cf - UI[:, 2]
print('patch interior verts %d: predicted change along normal (+out) p5 %.3f p50 %.3f p95 %.3f min %.3f max %.3f' % (len(inner), np.percentile(dz, 5), np.median(dz), np.percentile(dz, 95), dz.min(), dz.max()))
newp = [v.co + ns * d for v, d in zip(inner, dz)]
for hn in ['_TMP_Hat_GreenCurve', 'V5_HatRest']:
    h = bpy.data.objects[hn]; Ms = Matrix.Identity(4) if hn == '_TMP_Hat_GreenCurve' else h.matrix_world
    T = BVHTree.FromPolygons([Ms @ v.co for v in h.data.vertices], [tuple(p.vertices) for p in h.data.polygons])
    def pen(pts):
        out = []
        for p in pts:
            q = T.find_nearest(p, 2.0)
            if q[0] is not None and (p - q[0]).dot(q[1]) < -1e-4: out.append((q[3], tuple(round(c, 2) for c in p)))
        return out
    a = pen([v.co for v in patchv]); b = pen(newp + [v.co for v in bnd])
    print('%-20s (seated) head verts inside hat: current patch %d (max %.3f) | predicted rebuilt %d (max %.3f) %s' % (hn, len(a), max([d for d, _ in a] or [0]), len(b), max([d for d, _ in b] or [0]), sorted(b, reverse=True)[:3]))
