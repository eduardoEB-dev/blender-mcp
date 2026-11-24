# Live: put offline result on Original_DogKnight. Globals SP. Pieces Clean_Body_Lower + Clean_Dowel_Belt1/2 in RefOriginal at x+200.
import bpy, json, numpy as np
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
O = bpy.data.objects['Original_DogKnight']; rc = bpy.data.collections['RefOriginal']; s = O.scale[0]
assert O.mode == 'OBJECT' and len(O.data.vertices) == 89568, len(O.data.vertices)
b = np.load(SP + 'body.npz'); l = np.load(SP + 'lower.npz'); dw = json.load(open(SP + 'dowels.json'))
def new(name, V, F):
    m = bpy.data.meshes.new(name); m.from_pydata(V, [], F); m.update(); return m
me = new('Original_DogKnight', (b['V'] / s).tolist(), b['T'].tolist()); old = O.data; O.data = me; bpy.data.meshes.remove(old)
assert len(O.data.vertices) == len(b['V']), 'swap failed'
def part(name, m):
    o = bpy.data.objects.new(name, m); rc.objects.link(o); o.location = (200, 0, 0); return o
L = part('Clean_Body_Lower', new('Clean_Body_Lower', l['V'].tolist(), l['T'].tolist()))
for k, (V, F) in dw.items(): part(k, new(k, V, F))
vl = bpy.context.view_layer; vl.update()
for o in bpy.context.selected_objects: o.select_set(False)
vl.objects.active = L; L.select_set(True); vl.update()
print('Original', len(O.data.vertices), O.location[:], 'Lower', len(L.data.vertices), [round(x, 1) for x in L.dimensions])
print('visible', [o.name for o in vl.objects if o.visible_get() and o.type == 'MESH'])
bpy.ops.wm.save_mainfile(); print('saved', len(bpy.data.objects['Original_DogKnight'].data.vertices))
