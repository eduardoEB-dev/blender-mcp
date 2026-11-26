import bpy
import numpy as np
o=bpy.data.objects['_TMP_Hat_GreenCurve']
m=o.data
co=np.empty(len(m.vertices)*3,np.float32)
m.vertices.foreach_get('co',co)
co=co.reshape(-1,3)
u,raw,delta=np.load('G:/Blender/blender-mcp/scratch/green_end_adjust.npy')
x,y,z=co.T
min_x,max_x=416,426
mask=(y<-u[0])&(y>-u[-1])&(x>min_x)&(x<max_x)&(z<272.0)
q=-y[mask]
depth=np.clip((272-z[mask])/(272-np.interp(q,u,raw)),0,1)
xweight=np.clip(np.minimum(x[mask]-min_x,max_x-x[mask]),0.,1.)
z[mask]+=np.interp(q,u,delta)*depth**2*xweight
m.vertices.foreach_set('co',co.ravel())
m.update()
print('shaped upper join',sum(mask))
