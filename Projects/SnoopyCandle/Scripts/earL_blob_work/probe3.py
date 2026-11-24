import bpy, numpy as np
def pts(n):
    o=bpy.data.objects[n]; return np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])
out=[]
for side,en in (('L','PlushEarL'),('R','PlushEarR')):
    e=pts(en); zt=e[:,2].max(); top=e[e[:,2]>zt-0.02]
    # guide block: ear verts whose xy within top bbox and z>zt-8: find lowest z where block wall still vertical -> just z histogram of verts near top outline
    d=pts('PlushDog'); h=pts('_SC_Rest')
    lo,hi=top[:,:2].min(0)-1.6,top[:,:2].max(0)+1.6
    m=(d[:,:2]>lo).all(1)&(d[:,:2]<hi).all(1)
    dz=d[m][:,2]
    mh=(h[:,:2]>lo).all(1)&(h[:,:2]<hi).all(1)
    out.append((side,'zt',round(zt,2),'top bbox',lo.round(1).tolist(),hi.round(1).tolist(),'head z in footprint',np.percentile(dz,[0,10,50,90,100]).round(2).tolist(),'n',int(m.sum()),'n above zt',int((dz>zt).sum()),'hat z',np.percentile(h[mh][:,2],[0,50]).round(2).tolist() if mh.any() else None))
    # ear block wall bottom: ear verts at outline xy with z between zt-10 and zt
    for zz in np.arange(zt-8,zt+0.1,1):
        s=e[(e[:,2]>zz-0.5)&(e[:,2]<zz+0.5)]
        out.append(('  ear slice z',round(zz,1),s[:,:2].min(0).round(1).tolist() if len(s) else None,s[:,:2].max(0).round(1).tolist() if len(s) else None))
print(out); result=str(out)
