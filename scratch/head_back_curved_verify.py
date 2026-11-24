import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
names=['_TMP_Head_HatGap','_TMP_Head_BackSeat_Curved','_TMP_Hat_GreenCurve','V5_PlushEarL','V5_Brim']
def build(name):
    o=bpy.data.objects[name]; m=o.data
    v=np.zeros(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v)
    a=np.array(o.matrix_world)
    v=v.reshape(-1,3)@a[:3,:3].T+a[:3,3]
    m.calc_loop_triangles()
    f=np.zeros(len(m.loop_triangles)*3,dtype=np.int32);m.loop_triangles.foreach_get('vertices',f)
    f=f.reshape(-1,3)
    pts=v[f]
    mask=(pts.min(1)<[519,64,275]).all(1)&(pts.max(1)>[398,10,254]).all(1)
    f=f[mask]
    return v,f,BVHTree.FromPolygons(v,f,all_triangles=True) if len(f) else None
v,ht,hat=build(names[2])
brim=build(names[4])[2]; ear=build(names[3])[2]
for n in names[:2]:
    p,faces,head=build(n)
    inter={}
    for name,other,indices,points in [('hat',hat,ht,v),('brim',brim,None,None),('ear',ear,None,None)]:
        result=head.overlap(other) if other else []
        inter[name]=len(result)
        if other and indices is not None and result:
            t=np.array(result)
            coord=p[faces[t[:,0]]].mean(1)
            print(n,name,'overlap at',np.round(coord.min(0),3),np.round(coord.max(0),3),
                'distinct head triangles',len(set(t[:,0])))
    print(n,inter)
o=bpy.context.object
if o and o.mode=='EDIT':
 import bmesh
 live=bmesh.from_edit_mesh(o.data)
 original=BVHTree.FromBMesh(live)
 preview=build(names[1])[2]
 print('visible rim ray checks')
 for v in sorted([v for v in live.verts if v.select and v.co.y>50],key=lambda v:v.co.x)[::4]:
    x,y,z=v.co
    p=np.array((x,y))
    # Test just inside the exterior edge, where the raised seat is continuous.
    xx,yy=p+np.array([.00,-.04])
    q=preview.ray_cast((xx,yy,267),(0,0,-1),12)[0]
    hr=hat.ray_cast((xx,yy,256),(0,0,1),18)[0]
    if q and hr: print(round(x,2),round(y,2),round(q.z,3),round(hr.z-q.z,3))

