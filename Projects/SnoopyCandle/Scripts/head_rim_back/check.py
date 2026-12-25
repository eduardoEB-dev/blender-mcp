"""overlap volume of V5_Head with each mate + self-intersections in the rim. blender -b X.blend --python check.py"""
import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
H=bpy.data.objects["V5_Head"]
for n in("_TMP_Hat_GreenCurve","V5_HatCuff","V5_Brim","_TMP_PREVIEW_EarL_Seated","V5_PlushEarR"):
    c=bpy.data.objects.new("c",H.data.copy()); bpy.context.scene.collection.objects.link(c); c.matrix_world=H.matrix_world
    m=c.modifiers.new("i","BOOLEAN"); m.operation="INTERSECT"; m.object=bpy.data.objects[n]; m.solver="MANIFOLD"; bpy.data.objects[n].hide_viewport=False; bpy.context.view_layer.update()
    me=c.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); b=bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); co=np.array([v.co[:] for v in b.verts]) if len(b.verts) else np.zeros((1,3)); print("[ overlap",n,"mm3",round(b.calc_volume(),2),"faces",len(b.faces),"y>18 verts",int((co[:,1]>18).sum())); b.free(); bpy.data.objects.remove(c)
m=H.data; co=np.zeros(len(m.vertices)*3); m.vertices.foreach_get("co",co); co=co.reshape(-1,3); m.calc_loop_triangles(); t=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3); q=co[t].mean(1)
t=t[(q[:,2]>238)&(q[:,1]>-6)&(np.hypot(q[:,0]-460,q[:,1])>50)]; u,i=np.unique(t,return_inverse=True); i=i.reshape(-1,3); B=BVHTree.FromPolygons(co[u].tolist(),i.tolist(),epsilon=0.)
s=[(a,b) for a,b in B.overlap(B) if a<b and not set(i[a])&set(i[b])]; 
def depth(a,b):
    A,Bq=co[t[a]],co[t[b]]; n=np.cross(Bq[1]-Bq[0],Bq[2]-Bq[0]); l=np.linalg.norm(n)
    if l<1e-12: return 0.
    d=(A-Bq[0])@(n/l); return min(max(d.max(),0),max(-d.min(),0))
dp=np.array([min(depth(a,b),depth(b,a)) for a,b in s]+[0]); print("[ self-int depth mm max",dp.max().round(5),"p95",np.percentile(dp,95).round(5),"n>0.001mm",int((dp>.001).sum()))
print("[ rim faces",len(i),"self-intersecting pairs",len(s),[co[t[a]].mean(0).round(1).tolist() for a,b in s[:6]])
