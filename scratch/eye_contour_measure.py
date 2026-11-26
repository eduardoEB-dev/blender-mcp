import bpy,numpy as np,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
head=bpy.data.objects['head_PRE_GLUE_CLEARANCE_BACKUP'];mesh=head.data;mesh.calc_loop_triangles();M=bpy.data.objects['PlushDog'].matrix_world
hv=[M@v.co for v in mesh.vertices];tree=BVHTree.FromPolygons(hv,[tuple(t.vertices) for t in mesh.loop_triangles],all_triangles=True)
o=bpy.data.objects['EyeL_black'];w=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]);n=np.array([.25256,.91693,-.30897]);n/=np.linalg.norm(n);dep=w@n
back=w[dep>dep.max()-.002];print('back count',len(back),'back range',back.min(axis=0).tolist(),back.max(axis=0).tolist())
samples=[]
for p in back[::max(1,len(back)//350)]:
 hit,normal,face,dist=tree.ray_cast(Vector(p-30*n),Vector(n),60)
 if hit is not None:samples.append([*p,float(np.dot(np.array(hit)-p,n))])
samples=np.array(samples);print('samples',len(samples))
for lo,hi in [(230,238),(238,245),(245,253),(253,263)]:
 a=samples[(samples[:,2]>=lo)&(samples[:,2]<hi),3];print('z',lo,hi,'surface depth relative eye back',np.percentile(a,[0,50,100]).tolist() if len(a) else [])
np.savez('G:/Blender/blender-mcp/scratch/eye_contour_surface.npz',samples=samples,n=n,back=back)
