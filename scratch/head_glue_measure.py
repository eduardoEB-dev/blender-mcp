import bpy,numpy as np
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
ha=BVHTree.FromObject(bpy.data.objects['_TMP_Hat_GreenCurve'],dg)
he=BVHTree.FromObject(bpy.data.objects['_TMP_Head_HatGap_Level'],dg)
pts=[]
for x in np.linspace(480.9,485.9,30):
 y0=57.13-.4*(x-480.84)
 for d in np.linspace(.9,2.3,12):
  y=y0-d
  h,n,_,_=ha.ray_cast((x,y,257),(0,0,1),15)
  p,_,_,_=he.ray_cast((x,y,270),(0,0,-1),15)
  if h and p:
   pts.append([x,y,h.z,p.z,*n])
a=np.array(pts)
m=np.c_[a[:,0]-483,a[:,1]-55,np.ones(len(a))]
c=np.linalg.lstsq(m,a[:,2],rcond=None)[0]
print('hat plane',c,'residual',np.percentile(a[:,2]-m@c,[0,5,50,95,100]),'gap',np.percentile(a[:,2]-a[:,3],[0,5,50,95,100]))
print('hat normals',np.percentile(a[:,4:],[5,50,95],axis=0))
