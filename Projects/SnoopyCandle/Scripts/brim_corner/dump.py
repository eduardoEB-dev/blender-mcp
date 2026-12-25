import bpy,numpy as np,os
os.makedirs("n",exist_ok=True)
for k,n in dict(head="V5_Head",hat="_TMP_Hat_GreenCurve",brim="V5_Brim",cuff="V5_HatCuff",earL="_TMP_PREVIEW_EarL_Seated",earR="V5_PlushEarR",orig="ChubbyBeagle_FULL_ORIGINAL_Scaled").items():
    o=bpy.data.objects[n]; m=o.data; M=np.array(o.matrix_world); c=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",c); c=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]+(np.array([254.88,-240.58,112.48]) if k=="orig" else 0); m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); np.savez(f"n/{k}.npz",c=c,t=t.reshape(-1,3)); print("[",k,len(t)//3)
