import bpy, numpy as np
M=np.array(bpy.data.objects['PlushDog'].matrix_world)
def get(o):
    v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
cur=get(bpy.data.objects['PlushDog']); org=get(bpy.data.objects['PlushDog_Original'])

sa=set(map(tuple,np.round(org,2))); sb=set(map(tuple,np.round(cur,2)))
a=np.array(list(sa-sb)); b=np.array(list(sb-sa))
for name,d in (('orig-only',a),('current-only',b)):
    lo=d[d[:,2]<254.9]
    print(name,len(d),'below 254.9:',len(lo), (lo.min(0).round(1).tolist(),lo.max(0).round(1).tolist()) if len(lo) else '')
