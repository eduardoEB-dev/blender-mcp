import bpy,bmesh,sys,numpy as np
from mathutils.bvhtree import BVHTree
tag=sys.argv[-1]; D=bpy.data
def ov(a,b):
    p=D.objects[a]; o=D.objects[b]; q=p.copy(); q.data=p.data.copy(); bpy.context.scene.collection.objects.link(q); q.hide_viewport=False; q.hide_set(False); o.hide_viewport=False; o.hide_set(False); m=q.modifiers.new("b","BOOLEAN"); m.operation="INTERSECT"; m.object=o; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=D.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); x=bmesh.new(); x.from_mesh(me); v=abs(x.calc_volume()); x.free(); D.objects.remove(q); return v
for a,b in[("V5_PlushFeet","V5_Body"),("V5_PlushTail","V5_Body"),("V5_PlushTail","V5_PlushFeet"),("V5_Head","V5_Body"),("V5_PlushArmL","V5_PlushFeet"),("V5_PlushArmR","V5_PlushFeet"),("V5_PlushEarR","V5_Head"),("V5_PlushEarR","V5_Brim"),("V5_PlushEarR","_TMP_Hat_GreenCurve")]+[(f"V5_PlushBiscuit{i}",n) for i in(1,2,3,4) for n in("V5_Body","V5_PlushFeet")]: print("[",tag,a,b,"overlap mm3 %.2f"%ov(a,b))
R={}
for n in("V5_Body","V5_PlushFeet"):
    o=D.objects[n]; b=bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); seen=set(); k=0
    for v in b.verts:
        if v in seen: continue
        k+=1; q=[v]; seen.add(v)
        while q:
            for e in q.pop().link_edges:
                for y in e.verts:
                    if y not in seen: seen.add(y); q.append(y)
    cap=lambda f:all(abs(v.co.z-45)<2e-3 for v in f.verts)
    E=[e for e in b.edges if len(e.link_faces)==2 and cap(e.link_faces[0])!=cap(e.link_faces[1])]; R[n]=np.array([[v.co[:2] for v in e.verts] for e in E]); print("[",tag,n,"shells",k,"faces",len(b.faces),"nm",sum(not e.is_manifold for e in b.edges),"rim edges",len(E)); b.free()
def dist(P,S):
    a,b=S[:,0],S[:,1]; d=b-a; t=np.clip(((P[:,None]-a)*d).sum(2)/np.maximum((d*d).sum(1),1e-12),0,1); return np.linalg.norm(P[:,None]-(a+t[...,None]*d),axis=2).min(1)
F=R["V5_PlushFeet"]; B=R["V5_Body"]; print("[",tag,"joint outline step mm p50/99/max",np.percentile(dist(F[:,0],B),[50,99,100]).round(3),np.percentile(dist(B[:,0],F),[50,99,100]).round(3))
