import bpy,bmesh,sys
from mathutils import Vector
D=bpy.data
def ov(a,b,sh=(0,0,0)):
    p=D.objects[a];o=D.objects[b];q=p.copy();q.data=p.data.copy();bpy.context.scene.collection.objects.link(q);q.location=q.location+Vector(sh);o.hide_viewport=False;o.hide_set(False);m=q.modifiers.new("b","BOOLEAN");m.operation="INTERSECT";m.object=o;m.solver="MANIFOLD";bpy.context.view_layer.update();x=bmesh.new();x.from_mesh(D.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())));v=abs(x.calc_volume());x.free();D.objects.remove(q);return round(v,3)
for a,b in(("V5_NeckPeg","V5_Head"),("V5_NeckPeg","V5_Body"),("V5_Head","V5_Body"),("V5_NeckPeg","V5_PlushTongue"),("V5_PlushTail","V5_Body"),("V5_PlushTail","V5_PlushFeet")):print("[",a,b,ov(a,b))
for s in((.15,0,0),(-.15,0,0),(.6,0,0)):print("[ peg shifted",s,ov("V5_NeckPeg","V5_Body",s))
for n in("V5_Head","V5_Body","V5_NeckPeg","V5_PlushTail"):
    b=bmesh.new();b.from_mesh(D.objects[n].data);seen=set();k=0
    for v in b.verts:
        if v in seen:continue
        k+=1;q=[v];seen.add(v)
        while q:
            for e in q.pop().link_edges:
                for y in e.verts:
                    if y not in seen:seen.add(y);q.append(y)
    print("[",n,"shells",k,"nm",sum(not e.is_manifold for e in b.edges),"flipped",sum(e.is_manifold and not e.is_contiguous for e in b.edges))
