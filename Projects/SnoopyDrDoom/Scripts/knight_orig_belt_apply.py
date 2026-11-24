# Live: put knight_orig_belt.py result on Original_DogKnight. Globals SP. New pieces in RefOriginal at x+200.
import bpy, numpy as np
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
O = bpy.data.objects['Original_DogKnight']; rc = bpy.data.collections['RefOriginal']; s = O.scale[0]
assert O.mode == 'OBJECT' and len(O.data.vertices) == 87624, len(O.data.vertices)
def new(name, f, k=1.0):
    d = np.load(SP + f); m = bpy.data.meshes.new(name); m.from_pydata((d['V'] / k).tolist(), [], d['T'].tolist()); m.update(); return m
u = np.load(SP + 'upper.npz'); me = new('Original_DogKnight', 'upper.npz', s); old = O.data; O.data = me; bpy.data.meshes.remove(old)
assert len(O.data.vertices) == len(u['V']), 'swap failed'
sel = None
for name, f, col in (('Clean_Belt', 'belt.npz', (.4, .22, .1, 1)), ('Clean_Buckle', 'buckle.npz', (.85, .65, .1, 1)), ('Clean_Button_Pouch', 'button.npz', (.85, .65, .1, 1)), ('Clean_Dowel_Buckle', 'dowel_buckle.npz', (.8, .8, .8, 1))):
    o = bpy.data.objects.new(name, new(name, f)); rc.objects.link(o); o.location = (200, 0, 0); o.color = col; sel = sel or o
    print(name, len(o.data.vertices), [round(x, 1) for x in o.dimensions])
vl = bpy.context.view_layer; vl.update()
for o in bpy.context.selected_objects: o.select_set(False)
vl.objects.active = sel; sel.select_set(True); vl.update()
print('Original', len(O.data.vertices), O.location[:]); print('visible', [o.name for o in vl.objects if o.visible_get() and o.type == 'MESH'])
bpy.ops.wm.save_mainfile(); print('saved', len(bpy.data.objects['Original_DogKnight'].data.vertices))
