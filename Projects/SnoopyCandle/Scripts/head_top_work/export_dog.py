# dump PlushDog world verts + tris to npz
import bpy, numpy as np, bmesh
o=bpy.data.objects['PlushDog']; m=np.array(o.matrix_world)
bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=bm.faces[:])
v=np.array([x.co[:] for x in bm.verts]); f=np.array([[x.index for x in t.verts] for t in bm.faces])
bm.free()
v=v@m[:3,:3].T+m[:3,3]
np.savez(r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\head_top_work\dog2.npz',v=v,f=f)
print(len(v),len(f))
