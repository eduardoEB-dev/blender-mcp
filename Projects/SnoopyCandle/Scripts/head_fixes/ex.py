import sys; sys.path.insert(0,"insp"); from common import *
for k in("head","eyeL","eyeR","domeL","domeR","nose","hat","brim","cuff","body","k12","k13"):
    o=O[k]; m=o.data; M=np.array(o.matrix_world); c=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",c); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); np.savez(f"insp/{k}.npz",c=c,t=t.reshape(-1,3))
