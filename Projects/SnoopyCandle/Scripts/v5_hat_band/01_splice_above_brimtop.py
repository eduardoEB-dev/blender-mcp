import bpy, bmesh, math
from mathutils import Matrix, Vector
CX,CY=234.3,2.69; OFF=220.0; VOX=0.2
R0,R1=56.0,125.0; ZS=287.5; ZOUT=279.0
sc=bpy.context.scene; tmp=[]
def newobj(name,me):
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.hide_render=True; tmp.append(o); return o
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
    me=src.data.copy(); me.transform(src.matrix_world); me.transform(Matrix.Translation((-xo,0,0))); return newobj(name,me)
# brim top height per degree at hat wall (Rest's brim _SC_Piece, seated)
bp=bpy.data.objects["_SC_Piece"]; sh=Vector(bp["seated_loc"])-bp.location
top={}
for v in bp.data.vertices:
    c=bp.matrix_world@v.co+sh; r=math.hypot(c.x-CX,c.y-CY)
    if R0<=r<=72:
        t=int(math.floor(math.degrees(math.atan2(c.y-CY,c.x-CX))))%360
        top[t]=max(top.get(t,-1e9),c.z)
raw=[min(top.get(t,ZOUT),ZOUT) for t in range(360)]
zb=[sum(raw[(t+k)%360] for k in range(-3,4))/7 for t in range(360)]
zb=[min(z,raw[t]) if t in top else z for t,z in enumerate(zb)]
print("brim degs",len(top),"zb min/max",round(min(zb),2),round(max(zb),2))
def ring(name,pad):
    bm=bmesh.new(); N=360; O=[];I=[];OT=[];IT=[]
    for t in range(N):
        a=math.radians(t); ca,sa=math.cos(a),math.sin(a); z=zb[t]-pad
        O.append(bm.verts.new((CX+R1*ca,CY+R1*sa,z))); I.append(bm.verts.new((CX+(R0-pad)*ca,CY+(R0-pad)*sa,z)))
        OT.append(bm.verts.new((CX+R1*ca,CY+R1*sa,340))); IT.append(bm.verts.new((CX+(R0-pad)*ca,CY+(R0-pad)*sa,340)))
    for t in range(N):
        u=(t+1)%N
        bm.faces.new((O[t],O[u],OT[u],OT[t])); bm.faces.new((I[u],I[t],IT[t],IT[u]))
        bm.faces.new((OT[t],OT[u],IT[u],IT[t])); bm.faces.new((I[t],I[u],O[u],O[t]))
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return newobj(name,me)
def disc(name,pad):
    bm=bmesh.new(); N=360; B=[];T=[]
    for t in range(N):
        a=math.radians(t); B.append(bm.verts.new((CX+R0*math.cos(a),CY+R0*math.sin(a),ZS-pad))); T.append(bm.verts.new((CX+R0*math.cos(a),CY+R0*math.sin(a),341)))
    bm.faces.new(list(reversed(B))); bm.faces.new(T)
    for t in range(N): u=(t+1)%N; bm.faces.new((B[t],B[u],T[u],T[t]))
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return newobj(name,me)
def region(name,pad):
    a=ring(name,pad); d=disc(name+"d",pad)
    mod(a,'BOOLEAN',operation='UNION',object=d,solver='MANIFOLD'); return a
try:
    rest=bpy.data.objects["_SC_Rest_Rebuild"]; hat=bpy.data.objects["V5_Hat"]
    WA=region("_tmpWA",0.0); WB=region("_tmpWB",0.0)
    P=worldcopy(rest,"_tmpP"); mod(P,'REMESH',mode='VOXEL',voxel_size=VOX)
    mod(P,'BOOLEAN',operation='INTERSECT',object=WA,solver='MANIFOLD')
    H=worldcopy(hat,"_tmpH",OFF); mod(H,'REMESH',mode='VOXEL',voxel_size=VOX)
    mod(H,'BOOLEAN',operation='DIFFERENCE',object=WB,solver='MANIFOLD')
    mod(H,'BOOLEAN',operation='UNION',object=P,solver='MANIFOLD')
    me=H.data.copy(); me.transform(Matrix.Translation((OFF,0,0))); me.transform(hat.matrix_world.inverted()); me.name="V5_Hat_Rebuild"
    new=bpy.data.objects.get("V5_Hat_Rebuild")
    if new is None:
        new=bpy.data.objects.new("V5_Hat_Rebuild",me)
        for c in hat.users_collection: c.objects.link(new)
    else: setdata(new,me)
    new.matrix_world=hat.matrix_world; new.hide_set(False)
    me.materials.clear()
    for mat in hat.data.materials: me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    hat.hide_set(True)
    bm=bmesh.new(); bm.from_mesh(me)
    print("verts",len(me.vertices),"nonmanifold",sum(1 for e in bm.edges if not e.is_manifold),"vol",round(bm.calc_volume(),1)); bm.free()
    import json; json.dump(zb,open(r"C:/Users/eduar/AppData/Local/Temp/zb.json","w"))
finally:
    for o in tmp:
        d=o.data; bpy.data.objects.remove(o)
        if d.users==0: bpy.data.meshes.remove(d)
