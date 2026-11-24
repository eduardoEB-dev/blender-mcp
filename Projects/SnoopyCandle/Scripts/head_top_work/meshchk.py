import bpy, numpy as np
o=bpy.data.objects['PlushDog_Rebuild']; M=np.array(o.matrix_world)
v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
m=(v[:,0]>298)&(abs(v[:,1])<3)&(v[:,2]>205)&(v[:,2]<240)
P=v[m]; P=P[np.argsort(P[:,2])]
p=np.polyfit(P[:,2],P[:,0],2); r=P[:,0]-np.polyval(p,P[:,2])
print(len(P)); print(np.c_[P[:,2].round(2),r.round(3)][::3][:40].tolist())
sm=[f.use_smooth for f in o.data.polygons][:5]; print('smooth sample',sm, 'auto smooth?', getattr(o.data,'use_auto_smooth',None))
