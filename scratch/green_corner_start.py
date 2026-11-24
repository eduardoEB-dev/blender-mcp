import bpy
import numpy as np
o=bpy.data.objects['_TMP_Hat_GreenCurve']
m=o.data
co=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',co)
co=co.reshape(-1,3)
g=np.load('D:/Blender/blender-mcp/scratch/green_start_adjust.npz')
s,h=g['s'],g['h']
x,y,z=co.T
mask=(-y>s[0])&(-y<s[-1])&(z<268)&(z>260)&(x>405)&(x<419)
ids=np.flatnonzero(mask)
for i in ids:
    q=-y[i]
    cell=np.searchsorted(s,q)-1
    t=(q-s[cell])/(s[cell+1]-s[cell])
    relative=z[i]-np.interp(q,s,g['bottom'])
    edge_x=np.interp(relative,h,g['x'][cell]*(1-t)+g['x'][cell+1]*t)
    width=np.clip(1-max(0,x[i]-edge_x)/1.1,0,1)
    high=np.clip((267.95-z[i])/1.1,0,1)
    if width>0:
        dx=np.interp(relative,h,g['delta'][cell]*(1-t)+g['delta'][cell+1]*t)
        x[i]+=dx*width**2*high**2
m.vertices.foreach_set('co',co.ravel())
m.update()
print('faired lower band',len(ids))
