import bpy, numpy as np
o=bpy.data.objects['HatCuff']; me=o.data; M=np.array(o.matrix_world); Mi=np.linalg.inv(M)
n=len(me.vertices); v=np.empty(n*3); me.vertices.foreach_get('co',v); p=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
b=np.load('C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/4f83fb8d-4c15-40a8-bf3b-ae762dd7d0ea/scratchpad/hat/cuff_pre_fillet.npz')['v']; assert len(b)==n
C=np.array([234.3045,2.6945])+np.array(o.location)[:2]-np.array([240.71409606933594,0.0])
th=np.degrees(np.arctan2(b[:,1]-C[1],b[:,0]-C[0])); z=b[:,2]
pd=np.minimum(np.abs(((th-70+180)%360)-180),np.abs(((th+170+180)%360)-180))
w=np.clip(1-(pd-3.0)/1.5,0,1)*np.clip(1-(np.maximum(272.5-z,z-289.5))/1.5,0,1)
p2=p*(1-w[:,None])+b*w[:,None]
print('restored verts',(w>0.99).sum(),'blend',((w>0)&(w<0.99)).sum())
me.vertices.foreach_set('co',(p2@Mi[:3,:3].T+Mi[:3,3]).ravel()); me.update()
