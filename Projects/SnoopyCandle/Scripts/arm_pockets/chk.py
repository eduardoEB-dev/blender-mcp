import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data;PL={"V5_PlushArmL":(-.9185,-.0968,.3833),"V5_PlushArmR":(.8168,-.2647,.5126)};DD={"V5_PlushArmL":-315.76,"V5_PlushArmR":499.53}
def ov(a,b,sh=(0,0,0)):
    p=D.objects[a];o=D.objects[b];q=p.copy();q.data=p.data.copy();bpy.context.scene.collection.objects.link(q);q.location=q.location+Vector(sh)
    for z in(q,o):z.hide_viewport=False;z.hide_set(False)
    m=q.modifiers.new("b","BOOLEAN");m.operation="INTERSECT";m.object=o;m.solver="MANIFOLD";bpy.context.view_layer.update();x=bmesh.new();x.from_mesh(D.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())));v=abs(x.calc_volume());c=[v.co[:] for v in x.verts];x.free();D.objects.remove(q);return round(v,3)
def T(n):
    b=bmesh.new();b.from_mesh(D.objects[n].data);b.transform(D.objects[n].matrix_world);return b,BVHTree.FromBMesh(b)
bb,BT=T("V5_Body")
for n,q in PL.items():
    q=Vector(q).normalized();print("[",n,"overlap body/head/feet",ov(n,"V5_Body"),ov(n,"V5_Head"),ov(n,"V5_PlushFeet"),"| slide out mm:vol",[(k,ov(n,"V5_Body",q*k)) for k in(.5,1,2,4,8)])
    b,AT=T(n);fl=[f for f in b.faces if f.normal.dot(-q)>.9995];A=sum(f.calc_area() for f in fl);dd=min(v.co.dot(q) for v in b.verts)
    flat=sum(f.calc_area() for f in fl if abs(f.calc_center_median().dot(q)-dd)<.02)
    gap=[BT.find_nearest(f.calc_center_median())[3] for f in fl if abs(f.calc_center_median().dot(q)-dd)<.02]
    print("[  flat face",round(flat),"mm2, floor gap",np.round([min(gap),max(gap)],3),"nm",sum(not e.is_manifold for e in b.edges))
    side=[BT.find_nearest(v.co)[3] for v in list(b.verts)[::20] if False]
