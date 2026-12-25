import bpy,numpy as np,bmesh
for n in ['PlushEarR','EyeL_black','EyeR_black']:
 o=bpy.data.objects[n];v=np.array([o.matrix_world@x.co for x in o.data.vertices]);print(n,'source',len(v),v.min(0),v.max(0),'near origin',int((np.linalg.norm(v,axis=1)<1).sum()))
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);print('bmesh',len(b.verts),sum(v.co.length<1 for v in b.verts),'ngons',sum(len(f.verts)>3 for f in b.faces));b.free()
