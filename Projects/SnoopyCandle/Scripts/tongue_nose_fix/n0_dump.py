import bpy,numpy as np,sys
for n in("V5_Head","V5_PlushTongue","_TMP_V5_PlushNose_BackSmooth"):
    o=bpy.data.objects[n]; m=o.data; m.calc_loop_triangles(); c=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",c); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); M=np.array(o.matrix_world); np.savez("fd_"+n+".npz",c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3],t=t.reshape(-1,3)); print("[",n,o.parent,len(m.polygons),len(m.loop_triangles),[len(x.data) for x in m.color_attributes],[k.name for k in m.attributes],[x.name for x in o.modifiers])
