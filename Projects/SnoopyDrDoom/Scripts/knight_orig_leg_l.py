# Viewer's right leg (+X, figure's left) cut directly on Original_DogKnight. Same plane + keys as old Leg_L run of knight_leg_cut.py.
# Script works at origin, so object sits at x 0 during the cut, restored after; pieces shift +200 into RefOriginal.
from mathutils import Matrix
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
O = bpy.data.objects['Original_DogKnight']; rc = bpy.data.collections['RefOriginal']
if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
assert O.mode == 'OBJECT'; n0 = len(O.data.vertices); assert n0 == 94103, n0
B = bpy.data.objects.get('Original_DogKnight_whole')
if B:
    assert len(B.data.vertices) == 98589; m = B.data; bpy.data.objects.remove(B); bpy.data.meshes.remove(m); print('backup deleted')
TARGETS = ['Original_DogKnight']; LEG_NAME = 'Clean_Leg_L'; PICK_KEY = 'leg_l_seam'; H = -1.55; SEAM_C = (-0.25, -1.25); KEY_ANG = 120
src = open(r"G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_leg_cut.py", encoding='utf-8').read()
loc = O.location.copy(); O.location = (0, 0, 0)
try:
    exec(src, globals())
finally:
    O.location = loc
T = Matrix.Translation((200, 0, 0))
for n in ('Clean_Leg_L', 'GlueKey_Clean_Leg_L1', 'GlueKey_Clean_Leg_L2'):
    p = bpy.data.objects[n]; p.matrix_world = T @ p.matrix_world
    for c_ in list(p.users_collection): c_.objects.unlink(p)
    rc.objects.link(p)
L = bpy.data.objects['Clean_Leg_L']; vl = bpy.context.view_layer; vl.update()
assert len(O.data.vertices) < n0, 'cut not on object'
bm_ = bmesh.new(); bm_.from_mesh(L.data); print('leg bad', sum(1 for e in bm_.edges if len(e.link_faces) != 2), 'verts', len(bm_.verts), 'faces', len(bm_.faces)); bm_.free()
bm_ = bmesh.new(); bm_.from_mesh(O.data); print('body bad', sum(1 for e in bm_.edges if len(e.link_faces) != 2), 'verts', len(bm_.verts)); bm_.free()
for o in bpy.context.selected_objects: o.select_set(False)
vl.objects.active = L; L.select_set(True); vl.update()
print('O loc', O.location[:], 'visible', [o.name for o in vl.objects if o.visible_get() and o.type == 'MESH'])
SP = 'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6d989dd7-4daf-475a-bc6d-7dd9f4ea734f/scratchpad/'
for n, f in (('Original_DogKnight', 'ob.npz'), ('Clean_Leg_L', 'll.npz'), ('Clean_Leg_R', 'lr.npz')):
    o = bpy.data.objects[n]; me = o.data; V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); W = np.array(o.matrix_world); V = V @ W[:3, :3].T + W[:3, 3]
    me.calc_loop_triangles(); Tr = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', Tr); np.savez(SP + f, V=V, T=Tr.reshape(-1, 3))
    print(n, V.min(0).round(1), V.max(0).round(1))
bpy.ops.wm.save_mainfile(); print('saved', len(O.data.vertices))
