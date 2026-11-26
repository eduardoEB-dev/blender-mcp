import bpy, bmesh, math, pickle
from mathutils import Vector
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
crest = set(pickle.load(open(SD + 'crease_hub.pkl', 'rb'))['crest'])
P0 = Vector((424.5, -40.0, 264.6))
bm = bmesh.new(); bm.from_mesh(bpy.data.meshes['_TMP_Head_V5_EarLSealed_prejunction']); L = bm.verts.layers.int['oid']
def cls(v):
    c = []
    if v.co.z >= 264.97: c.append('top')
    if v[L] in crest: c.append('crest')
    if (v.co - P0).length >= 1.8: c.append('ring')
    return '/'.join(c) or 'free'
for e in bm.edges:
    if (e.verts[0].co - P0).length > 2.0 or len(e.link_faces) != 2: continue
    d = math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))
    if d < 100: continue
    print('edge %.1f deg len %.3f verts %s' % (d, e.calc_length(), [(tuple(round(x, 3) for x in v.co), cls(v), len(v.link_edges)) for v in e.verts]))
    for f in e.link_faces: print('     face area %.5f n %s verts %s' % (f.calc_area(), tuple(round(x, 2) for x in f.normal), [cls(v) for v in f.verts]))
bm.free()
