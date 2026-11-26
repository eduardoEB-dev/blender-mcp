import bpy, sys, numpy as np
sys.path.insert(0,r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work')
import tri_common
o=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']; assert np.allclose(np.array(o.matrix_world),np.eye(4))
bm,n0,skip=tri_common.local_triangulate(o.data); print("TRI skipped ngons",skip)
# nonmanifold baseline on source too
import bmesh
b0=bmesh.new(); b0.from_mesh(o.data); nm0=sum(1 for e in b0.edges if not e.is_manifold); b0.free()
nmt=sum(1 for e in bm.edges if not e.is_manifold)
print('TRI ngons triangulated',n0,'nonmanifold src',nm0,'after',nmt)
V=np.array([v.co[:] for v in bm.verts]); F=[[v.index for v in f.verts] for f in bm.faces]
lt=np.array([len(f) for f in F]); ls=np.r_[0,np.cumsum(lt)[:-1]]; lv=np.array([i for f in F for i in f])
np.savez_compressed(r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/under_eyeR_work/head_tri.npz',v=V,ls=ls,lt=lt,lv=lv)
print('TRI verts',len(V),'faces',len(F))
