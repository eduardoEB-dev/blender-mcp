import bpy,bmesh,sys,numpy as np
from mathutils.bvhtree import BVHTree
tag=sys.argv[-1]; D=bpy.data; o=D.objects["V5_Body"]; o.hide_viewport=False; o.hide_set(False)
b=bmesh.new(); b.from_mesh(o.data); seen=set(); sh=[]
for v in b.verts:
    if v in seen: continue
    q=[v]; seen.add(v); n=1
    while q:
        for e in q.pop().link_edges:
            y=e.verts[0] if e.verts[0] not in seen else e.verts[1]
            if y not in seen: seen.add(y); q.append(y); n+=1
    sh.append(n)
print("[",tag,"body faces",len(b.faces),"shells",sh[:5],"nonmanifold",sum(not e.is_manifold for e in b.edges),"zero faces",sum(f.calc_area()<1e-9 for f in b.faces)); BT=BVHTree.FromBMesh(b); b.free()
for n in("V5_Head","V5_PlushTongue","V5_PlushTail","V5_PlushFeet","V5_PlushArmL","V5_PlushArmR"):
    p=D.objects[n]; q=p.copy(); q.data=p.data.copy(); bpy.context.scene.collection.objects.link(q); q.hide_viewport=False; q.hide_set(False); m=q.modifiers.new("b","BOOLEAN"); m.operation="INTERSECT"; m.object=o; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=D.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); x=bmesh.new(); x.from_mesh(me); vol=abs(x.calc_volume()); x.free()
    M=p.matrix_world; d=np.array([BT.find_nearest(M@v.co)[3] for v in p.data.vertices]); print("[",tag,n,"overlap mm3 %.2f"%vol,"points within .05/.2/.5 mm of body",(d<.05).sum(),(d<.2).sum(),(d<.5).sum()); D.objects.remove(q)
