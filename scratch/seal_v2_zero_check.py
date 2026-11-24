import bpy,bmesh,json
for name in ['_SC_Rest_Rebuild','hat_BEFORE_SMOOTH_PLANE_SEAL_V2']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);M=o.matrix_world
 fs=[f for f in bm.faces if f.calc_area()<1e-18];print(name,[(len(f.verts),[round((M@v.co).z,5) for v in f.verts]) for f in fs]);bm.free()
