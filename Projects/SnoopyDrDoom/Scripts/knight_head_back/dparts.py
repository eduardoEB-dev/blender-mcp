import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
h=bpy.data.objects['Clean_Head']; off=Vector((0,-158.03575,70))
bv=BVHTree.FromObject(h,bpy.context.evaluated_depsgraph_get())
Mh=h.matrix_world; Mhi=Mh.inverted()
for n in ('Clean_Eye_L','Clean_Eye_R','Clean_Brow_L','Clean_Brow_R','Clean_Nose','GlueKey_Clean_Nose1','GlueKey_Clean_Nose2'):
    o=bpy.data.objects[n]; me=o.data; M=np.array(o.matrix_world)
    v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]+np.array(off)
    me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t)
    np.savez(r'C:/Users/eduar/AppData/Local/Temp/claude/bh/part_'+n+'.npz',v=v,t=t.reshape(-1,3))
    d=[ (Mh@bv.find_nearest(Mhi@Vector(p))[0]-Vector(p)).length for p in v[::max(1,len(v)//200)]]
    print(n,len(v),'dims',np.ptp(v,0).round(2),'dist to head surf: min',round(min(d),3),'median',round(float(np.median(d)),3))
