import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(r'D:\Blender\blender-mcp\Projects\SnoopyCandle')
hat=bpy.data.objects['_SC_Rest'];brim=bpy.data.objects['_SC_Piece'];source=bpy.data.objects['PlushHat']
def bv(ob,matrix):
 ob.data.calc_loop_triangles()
 return BVHTree.FromPolygons([matrix@v.co for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles],all_triangles=True)
H=bv(hat,hat.matrix_world);B=bv(brim,hat.matrix_world)
protected=[Vector(p) for f in ['brim_protected_left.json','brim_protected_right.json'] for p in json.loads((root/'Scripts'/f).read_text())]
error=max(H.find_nearest(p)[3] for p in protected)
assert error<.003,error
checked=0;changed=[];zf=hat['candle_seat_z']
source.data.calc_loop_triangles();vs=[source.matrix_world@v.co for v in source.data.vertices]
for t in source.data.loop_triangles:
 p=sum((vs[i] for i in t.vertices),Vector())/3
 if p.z>=zf-.5 or B.find_nearest(p)[3]<.75:continue
 checked+=1;d=H.find_nearest(p)[3]
 if d>.01:changed.append((list(p),d))
print('Original exterior face centers checked',checked,'changed away from brim',len(changed),'max marked seam error mm',error)
assert not changed,changed[:6]
for ob in [hat,brim]:
 bm=bmesh.new();bm.from_mesh(ob.data)
 assert all(e.is_manifold for e in bm.edges),ob.name
 assert all(v.link_faces for v in bm.verts),ob.name
 print(ob.name,'vertices',len(bm.verts),'faces',len(bm.faces),'closed; no loose vertices')
 bm.free()
for ob in list(bpy.data.objects):
 if ob.name.startswith('_FP_') or ob.name=='_ProtectedBrimOriginal':bpy.data.objects.remove(ob,do_unlink=True)
hat['original_exterior_faces_verified']=checked
brim['core_skin_inset_mm']=3.;brim['internal_extra_depth_mm']=3.
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
