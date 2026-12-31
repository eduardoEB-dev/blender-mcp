# all parts, loop triangles (no n-gon folds)
import bpy,numpy as np
N={"Head":"V5_Head","EarL":"_TMP_PREVIEW_EarL_Seated","EarR":"V5_PlushEarR","Hat":"_TMP_Hat_GreenCurve","Brim":"V5_Brim","Cuff":"V5_HatCuff","K14":"V5_GlueKey14","K15":"V5_GlueKey15","ArmL":"V5_PlushArmL","ArmR":"V5_PlushArmR","Body":"V5_Body"}
for k,n in N.items():
    o=bpy.data.objects[n]; m=o.data; m.calc_loop_triangles(); c=np.empty(len(m.vertices)*3); m.vertices.foreach_get("co",c); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); M=np.array(o.matrix_world); v=c.reshape(-1,3)@M[:3,:3].T+M[:3,3]; t=t.reshape(-1,3)
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); q=np.unique(e,axis=0,return_counts=True)[1]; p=v[t]; print("[",k,len(t),"bad edges",int((q!=2).sum()),"vol",round(float(np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6),1),"mat",[x.name if x else None for x in m.materials],flush=True)
    np.savez(f"raw/{k}.npz",v=v,t=t)
