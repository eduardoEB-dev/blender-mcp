# Apply Clean_Ear_L (offline result final_live.npz) to live Original_DogKnight. Globals: NPZ, EXPECT
import bpy, bmesh, numpy as np
assert bpy.data.filepath.endswith('DoomSnoopy.blend'), bpy.data.filepath
o=bpy.data.objects['Original_DogKnight']
if o.mode!='OBJECT':
    bpy.context.view_layer.objects.active=o
    with bpy.context.temp_override(active_object=o, object=o):
        bpy.ops.object.mode_set(mode='OBJECT')
assert o.mode=='OBJECT', o.mode
assert len(o.data.vertices)==EXPECT, len(o.data.vertices)
d=np.load(NPZ); Mi=o.matrix_world.inverted()
from mathutils import Vector
def mesh(name,V,L,F):
    me=bpy.data.meshes.new(name)
    loc=[tuple(Mi@Vector(v)) for v in V]
    idx=np.r_[0,np.cumsum(L)]; faces=[tuple(int(x) for x in F[idx[i]:idx[i+1]]) for i in range(len(L))]
    me.from_pydata(loc,[],faces); me.update(); return me
def bad(me):
    bm=bmesh.new(); bm.from_mesh(me); n=sum(1 for e in bm.edges if len(e.link_faces)!=2); bm.free(); return n
old=o.data; nb=mesh('Original_DogKnight',d['bodyV'],d['bodyL'],d['bodyF'])
o.data=nb; assert o.data==nb
coll=o.users_collection[0]
def newobj(name,me):
    if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])
    ob=bpy.data.objects.new(name,me); coll.objects.link(ob); ob.matrix_world=o.matrix_world.copy(); return ob
pe=newobj('Clean_Ear_L',mesh('Clean_Ear_L',d['pieceV'],d['pieceL'],d['pieceF']))
for i in (1,2):
    kv=d[f'key{i}']; kf=d[f'key{i}F']
    newobj(f'GlueKey_Clean_Ear_L{i}',mesh(f'GlueKey_Clean_Ear_L{i}',kv,np.full(len(kf),4),kf.ravel()))
if old.users==0: bpy.data.meshes.remove(old)
pm=bpy.data.objects.get('PickMarks')
if pm: bpy.data.meshes.remove(pm.data)
bpy.ops.wm.save_mainfile()
print('saved', len(o.data.vertices), bad(o.data), len(pe.data.vertices), bad(pe.data))
