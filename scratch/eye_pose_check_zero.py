import bpy,bmesh,numpy as np
for name in ['PlushDog','_EYE_POSE_Head']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bad=[f for f in bm.faces if f.calc_area()<1e-18];print(name,'zero',len(bad),'sample',[(tuple(o.matrix_world@f.calc_center_median())) for f in bad[:5]]);bm.free()
