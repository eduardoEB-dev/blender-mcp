import bpy,bmesh,numpy as np
for name in ['head_CHEEK_BACKUP','PlushDog']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();center=np.array([187.726,-56.539,199.640]);near=[f for f in bm.faces if np.linalg.norm(np.array((o.matrix_world@f.calc_center_median())[:])-center)<11]
 print(name,'near faces',len(near),'smooth faces',sum(f.smooth for f in near),'sharp edges',sum(not e.smooth for e in {e for f in near for e in f.edges}),'custom_normals',o.data.has_custom_normals);bm.free()
