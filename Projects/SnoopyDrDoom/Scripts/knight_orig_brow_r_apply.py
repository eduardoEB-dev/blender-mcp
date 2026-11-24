# Live: put knight_orig_brow_r.py result on Original_DogKnight + new Clean_Brow_R. Globals SP.
import bpy, bmesh, numpy as np
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
O = bpy.data.objects['Original_DogKnight']; rc = bpy.data.collections['RefOriginal']; s = O.scale[0]
assert O.mode == 'OBJECT' and len(O.data.vertices) == 85768, len(O.data.vertices)
assert 'Clean_Brow_R' not in bpy.data.objects
def new(name, f, k=1.0):
    d = np.load(SP + f); m = bpy.data.meshes.new(name); m.from_pydata((d['V'] / k).tolist(), [], d['T'].tolist()); m.update(); return m
h = np.load(SP + 'head.npz'); me = new('Original_DogKnight', 'head.npz', s); old = O.data
for mt in old.materials: me.materials.append(mt)
O.data = me; bpy.data.meshes.remove(old); assert len(O.data.vertices) == len(h['V']), 'swap failed'
o = bpy.data.objects.new('Clean_Brow_R', new('Clean_Brow_R', 'p_Brow_R.npz')); rc.objects.link(o); o.location = (200, 0, 0); o.color = (.05, .05, .05, 1)
e = bpy.data.objects['Clean_Eye_L'].data
for mt in e.materials: o.data.materials.append(mt)
vl = bpy.context.view_layer; vl.update()
for x in bpy.context.selected_objects: x.select_set(False)
vl.objects.active = o; o.select_set(True); vl.update()
def bad(x):
    bm = bmesh.new(); bm.from_mesh(x.data); n = sum(len(q.link_faces) != 2 for q in bm.edges); bm.free(); return n
print('Original', len(O.data.vertices), 'bad', bad(O), 'Brow', len(o.data.vertices), 'bad', bad(o), [round(x, 2) for x in o.dimensions])
assert bad(O) == 0 and bad(o) == 0, 'pinch'
bpy.ops.wm.save_mainfile(); print('saved', bpy.data.is_dirty, len(bpy.data.objects['Original_DogKnight'].data.vertices))
