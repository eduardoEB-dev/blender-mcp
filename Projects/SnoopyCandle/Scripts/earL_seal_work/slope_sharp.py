import bpy, bmesh, math, pickle
from mathutils import Vector
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
S = pickle.load(open(SD + 'slope.pkl', 'rb')); patch = set(S['oids']); crest = set(pickle.load(open(SD + 'crease_hub.pkl', 'rb'))['crest']); c0 = Vector(S['c0'])
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; bm = bmesh.from_edit_mesh(D.data); L = bm.verts.layers.int['oid']
PV = set(v for v in bm.verts if (v.co - c0).length < 11 and (v[L] in patch or v[L] == -3)); PF = set(f for f in bm.faces if all(v in PV for v in f.verts))
def dh(e): return math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))
rows = []
for e in set(e for f in PF for e in f.edges):
    if len(e.link_faces) != 2 or not all(g in PF for g in e.link_faces): continue
    d = dh(e)
    if d < 20: continue
    rows.append((round(d, 1), tuple(round(x, 2) for x in (e.verts[0].co + e.verts[1].co) / 2), [('C' if v[L] in crest else 'n' if v[L] == -3 else '.') + str(len(v.link_edges)) for v in e.verts], round(e.calc_length(), 3)))
rows.sort(reverse=True)
print('patch-interior edges >20 deg: %d' % len(rows))
for r in rows[:16]: print('  ', r)
hv = [(len(v.link_edges), tuple(round(x, 2) for x in v.co), v[L] in crest) for v in PV if len(v.link_edges) > 12]; print('valence>12 verts:', hv)
