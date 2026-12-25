"""Step 14: Snoopy's round keyed Dowel (dia 30 x 20, rib 6x3) between head and body. V2.blend -- out.blend
Hole dia 30.4 x 10.5 square to the neck cut, notch to the front (downhill). Head hole gets a 45 deg cone roof (prints neck cut down)."""
import bpy,bmesh,sys,struct,numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; C=bpy.context
n=Vector((0,-.5373,.8434)).normalized(); X=Vector((1,0,0)); U=n.cross(X).normalized()   # n = body -> head, U = uphill/back
P=Vector((461,30.99,189.256)); P+=n*(143.0415-P.dot(n))
M=Matrix((X,U,n)).transposed().to_4x4(); M.translation=P
R,H,KW,KD,TIP=15.2,10.5,3.2,3.2,6.
def solid(name,sg,cone):
    # outline of circle + notch as one polygon, then rings (no boolean needed)
    a0=np.arcsin(KW/R); A=np.linspace(-np.pi/2+a0,1.5*np.pi-a0,120); pts=[(R*np.cos(a),R*np.sin(a)) for a in A]+[(-KW,-R-KD),(KW,-R-KD)]
    b=bmesh.new(); r0=[b.verts.new((x,y,-sg*1.)) for x,y in pts]; r1=[b.verts.new((x,y,sg*H)) for x,y in pts]; k=len(pts)
    for i in range(k): b.faces.new((r0[i],r0[(i+1)%k],r1[(i+1)%k],r1[i]))
    b.faces.new(r0); b.faces.new(r1); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.transform(M)
    me=D.meshes.new(name); b.to_mesh(me); b.free(); o=D.objects.new(name,me); C.scene.collection.objects.link(o); L=[o]
    if cone:
        b=bmesh.new(); h=R-.05-TIP; bmesh.ops.create_cone(b,cap_ends=True,segments=120,radius1=R-.05,radius2=TIP,depth=h,matrix=Matrix.Translation((0,0,H-.02+h/2))); b.transform(M); me=D.meshes.new("cone"); b.to_mesh(me); b.free(); c=D.objects.new("cone",me); C.scene.collection.objects.link(c); L.append(c)
    return L
def cut(o,c):
    o.hide_viewport=False; o.hide_set(False); m=o.modifiers.new("b","BOOLEAN"); m.operation="DIFFERENCE"; m.object=c; m.solver="MANIFOLD"; C.view_layer.update(); me=D.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; nm=old.name; o.data=me; D.meshes.remove(old); me.name=nm; D.objects.remove(c)
def vol(o):
    b=bmesh.new(); b.from_mesh(o.data); v=b.calc_volume(); nm=sum(not e.is_manifold for e in b.edges); b.free(); return v,nm
for name,sg in(("V5_Body",-1),("V5_Head",1)):
    o=D.objects[name]; T=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
    # nearest skin to the hole (neck face itself excluded: only points deeper than 1 mm)
    w=99
    for z in np.arange(4,H+(9 if name=="V5_Head" else 0),1.):
        r=R if z<=H else max(TIP,R-(z-H))
        for a in np.linspace(0,2*np.pi,72):
            q=M@Vector((r*np.cos(a),r*np.sin(a),sg*z)); d=Vector(M.to_3x3()@Vector((np.cos(a),np.sin(a),0))); h=T.ray_cast(q,d); w=min(w,h[3] or 99)
    dn=T.ray_cast(M@Vector((0,0,sg*H)),n*sg)[3]; v0=vol(o)
    L=solid("cut",sg,sg>0); vv=[vol(c)[0] for c in L]
    for c in L: cut(o,c)
    # boolean leaves tiny loose shells (specks/slits inside the solid): drop everything but the main shell
    b=bmesh.new(); b.from_mesh(o.data); seen=set(); G=[]
    for v in b.verts:
        if v in seen: continue
        q=[v]; g=[v]; seen.add(v)
        while q:
            for e in q.pop().link_edges:
                for y in e.verts:
                    if y not in seen: seen.add(y); q.append(y); g.append(y)
        G.append(g)
    G.sort(key=len); print("[",name,"dropped shells (verts)",[len(g) for g in G[:-1]]); assert all(len(g)<50 for g in G[:-1])
    for g in G[:-1]: bmesh.ops.delete(b,geom=g,context="VERTS")
    b.to_mesh(o.data); b.free()
    print("[",name,"min side wall",round(w,1),"material past floor",dn and round(dn,1),"vol",round(v0[0]),"->",round(vol(o)[0]),"cutters",[round(x) for x in vv],"nm",vol(o)[1])
b=open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\STL\Dowel.stl","rb").read(); k=struct.unpack("<I",b[80:84])[0]
a=np.frombuffer(b[84:],dtype=np.dtype([("f","<f4",12),("u","<u2")]),count=k)["f"].reshape(-1,4,3)[:,1:].reshape(-1,3).astype(float)-[-.13,16.52,190]
b=bmesh.new(); vs=[b.verts.new(p) for p in a]
for i in range(k): b.faces.new(vs[3*i:3*i+3])
bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.transform(M); me=D.meshes.new("V5_NeckPeg"); b.to_mesh(me); b.free(); o=D.objects.new("V5_NeckPeg",me)
for c in D.objects["V5_Body"].users_collection: c.objects.link(o)
print("[ peg",vol(o)); print("[ matrix",[list(r) for r in M])
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True); print("[ WROTE")
