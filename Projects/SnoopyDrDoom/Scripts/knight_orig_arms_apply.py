# Live: put knight_orig_arms.py result on Original_DogKnight. Globals SP. Pieces in RefOriginal at x+200.
import bpy, bmesh, json, numpy as np
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
O = bpy.data.objects['Original_DogKnight']; rc = bpy.data.collections['RefOriginal']; s = O.scale[0]
assert O.mode == 'OBJECT' and len(O.data.vertices) == 88154, len(O.data.vertices)
def new(name, f, k=1.0):
    d = np.load(SP + f); m = bpy.data.meshes.new(name); m.from_pydata((d['V'] / k).tolist(), [], d['T'].tolist()); m.update(); return m
t = np.load(SP + 'torso.npz'); me = new('Original_DogKnight', 'torso.npz', s); old = O.data; O.data = me; bpy.data.meshes.remove(old)
assert len(O.data.vertices) == len(t['V']), 'swap failed'
P = {'Clean_Arm_L': 'arm_l.npz', 'Clean_Arm_R': 'arm_r.npz'}; P.update(json.load(open(SP + 'arm_parts.json'))); sel = None
for name, f in P.items():
    o = bpy.data.objects.new(name, new(name, f)); rc.objects.link(o); o.location = (200, 0, 0); o.color = (.75, .75, .78, 1); sel = sel or o
    bm = bmesh.new(); bm.from_mesh(o.data); print(name, len(o.data.vertices), [round(x, 1) for x in o.dimensions], 'bad', sum(len(e.link_faces) != 2 for e in bm.edges)); bm.free()
bm = bmesh.new(); bm.from_mesh(O.data); print('Original', len(O.data.vertices), 'bad', sum(len(e.link_faces) != 2 for e in bm.edges), O.location[:]); bm.free()
vl = bpy.context.view_layer; vl.update()
for o in bpy.context.selected_objects: o.select_set(False)
vl.objects.active = sel; sel.select_set(True); vl.update()
bpy.ops.wm.save_mainfile(); print('saved', len(bpy.data.objects['Original_DogKnight'].data.vertices))
