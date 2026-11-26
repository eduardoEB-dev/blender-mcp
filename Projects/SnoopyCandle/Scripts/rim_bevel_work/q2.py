import bpy, numpy as np
o=bpy.data.objects['_SC_Rest']; me=o.data
n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
M=np.array(o.matrix_world); W=co@M[:3,:3].T+M[:3,3]
np.save('G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/rim_bevel_work/hat_w.npy',W)
print(W.min(0),W.max(0))
import json; P=np.array(json.loads(open('G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/rim_bevel_work/picks.json').read()))
A=np.c_[2*P[:,0],2*P[:,1],np.ones(len(P))]; b=(P[:,:2]**2).sum(1)
c=np.linalg.lstsq(A,b,rcond=None)[0]; r=np.sqrt(c[2]+c[0]**2+c[1]**2)
print('pick circle',c[:2],r, P[:,2].min(),P[:,2].max())
