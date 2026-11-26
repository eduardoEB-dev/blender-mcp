# READ-ONLY: sharp-edge chains inside the approved strip (precut) -> lip crest/crease candidates; strip normal spread vs frame normal.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; ANG = float(globals().get('ANG', 20))
S = pickle.load(open(SD + 'strip.pkl', 'rb')); Z = set(S['Z'])
pre = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut']; bm = bmesh.new(); bm.from_mesh(pre); bm.faces.ensure_lookup_table()
nb = Vector((-0.591, -0.669, 0.32)).normalized()
zv = set(v for i in Z for v in bm.faces[i].verts)
print('strip verts %d, n.nb min %.3f p5 %.3f' % (len(zv), min(v.normal.dot(nb) for v in zv), np.percentile([v.normal.dot(nb) for v in zv], 5)))
sharp = [e for e in bm.edges if len(e.link_faces) == 2 and (e.link_faces[0].index in Z or e.link_faces[1].index in Z) and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal)) > ANG]
adj = {}
for e in sharp:
    a, b = e.verts; adj.setdefault(a, []).append((b, e)); adj.setdefault(b, []).append((a, e))
seen = set(); chains = []
for e0 in sharp:
    if e0 in seen: continue
    comp = []; st = [e0]; seen.add(e0)
    while st:
        e = st.pop(); comp.append(e)
        for v in e.verts:
            for (w, f) in adj[v]:
                if f not in seen: seen.add(f); st.append(f)
    L = sum(e.calc_length() for e in comp); vs = set(v for e in comp for v in e.verts)
    P = np.array([tuple(v.co) for v in vs]); dh = [math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal)) for e in comp]
    onplane = sum(1 for v in vs if abs(v.co.z - ZP) < 1e-4)
    chains.append((L, len(comp), P.min(0), P.max(0), np.median(dh), onplane, len(vs), comp))
chains.sort(key=lambda c: -c[0])
print('sharp edges (> %g deg) in strip: %d, chains %d' % (ANG, len(sharp), len(chains)))
for c in chains[:12]:
    print('  len %.2f mm edges %d dih med %.0f | verts %d on-plane %d | bb %s %s' % (c[0], c[1], c[4], c[6], c[5], c[2].round(2), c[3].round(2)))
bm.free()
