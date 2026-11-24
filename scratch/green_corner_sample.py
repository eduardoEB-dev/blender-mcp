import bpy, numpy as np
from mathutils import Vector
a=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D')
q=a.spaces.active.region_3d.view_rotation
print('view right up eye',[tuple(q@Vector(v)) for v in ((1,0,0),(0,1,0),(0,0,1))])
for name in ['_TMP_HatFS3','_TMP_HatFS3_fix','V5_HatRest_BEFORE_FRONTSLOPE','V5_Brim','V5_PlushDog_Rebuild']:
    ob=bpy.data.objects[name]
    me=ob.data
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co)
    co=co.reshape(-1,3)
    t=np.array(ob.matrix_world)
    co=co@t[:3,:3].T+t[:3,3]
    me.calc_loop_triangles()
    ts=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',ts)
    ts=ts.reshape(-1,3)
    bbox=(co[:,0]>403)&(co[:,0]<431)&(co[:,1]>-56)&(co[:,1]<-38)&(co[:,2]>257)&(co[:,2]<277)
    xyz=co[ts[np.any(bbox[ts],axis=1)]]
    np.save('D:/Blender/blender-mcp/scratch/green_'+name+'.npy',xyz)
    print(name,len(xyz))
