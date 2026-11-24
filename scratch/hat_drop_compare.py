import bpy,bmesh,json
for name in ['hat_BEFORE_EDGE_DROP_FIX','_SC_Rest_Rebuild']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);print(name,'zero',sum(f.calc_area()<1e-18 for f in bm.faces));bm.free()
