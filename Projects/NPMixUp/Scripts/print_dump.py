"""dump evaluated print parts (world mm, RibbonClip applied) -> Work/print_src_{part}.npz: V, T, M (material index per tri), names, colours"""
import bpy, numpy as np, json
P="G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; D=bpy.data.objects
for n in ("NP5_Elf","NP6_Elf","NP7_Machine","NP7_Cog","NP7_Backing_Girl","NP7_Backing_Boy","NP3_Red","NP3_Cream","NP3_Yellow","NP3_Stars","NP3_SmallStar","NP_Base"):
    o=D[n]; h=o.hide_get(); o.hide_set(False); bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); me.calc_loop_triangles()
    V=np.empty(len(me.vertices)*3,"f4"); me.vertices.foreach_get("co",V); V=V.reshape(-1,3).astype(float); M=np.array(o.matrix_world); V=V@M[:3,:3].T+M[:3,3]
    k=len(me.loop_triangles); T=np.empty(k*3,"i4"); me.loop_triangles.foreach_get("vertices",T); T=T.reshape(-1,3); mi=np.empty(k,"i4"); me.loop_triangles.foreach_get("material_index",mi)
    if np.linalg.det(M[:3,:3])<0: T=T[:,::-1]
    nm=[m.name if m else "" for m in me.materials]; np.savez(P+"print_src_"+n+".npz",V=V,T=T,M=mi,names=np.array(nm)); e.to_mesh_clear(); o.hide_set(h)
    a=V[T]; nrm=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); ar=np.linalg.norm(nrm,axis=1)/2; ny=nrm[:,1]/np.maximum(2*ar,1e-12); cy=a[:,:,1].mean(1)
    print(n,k,"bounds",V.min(0).round(1),V.max(0).round(1),{nm[i]:(int((mi==i).sum()),round(ar[mi==i].sum())) for i in np.unique(mi) if i<len(nm)})
    for i,q in enumerate(nm):
        if q=="NP5_Rim": s=(mi==i); print("   rim area: back face",round(ar[s&(ny>.99)].sum()),"hidden in pocket (y>-71)",round(ar[s&(ny<=.99)&(cy>-71)].sum()),"VISIBLE",round(ar[s&(cy<=-71)].sum()))
