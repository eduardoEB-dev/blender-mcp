import bpy, json, numpy as np
P=np.array(json.load(open(r'D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_blob_work/picks.json')))
o=[]
for nm in ('PlushEarL','PlushEarR'):
    e=bpy.data.objects[nm]; a=np.array([(e.matrix_world@v.co)[:] for v in e.data.vertices]); zt=a[:,2].max()
    t=a[a[:,2]>zt-0.02]; o.append((nm,'zt',round(zt,2),'top xy min',t[:,:2].min(0).round(2).tolist(),'max',t[:,:2].max(0).round(2).tolist(),len(t)))
    # guide block extent: verts within z zt-6..zt
    g=a[a[:,2]>zt-6]; o.append(('  z>zt-6 xy',g[:,:2].min(0).round(2).tolist(),g[:,:2].max(0).round(2).tolist()))
d=bpy.data.objects['PlushDog']; a=np.array([(d.matrix_world@v.co)[:] for v in d.data.vertices])
sel=np.array([v.select for v in d.data.vertices])
o.append(('picks min',P.min(0).round(2).tolist(),'max',P.max(0).round(2).tolist()))
# head verts in pick bbox +2 region
m=(a>P.min(0)-2).all(1)&(a<P.max(0)+2).all(1); o.append(('head verts in box',int(m.sum())))
# mirrored region on R side
Pm=P.copy(); Pm[:,0]=2*240.714-Pm[:,0]
m=(a>Pm.min(0)-2).all(1)&(a<Pm.max(0)+2).all(1); o.append(('mirror box R head verts',int(m.sum()), 'zrange', (a[m][:,2].min().round(2), a[m][:,2].max().round(2)) if m.any() else None))
print(o); result=str(o)
