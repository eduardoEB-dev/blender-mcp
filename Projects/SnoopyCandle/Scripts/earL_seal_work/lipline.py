# READ-ONLY: lip lower border = edges between dense lip faces (max edge < DENSE) and coarser slope faces, in the slope area.
# Order into a polyline by projecting onto the principal direction; report gaps, kinks and height profile.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
DENSE = float(globals().get('DENSE', 0.25)); ZP = 259.62
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.new(); bm.from_mesh(D.data)
box = lambda p: 409.0 < p.x < 425.0 and -42.5 < p.y < -26.0 and 255.0 < p.z < 265.5
F = [f for f in bm.faces if box(f.calc_center_median())]
dense = set(f for f in F if max(e.calc_length() for e in f.edges) < DENSE and not all(abs(v.co.z - ZP) < 1e-4 for v in f.verts))
coarse = set(f for f in F if f not in dense and not all(abs(v.co.z - ZP) < 1e-4 for v in f.verts))
be = [e for f in dense for e in f.edges if any(g in coarse for g in e.link_faces)]
be = list(set(be)); vs = list(set(v for e in be for v in e.verts))
P = np.array([tuple(v.co) for v in vs]); c = P.mean(0); _, _, W = np.linalg.svd(P - c); t = (P - c) @ W[0]
o = np.argsort(t); P = P[o]; t = t[o]
if P[0, 0] > P[-1, 0]: P = P[::-1]; t = -t[::-1]
print('dense faces %d, coarse %d, border edges %d, border verts %d; principal dir %s' % (len(dense), len(coarse), len(be), len(vs), W[0].round(3)))
gaps = np.linalg.norm(np.diff(P, axis=0), axis=1)
print('border extent: from %s to %s, length along dir %.2f mm; largest gaps between consecutive verts: %s' % (P[0].round(2), P[-1].round(2), abs(t[-1] - t[0]), [(round(g, 2), tuple(P[i].round(2))) for i, g in sorted(enumerate(gaps), key=lambda x: -x[1])[:5]]))
# sample profile every ~1 mm along the principal direction: mean point + spread normal to the line
tt = (P - c) @ W[0]; out = []
for s in np.arange(tt.min(), tt.max() + 1e-6, 1.0):
    k = np.abs(tt - s) < 0.5
    if k.any(): q = P[k]; out.append((round(float(s), 1), tuple(q.mean(0).round(2)), round(float(np.linalg.norm(q - q.mean(0), axis=1).max()), 2)))
for r in out: print('   s %5.1f  mean %s  spread %.2f' % r)
pickle.dump(dict(P=P), open(SD + 'lipline.pkl', 'wb'))
bm.free()
