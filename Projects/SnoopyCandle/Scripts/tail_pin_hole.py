# Filament pin (1.75 mm, ~7.5 long) joint between PlushDog tail stump and PlushTailTip at z45 glue face.
# Hole D x DEP into each side, centered on area centroid of the tip's glue face. Both are bed faces -> no supports.
import bpy, bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ZP=45.0; D=2.0; DEP=4.0
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend'
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
bk=path.with_name('SnoopyCandle_V4_pre_tail_pin.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
dog=bpy.data.objects['PlushDog']; tip=bpy.data.objects['PlushTailTip']
bm=bmesh.new(); bm.from_mesh(tip.data); bm.transform(tip.matrix_world)
fs=[f for f in bm.faces if f.normal.z>0.999 and abs(f.calc_center_median().z-ZP)<0.01]
A=sum(f.calc_area() for f in fs); c=sum((f.calc_center_median()*f.calc_area() for f in fs),Vector())/A
t=BVHTree.FromBMesh(bm); h=t.ray_cast(Vector((c.x,c.y,ZP-0.01)),Vector((0,0,-1))); bm.free()
print('glue face',round(A),'mm2 centroid',tuple(round(x,2) for x in c),'tip thickness at centroid',round(ZP-h[0].z,2) if h[0] else None)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=D/2,depth=2*DEP,location=(c.x,c.y,ZP)); cyl=bpy.context.object
bpy.context.view_layer.update()
def diff(o):
    m=o.modifiers.new('b','BOOLEAN'); m.object=cyl; m.operation='DIFFERENCE'; m.solver='MANIFOLD'; bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; nm=old.name; o.data=me; assert o.data==me; bpy.data.meshes.remove(old); me.name=nm
    b=bmesh.new(); b.from_mesh(o.data); bad=sum(not e.is_manifold for e in b.edges); b.free(); return bad
print('dog bad',diff(dog),'tip bad',diff(tip))
m=cyl.data; bpy.data.objects.remove(cyl,do_unlink=True); bpy.data.meshes.remove(m)
dog['tail_pin']=tip['tail_pin']=f'filament 1.75 pin, hole D{D} x {DEP} each side at ({c.x:.2f},{c.y:.2f})'
bpy.ops.wm.save_mainfile(); print('saved')
