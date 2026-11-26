# Display-only: pinned crest/crease chains (+ fan hubs) of the strip as an edge overlay _TMP_EarL_CrestPinned (in front); frame strip.
import bpy, bmesh, pickle, numpy as np
from mathutils import Vector
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
R2 = pickle.load(open(SD + 'rebuild2.pkl', 'rb')); cr = set(R2['crest']); sv = set(R2['sv'])
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; coll = D.users_collection[0]
src = bmesh.new(); src.from_mesh(D.data); src.verts.ensure_lookup_table()
hubs = [v.index for v in src.verts if v.index in sv and len(v.link_edges) > 15]
b = bmesh.new(); vm = {}
def nv(v):
    if v.index not in vm: vm[v.index] = b.verts.new(v.co + v.normal * 0.02)
    return vm[v.index]
ne = 0
for e in src.edges:
    a, c = e.verts
    if (a.index in cr and c.index in cr) or a.index in hubs or c.index in hubs:
        b.edges.new((nv(a), nv(c))); ne += 1
name = '_TMP_EarL_CrestPinned'; me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); b.to_mesh(me); b.free(); src.free()
o = bpy.data.objects.get(name) or bpy.data.objects.new(name, me); o.data = me
if o.name not in coll.objects: coll.objects.link(o)
o.show_in_front = True; o.color = (1, 0, 0, 1); o.hide_set(False)
print('overlay edges', ne, 'hubs', len(hubs))
tgt = Vector((420.5, -36.5, 260.5)); d = Vector((0.522, 0.774, -0.359))
for w in bpy.context.window_manager.windows:
    for a in w.screen.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces.active; r = sp.region_3d; sp.shading.type = 'SOLID'; r.view_location = tgt; r.view_rotation = (-d).to_track_quat('Z', 'Y'); r.view_distance = 40; a.tag_redraw(); break
    break
print('framed strip at', tuple(tgt))
