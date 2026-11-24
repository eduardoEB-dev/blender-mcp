import bpy, bmesh, numpy as np
o=bpy.data.objects['Original_DogKnight']
bm=bmesh.from_edit_mesh(o.data)
M=np.array(o.matrix_world)
V=np.array([v.co[:] for v in bm.verts]); V=V@M[:3,:3].T+M[:3,3]
F=[]
for f in bm.faces:
    vs=[v.index for v in f.verts]
    for i in range(1,len(vs)-1): F.append((vs[0],vs[i],vs[i+1]))
bm.verts.ensure_lookup_table()
np.savez(r'C:\Users\eduar\AppData\Local\Temp/hood/orig.npz',V=V,F=np.array(F))
print(len(V),len(F), V[:,2].max())
