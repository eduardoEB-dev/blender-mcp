# Ear = smoothed skin (EAR_Smooth from Smooth Surface workflow, minus PlushDog) outside keep zone K, original ear inside K.
# K = convex hull of mating verts (<MATE mm from PlushDog: plug, glue face, flat cap) ∪ vertical guide prism (top outline, ZT-0.3..ZH+2).
# Result written into EAR_Smooth preview (keeps its -X offset). Globals: EAR, ZT.
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
EAR=globals()['EAR']; ZT=globals()['ZT']; MATE=globals().get('MATE',0.3); OVL=globals().get('OVL',0.1); TB=globals().get('TB',0.05)
assert bpy.context.mode=='OBJECT'
E=bpy.data.objects[EAR]; P=bpy.data.objects[EAR+'_Smooth']; D=bpy.data.objects['PlushDog']; M=E.matrix_world.copy()
sc=bpy.context.scene.collection
def W(o):
    m=np.array(o.matrix_world); v=np.array([x.co[:] for x in o.data.vertices]); return v@m[:3,:3].T+m[:3,3]
D.data.calc_loop_triangles()
bh=BVHTree.FromPolygons([Vector(x) for x in W(D)],[t.vertices[:] for t in D.data.loop_triangles])
ov=W(E); zh=ov[:,2].max()
dist=np.array([bh.find_nearest(Vector(x))[3] for x in ov])
mate=ov[(dist<MATE)&(ov[:,2]<ZT-TB-0.05)]  # cap verts excluded: hull over cap+seam bulged over visible skin (L ear crease 2026-11-15)
def obj_from_bm(name,bm):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.objects.link(o); return o
bm=bmesh.new(); vs=[bm.verts.new(x) for x in mate]; bmesh.ops.convex_hull(bm,input=vs)
for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
H=obj_from_bm('_K_hull',bm)
top=ov[ov[:,2]>zh-0.02][:,:2]
bm=bmesh.new(); vs=[bm.verts.new((x,y,ZT-TB)) for x,y in top]+[bm.verts.new((x,y,zh+2)) for x,y in top]; bmesh.ops.convex_hull(bm,input=vs)
for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
G=obj_from_bm('_K_guide',bm)
lo=ov.min(0)-2; hi=ov.max(0)+2
bm=bmesh.new(); vs=[bm.verts.new((x,y,z)) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (ZT-TB,hi[2])]; bmesh.ops.convex_hull(bm,input=vs)
for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
SL=obj_from_bm('_K_slab',bm)
def boolean(o,c,op):
    m=o.modifiers.new('b','BOOLEAN'); m.object=c; m.operation=op; m.solver='MANIFOLD'; bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); old=o.data; o.data=me; assert o.data==me
    if old.users==0: bpy.data.meshes.remove(old)
boolean(H,G,'UNION'); boolean(H,SL,'UNION'); bpy.data.objects.remove(SL,do_unlink=True)
A=bpy.data.objects.new('_A',P.data.copy()); sc.objects.link(A); A.matrix_world=M
J=globals().get('DJIT')
Dm=D.matrix_world.copy()
if J: D.matrix_world=Matrix.Translation(Vector(J))@Dm; bpy.context.view_layer.update()
boolean(A,D,'DIFFERENCE')
D.matrix_world=Dm; bpy.context.view_layer.update()
boolean(A,H,'DIFFERENCE')
Hg=bpy.data.objects.new('_K_grow',H.data.copy()); sc.objects.link(Hg)
b=bmesh.new(); b.from_mesh(Hg.data); b.normal_update()
for v in b.verts: v.co+=v.normal*OVL
b.to_mesh(Hg.data); b.free()
B=bpy.data.objects.new('_B',E.data.copy()); sc.objects.link(B); B.matrix_world=M
boolean(B,Hg,'INTERSECT')
def vv(o):
    b=bmesh.new(); b.from_mesh(o.data); v=b.calc_volume(signed=True); b.free(); return round(v,1)
k=M.to_scale()[0]**3
def bb(o): w=W(o); return w.min(0).round(1).tolist(),w.max(0).round(1).tolist()
print('vol H',vv(H),'Hg',vv(Hg),'B',round(vv(B)*k,1),bb(B),'A',round(vv(A)*k,1),bb(A))
if globals().get('DEBUG'):
    for o,n in [(A,'_dbgA'),(B,'_dbgB'),(H,'_dbgH')]:
        c=bpy.data.objects.new(n,o.data.copy()); sc.objects.link(c); c.matrix_world=o.matrix_world
boolean(A,B,'UNION')
def stats(me):
    b=bmesh.new(); b.from_mesh(me); bad=sum(not e.is_manifold for e in b.edges); vol=b.calc_volume()*M.to_scale()[0]**3
    b.verts.ensure_lookup_table(); seen=set(); sh=[]
    for v in b.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); k=0
        while st:
            x=st.pop(); k+=1
            for e in x.link_edges:
                y=e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        sh.append(k)
    b.free(); return dict(v=len(me.vertices),bad=bad,vol=round(vol,1),shells=sorted(sh,reverse=True)[:6])
b=bmesh.new(); b.from_mesh(A.data); b.faces.ensure_lookup_table(); seen=set(); groups=[]
for f in b.faces:
    if f.index in seen: continue
    st=[f]; seen.add(f.index); g=[]
    while st:
        x=st.pop(); g.append(x)
        for e in x.edges:
            for y in e.link_faces:
                if y.index not in seen: seen.add(y.index); st.append(y)
    groups.append(g)
groups.sort(key=len,reverse=True); dropped=[len(g) for g in groups[1:]]
bmesh.ops.delete(b,geom=[f for g in groups[1:] for f in g],context='FACES')
bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS')
b.to_mesh(A.data); b.free(); print('dropped shells (faces)',dropped[:10])
old=P.data; P.data=A.data; assert P.data==A.data
for o in [A,B,H,G,Hg]: bpy.data.objects.remove(o,do_unlink=True)
bpy.data.meshes.remove(old)
# fit check: result verts inside head (ray parity, 2 of 3)
rv=W(P)-np.array(P.matrix_world)[:3,3]+np.array(M)[:3,3]
def inside(p):
    votes=0
    for d in [(0.0123,0.0071,1),(1,0.013,0.021),(-0.017,1,0.009)]:
        c=0;q=Vector(p);dv=Vector(d).normalized()
        while True:
            h=bh.ray_cast(q,dv)
            if h[0] is None: break
            c+=1;q=h[0]+dv*1e-4
        votes+=c%2
    return votes>=2
near=rv[[bh.find_nearest(Vector(x))[3]<0.05 for x in rv[::1]]]
print(EAR,'mate verts',len(mate),'orig',stats(E.data),'new',stats(P.data),'| verts within 0.05 of head',len(near),'inside head',sum(inside(x) for x in near))
