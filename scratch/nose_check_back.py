import bpy,bmesh,numpy as np
x=bpy.data.objects['PlushNose'];b=bpy.data.objects['nose_PRE_SMOOTH_BACKUP']
print('Nose matrix',[[float(v) for v in r] for r in x.matrix_world]);print('Backup matrix',[[float(v) for v in r] for r in b.matrix_world])
for o in [b,x]:
 bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update();areas=sorted(bm.faces,key=lambda f:f.calc_area(),reverse=True)
 print(o.name,'bounds',o.dimensions[:],'vol',bm.calc_volume(),'faces',len(bm.faces),'bad',sum(not e.is_manifold for e in bm.edges));bm.free()
