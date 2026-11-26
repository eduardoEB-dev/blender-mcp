# Leg R piece from the whole original: same plane + keys as knight_leg_cut.py. New objects Clean_Leg_R + GlueKey_Clean_Leg_R1/2 in collection Clean, in place.
TARGETS = ['Knight_Clean']; LEG_NAME = 'Clean_Leg_R'
src = open(r"G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_leg_cut.py", encoding='utf-8').read().replace("bpy.ops.object.mode_set(mode='OBJECT')", "pass")
exec(src, globals())
col = bpy.data.collections['Clean']
for n in ('Clean_Leg_R', 'GlueKey_Clean_Leg_R1', 'GlueKey_Clean_Leg_R2'):
    o = bpy.data.objects[n]
    for c_ in list(o.users_collection): c_.objects.unlink(o)
    col.objects.link(o)
K = bpy.data.objects['Knight_Clean']; L = bpy.data.objects['Clean_Leg_R']
bm_ = bmesh.new(); bm_.from_mesh(K.data); print('body bad edges', sum(1 for e in bm_.edges if len(e.link_faces) != 2), 'verts', len(bm_.verts)); bm_.free()
bm_ = bmesh.new(); bm_.from_mesh(L.data); print('leg bad edges', sum(1 for e in bm_.edges if len(e.link_faces) != 2), 'verts', len(bm_.verts), 'faces', len(bm_.faces)); bm_.free()
vl = bpy.context.view_layer
for o in bpy.context.selected_objects: o.select_set(False)
vl.objects.active = L; L.select_set(True); vl.update()
print('visible', [o.name for o in vl.objects if o.visible_get() and o.type == 'MESH'])
bpy.ops.wm.save_mainfile(); print('saved', len(K.data.vertices), len(L.data.vertices), [c.name for c in L.users_collection])
