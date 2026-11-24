import bpy, numpy as np
M=np.array(bpy.data.objects['PlushDog'].matrix_world)
res={}
for n in ('_pre_head_top','_pre_head_rebuild'):
    bk=bpy.data.filepath.replace('.blend',n+'.blend')
    with bpy.data.libraries.load(bk) as (src,dst): dst.objects=['PlushDog']
    ob=dst.objects[0]; v=np.empty(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',v)
    res[n]=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    me=ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
a,b=res['_pre_head_top'],res['_pre_head_rebuild']
sa=set(map(tuple,np.round(a,2))); sb=set(map(tuple,np.round(b,2)))
d1=np.array(list(sa-sb)); d2=np.array(list(sb-sa))
print('only in top',len(d1),'only in rebuild',len(d2))
for d in (d1,d2):
    if len(d): print('z pct',np.percentile(d[:,2],[0,1,5,50]).round(1),'x',d[:,0].min().round(1),d[:,0].max().round(1),'y',d[:,1].min().round(1),d[:,1].max().round(1))
