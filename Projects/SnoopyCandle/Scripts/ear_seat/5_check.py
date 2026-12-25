import bpy,bmesh,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
f=np.load("ear/smp.npz"); s=np.load("ear/shape.npz"); H=bpy.data.objects["V5_Head"]
def ov(a,b,sh=(0,0,0)):
    o=a.copy(); o.data=a.data.copy(); bpy.context.scene.collection.objects.link(o); o.matrix_world=Matrix.Translation(Vector(sh))@a.matrix_world; m=o.modifiers.new("i","BOOLEAN"); m.operation="INTERSECT"; m.object=b; m.solver="MANIFOLD"; b.hide_viewport=False; bpy.context.view_layer.update(); q=bmesh.new(); q.from_mesh(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()); v=q.calc_volume(); q.free(); bpy.data.objects.remove(o); return round(v,2)
def arr(o):
    m=o.data; co=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",co); M=np.array(o.matrix_world); co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); return co,t.reshape(-1,3)
hb=BVHTree.FromPolygons(*[x.tolist() for x in arr(H)])
for k,nm in(("EL","_TMP_PREVIEW_EarL_Seated"),("ER","V5_PlushEarR")):
    E=bpy.data.objects[nm]; fr=f[k+"_fr"]; N,cen,ex,ey=fr[:3],fr[4:7],fr[7:10],fr[10:13]
    print("[",k,"overlap head",ov(E,H),"hat",ov(E,bpy.data.objects["_TMP_Hat_GreenCurve"]),"brim",ov(E,bpy.data.objects["V5_Brim"]),"cuff",ov(E,bpy.data.objects["V5_HatCuff"]))
    print("[   pull-out along axis, overlap head mm3",[(d,ov(E,H,N*d)) for d in(.5,2,6,12)])
    c,t=arr(E); eb=BVHTree.FromPolygons(c.tolist(),t.tolist()); O=s[k+"_O"]; O=O[O[:,1]<42]; n=np.gradient(O,axis=0); n/=np.linalg.norm(n,axis=1)[:,None]; nn=np.stack([n[:,1],-n[:,0]],1); g=[];lip=[]
    for (u,v),q in list(zip(O,nn))[::8]:
        d=Vector(ex*q[0]+ey*q[1]); c0=Vector(cen+ex*u+ey*v)
        for h in(1,4,7): 
            o=c0+Vector(N*h)-d*2; a=eb.ray_cast(o,d,6)[0]; b=hb.ray_cast(o,d,6)[0]
            if a and b: g.append((b-a).dot(d))
        o=c0+d*.35+Vector(N*0); b=hb.ray_cast(o+Vector(N*30),Vector(-N),60)[0]
        if b:
            a=eb.ray_cast(b-Vector(N*.02),Vector(N),5)[0]; lip.append((a-b).dot(Vector(N)) if a else np.nan)
    g=np.array(g); lip=np.array(lip); print("[   side gap mm min/p50/max",np.percentile(g,[0,50,100]).round(3),"| dome edge above skin mm p50/p95/max",np.nanpercentile(lip,[50,95,100]).round(3),"no-lip",int(np.isnan(lip).sum()),"of",len(lip))
