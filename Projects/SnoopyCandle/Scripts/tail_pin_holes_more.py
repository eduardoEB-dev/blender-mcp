# Add 2 more filament-pin holes (D2 x 4 each side) to tail joint -> 3 pins in a triangle with the center one (tail_pin_hole.py).
# Spots from probe: centroid + long axis*-7.5 (tip 6.86 thick) and + short axis*6 (6.38 thick).
import bpy, bmesh, numpy as np
from pathlib import Path
from mathutils import Vector
ZP=45.0; D=2.0; DEP=4.0
c=np.array([239.25,79.36]); ax=np.array([-0.804,0.595]); bx=np.array([-ax[1],ax[0]])
dog=bpy.data.objects['PlushDog']; tip=bpy.data.objects['PlushTailTip']
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
# orientation of short axis must match probe (svd vt[1]); probe printed thick side at +6 along vt[1]: recompute same way
bm=bmesh.new(); bm.from_mesh(tip.data); bm.transform(tip.matrix_world)
P=np.array([v.co[:2] for f in bm.faces if f.normal.z>0.999 and abs(f.calc_center_median().z-ZP)<0.01 for v in f.verts]); bm.free()
u,s,vt=np.linalg.svd(P-P.mean(0)); ax=vt[0]; bx=vt[1]
spots=[c+ax*-7.5, c+bx*6.0]
print('spots',[tuple(np.round(p,2)) for p in spots])
def diff(o,cyl):
    m=o.modifiers.new('b','BOOLEAN'); m.object=cyl; m.operation='DIFFERENCE'; m.solver='MANIFOLD'; bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; nm=old.name; o.data=me; assert o.data==me; bpy.data.meshes.remove(old); me.name=nm
for p in spots:
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=D/2,depth=2*DEP,location=(p[0],p[1],ZP)); cyl=bpy.context.object; bpy.context.view_layer.update()
    diff(dog,cyl); diff(tip,cyl); m=cyl.data; bpy.data.objects.remove(cyl,do_unlink=True); bpy.data.meshes.remove(m)
for o in (dog,tip):
    b=bmesh.new(); b.from_mesh(o.data); print(o.name,'bad',sum(not e.is_manifold for e in b.edges)); b.free()
dog['tail_pin']=tip['tail_pin']='3x filament 1.75 pins, holes D2 x 4 each side: center (239.25,79.36) + '+', '.join(f'({p[0]:.2f},{p[1]:.2f})' for p in spots)
bpy.ops.wm.save_mainfile(); print('saved')
