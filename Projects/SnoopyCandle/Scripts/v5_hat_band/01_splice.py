import bpy, bmesh, math
from mathutils import Matrix
CX,CY=234.3,2.69; OFF=220.0; VOX=0.2; RATIO=1.0
T0,T1=-126.0,22.0; R0,R1=56.0,125.0; Z0,Z1=250.0,295.0; ZS=287.5
sc=bpy.context.scene
tmp=[]
def newobj(name,me):
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.hide_render=True; tmp.append(o); return o
def prism(name,t0,t1,r0,r1,z0,z1):
    bm=bmesh.new(); n=int(t1-t0)+1; pts=[]
    for i in range(n+1):
        t=math.radians(t0+(t1-t0)*i/n); pts.append((CX+r1*math.cos(t),CY+r1*math.sin(t)))
    if r0<=0: pts.append((CX,CY))
    else:
        for i in range(n,-1,-1):
            t=math.radians(t0+(t1-t0)*i/n); pts.append((CX+r0*math.cos(t),CY+r0*math.sin(t)))
    bot=[bm.verts.new((x,y,z0)) for x,y in pts]; top=[bm.verts.new((x,y,z1)) for x,y in pts]; m=len(pts)
    bm.faces.new(list(reversed(bot))); bm.faces.new(top)
    for i in range(m): j=(i+1)%m; bm.faces.new((bot[i],bot[j],top[j],top[i]))
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return newobj(name,me)
def wedge(name,xo,pad):
    a=prism(name,T0-pad,T1+pad,R0-pad,R1,Z0,ZS+pad)
    b=prism(name+"b",T0-pad,T1+pad,0,R1,ZS-0.5,340)
    mod(a,'BOOLEAN',operation='UNION',object=b,solver='MANIFOLD'); return a
def evalmesh(o):
    dg=bpy.context.evaluated_depsgraph_get(); return bpy.data.meshes.new_from_object(o.evaluated_get(dg))
def setdata(o,me):
    old=o.data; o.data=me; assert o.data==me
    if old.users==0: bpy.data.meshes.remove(old)
def mod(o,typ,**kw):
    m=o.modifiers.new("m",typ)
    for k,v in kw.items(): setattr(m,k,v)
    me=evalmesh(o); o.modifiers.remove(m); setdata(o,me)
def worldcopy(src,name,xo=0):
    me=src.data.copy(); me.transform(src.matrix_world); me.transform(Matrix.Translation((-xo,0,0)))
    return newobj(name,me)
try:
    rest=bpy.data.objects["_SC_Rest_Rebuild"]; hat=bpy.data.objects["V5_Hat"]
    WA=wedge("_tmpWA",0,0.3); WB=wedge("_tmpWB",0,0.0)
    P=worldcopy(rest,"_tmpP"); mod(P,'REMESH',mode='VOXEL',voxel_size=VOX)
    mod(P,'BOOLEAN',operation='INTERSECT',object=WA,solver='MANIFOLD')
    H=worldcopy(hat,"_tmpH",OFF); mod(H,'REMESH',mode='VOXEL',voxel_size=VOX)
    mod(H,'BOOLEAN',operation='DIFFERENCE',object=WB,solver='MANIFOLD')
    mod(H,'BOOLEAN',operation='UNION',object=P,solver='MANIFOLD')
    nv=len(H.data.vertices)
    if RATIO<1: mod(H,'DECIMATE',ratio=RATIO,use_collapse_triangulate=True)
    me=H.data.copy(); me.transform(Matrix.Translation((OFF,0,0))); me.transform(hat.matrix_world.inverted())
    me.name="V5_Hat_Rebuild"
    new=bpy.data.objects.get("V5_Hat_Rebuild")
    if new is None:
        new=bpy.data.objects.new("V5_Hat_Rebuild",me)
        for c in hat.users_collection: c.objects.link(new)
    else: setdata(new,me)
    new.matrix_world=hat.matrix_world
    me.materials.clear()
    for mat in hat.data.materials: me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    hat.hide_set(True)
    bm=bmesh.new(); bm.from_mesh(me)
    print("remeshed",nv,"final verts",len(me.vertices),"nonmanifold",sum(1 for e in bm.edges if not e.is_manifold),"vol",round(bm.calc_volume(),1)); bm.free()
finally:
    for o in tmp:
        d=o.data; bpy.data.objects.remove(o)
        if d.users==0: bpy.data.meshes.remove(d)
