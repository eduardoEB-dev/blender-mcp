import bpy,bmesh,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(r'G:\Blender\blender-mcp\Projects\SnoopyCandle')
hat=bpy.data.objects['_SC_Rest']
if bpy.context.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
path=Path(bpy.data.filepath);backup=path.with_name('SnoopyCandle_V4_pre_internal_brim_joint.blend')
if not backup.exists():bpy.ops.wm.save_as_mainfile(filepath=str(backup),copy=True)
right=[list(hat.matrix_world@v.co) for v in hat.data.vertices if v.select]
if len(right)==42:(ROOT/'Scripts/brim_protected_right.json').write_text(json.dumps(right,indent=2))
def boolop(ob,cut,op):
 m=ob.modifiers.new('_ProtectedJoint','BOOLEAN');m.object=cut;m.operation=op;m.solver='MANIFOLD'
 bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 ob.modifiers.clear();ob.data=me
def box(name,lo,hi):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(Vector(lo)+Vector(hi))/2)
 o=bpy.context.object;o.name=name;o.dimensions=Vector(hi)-Vector(lo);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return o
def make(name,V,F):
 me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update();ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);return ob
def bvh(ob):return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[list(p.vertices) for p in ob.data.polygons])
for o in list(bpy.data.objects):
 if o.name.startswith('_PJ_'):bpy.data.objects.remove(o,do_unlink=True)
d=np.load(ROOT/'Scripts/brim_original_loft.npz');anchor=np.array([240.71409606933594,0,0])
V=(d['brim_V']-anchor-np.array([0,0,80]))*1.5+anchor
B=make('_PJ_visible_brim',V.tolist(),d['brim_F'].tolist())
for i,(lo,hi) in enumerate([((205,-30.6,240),(220,-15,285)),((268,-9.3,240),(300,25,285))]):
 lo=(np.array(lo)-anchor-np.array([0,0,80]))*1.5+anchor
 hi=(np.array(hi)-anchor-np.array([0,0,80]))*1.5+anchor
 tool=box('_PJ_corner',lo.tolist(),hi.tolist());boolop(B,tool,'DIFFERENCE');bpy.data.objects.remove(tool,do_unlink=True)
bv=bvh(B)
for file in ['brim_protected_left.json','brim_protected_right.json']:
 P=[Vector(p) for p in json.loads((ROOT/'Scripts'/file).read_text())]
 ds=[bv.find_nearest(p)[3] for p in P]
 print(file,'minimum distance from original visible brim',min(ds),'maximum',max(ds))
 print('nearby',[list(p) for p,d in zip(P,ds) if d<.5])
print('visible brim v/f',len(B.data.vertices),len(B.data.polygons))
B.hide_set(True);B.hide_render=True
