"""fingers 1/3 (Blender): dump V2 arms + body skin in world coords. V2.blend"""
import bpy,numpy as np
for n in("V5_PlushArmL","V5_PlushArmR","V5_Body"):
    o=bpy.data.objects[n]; m=o.data; m.calc_loop_triangles(); c=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",c); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); M=np.array(o.matrix_world); np.savez("hd_"+n+".npz",c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3],t=t.reshape(-1,3)); print("[",n,len(c)//3)
