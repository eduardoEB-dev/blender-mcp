# Apply PlushDog_Smooth (same topology) into PlushDog: copy vert coords, remove preview, save. Backup blend + pre-smooth STL first.
import bpy, bmesh, numpy as np
from pathlib import Path
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend'
if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
bk=path.with_name('SnoopyCandle_V4_pre_body_smooth.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
D=bpy.data.objects['PlushDog']; P=bpy.data.objects['PlushDog_Smooth']
assert len(D.data.vertices)==len(P.data.vertices) and len(D.data.polygons)==len(P.data.polygons)
co=np.empty(len(P.data.vertices)*3); P.data.vertices.foreach_get('co',co)
D.data.vertices.foreach_set('co',co); D.data.update()
m=P.data; bpy.data.objects.remove(P,do_unlink=True); bpy.data.meshes.remove(m)
bm=bmesh.new(); bm.from_mesh(D.data); bad=sum(not e.is_manifold for e in bm.edges); vol=abs(bm.calc_volume())*D.matrix_world.to_scale()[0]**3; bm.free()
D['smooth']='inplace_s25_z45-55_pins0.5'
bpy.ops.wm.save_mainfile(); print('applied v',len(D.data.vertices),'bad',bad,'vol',round(vol,1))
