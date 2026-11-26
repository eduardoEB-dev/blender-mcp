import bpy, bmesh, pickle, math
from mathutils import Vector
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
CH = pickle.load(open(SD + 'crease_hub.pkl', 'rb')); crest = set(CH['crest']); prot = set(CH['prot']); pathv = set(CH['pathv'])
me = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data; pc = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precrease']
bm = bmesh.new(); bm.from_mesh(me); L = bm.verts.layers.int['oid']
p = Vector((414.77, -32.78, 259.82))
for v in sorted(bm.verts, key=lambda v: (v.co - p).length)[:14]:
    o = v[L]; mv = (v.co - pc.vertices[o].co).length if o >= 0 else -1
    print(o, tuple(round(x, 3) for x in v.co), 'moved %.4f' % mv, 'crest' if o in crest else '', 'path' if o in pathv else '', 'PROT' if o in prot else '', 'faces', len(v.link_faces))
bm.free()
