# Split waist: Belt (slab between 2 flat planes + loop/buckle/pouch tips), Body_Lower, top stays on source.
# Globals: SRC (object name), MODE 'test' | 'real'. Params knight_belt.json. Manifold solver.
import bpy, bmesh, json, math
from mathutils import Vector
D=json.load(open(r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_belt.json"))
st,sb=D['top'],D['bot']; c=D['c']; GAP=0.1
ptop=lambda x,y:x*st[0]+y*st[1]+st[2]
pbot=lambda x,y:x*sb[0]+y*sb[1]+sb[2]
sc=bpy.context.scene
def obj(name,bm):
    o=bpy.data.objects.get(name)
    if o: bpy.data.objects.remove(o,do_unlink=True)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def slab(name):
    bm=bmesh.new(); O=D['outline']
    T=[bm.verts.new((x,y,ptop(x,y))) for x,y in O]; B=[bm.verts.new((x,y,pbot(x,y))) for x,y in O]
    ct=bm.verts.new((c[0],c[1],ptop(*c))); cb=bm.verts.new((c[0],c[1],pbot(*c)))
    n=len(O)
    for i in range(n):
        j=(i+1)%n
        bm.faces.new((T[i],B[i],B[j],T[j])); bm.faces.new((ct,T[i],T[j])); bm.faces.new((cb,B[j],B[i]))
    return obj(name,bm)
def box(name,f,g):
    a=math.radians((f['a']+f['b'])/2); h=math.radians((f['b']-f['a'])/2)
    u=(math.cos(a),math.sin(a)); t=(-u[1],u[0]); w=f['rw']*math.sin(h)+g
    bm=bmesh.new(); vs=[]
    for uu in (f['ub']-g,f['uf']):
        for tt in (-w,w):
            x=c[0]+u[0]*uu+t[0]*tt; y=c[1]+u[1]*uu+t[1]*tt
            vs.append((x,y))
    Top=[bm.verts.new((x,y,ptop(x,y)+f['top']+g)) for x,y in vs]
    Bot=[bm.verts.new((x,y,pbot(x,y)+f['bot']-g)) for x,y in vs]
    for q in ((0,1,3,2),):
        bm.faces.new([Top[i] for i in q]); bm.faces.new([Bot[i] for i in reversed(q)])
    for i,j in ((0,1),(1,3),(3,2),(2,0)):
        bm.faces.new((Top[i],Bot[i],Bot[j],Top[j]))
    return obj(name,bm)
def apply(o,op,cutter):
    m=o.modifiers.new('b','BOOLEAN'); m.operation=op; m.object=cutter; m.solver='MANIFOLD'
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg)
    me=bpy.data.meshes.new_from_object(e); o.modifiers.remove(m)
    old=o.data; o.data=me; bpy.data.meshes.remove(old) if old.users==0 else None
def build(name,g):
    s=slab(name)
    for f in D['feat']:
        b=box('_tmpbox',f,g); apply(s,'UNION',b); bpy.data.objects.remove(b,do_unlink=True)
    return s
assert 'SnoopyDrDoom' in bpy.data.filepath
src=bpy.data.objects[SRC]; print('src',SRC,len(src.data.vertices),src.mode)
assert src.mode=='OBJECT'
cut=build('_belt_cut',0); gap=build('_belt_gap',GAP)
print('cut',len(cut.data.polygons),'gap',len(gap.data.polygons))
pre='_t_' if MODE=='test' else '_raw_'
def dup(n):
    o=bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o,do_unlink=True)
    o=bpy.data.objects.new(n,src.data.copy()); o.matrix_world=src.matrix_world; sc.collection.objects.link(o); return o
belt=dup(pre+'Belt'); apply(belt,'INTERSECT',cut)
rest=dup('_rest'); apply(rest,'DIFFERENCE',gap)
print('belt',len(belt.data.polygons),'rest',len(rest.data.polygons))
if MODE=='real':
    import numpy as np
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    assert (len(bpy.data.objects['Ref_DogKnight'].data.vertices),len(bpy.data.objects['Knight_Work'].data.vertices))==EXPECT
    def isl(o):
        # returns vertex lists largest first
        me=o.data; n=len(me.vertices); e=np.zeros(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
        p=np.arange(n)
        while True:
            q=np.minimum(p[e[:,0]],p[e[:,1]]); np.minimum.at(p,e[:,0],q); np.minimum.at(p,e[:,1],q); p2=p[p]
            if (p2==p).all() and (p[e[:,0]]==p[e[:,1]]).all(): break
            p=p2
        u,c_=np.unique(p,return_counts=True); ord_=np.argsort(-c_)
        return [(p==u[i]) for i in ord_], c_[ord_]
    def keep(o,mask,name=None):
        bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); idx=np.where(~mask)[0].tolist()
        bmesh.ops.delete(bm,geom=[bm.verts[i] for i in idx],context='VERTS')
        me=bpy.data.meshes.new(name or o.name); bm.to_mesh(me); bm.free(); return me
    # belt, drop stray specks
    m,cn=isl(belt); print('belt islands',cn[:6].tolist())
    bm_=keep(belt,m[0],'Belt'); bm_.transform(belt.matrix_world)
    m,cn=isl(rest); print('rest islands',cn[:6].tolist())
    top_me=keep(rest,m[0],'Ref_DogKnight'); lo_me=keep(rest,m[1],'Body_Lower'); lo_me.transform(rest.matrix_world)
    Parts=bpy.data.collections['Parts']
    def part(n,me,col):
        o=bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o,do_unlink=True)
        o=bpy.data.objects.new(n,me); Parts.objects.link(o); o.color=col; return o
    B=part('Belt',bm_,(.4,.22,.1,1)); L=part('Body_Lower',lo_me,(.25,.6,.3,1))
    # Knight_Work backup + same cut
    kw=bpy.data.objects['Knight_Work']; k0=bpy.data.objects.new('Knight_Work_prebelt',kw.data.copy()); k0.matrix_world=kw.matrix_world
    kw.users_collection[0].objects.link(k0); k0.hide_set(True); k0.hide_render=True
    kr=bpy.data.objects.new('_kw',kw.data.copy()); kr.matrix_world=kw.matrix_world; sc.collection.objects.link(kr); apply(kr,'DIFFERENCE',gap)
    m,cn=isl(kr); print('kw islands',cn[:6].tolist()); kw_me=keep(kr,m[0],'Knight_Work')
    ref=bpy.data.objects['Ref_DogKnight']; ref.data=top_me; kw.data=kw_me
    bpy.data.objects.remove(kr,do_unlink=True); bpy.data.objects.remove(rest,do_unlink=True); bpy.data.objects.remove(belt,do_unlink=True)
    for n_ in ('_belt_cut','_belt_gap'):
        bpy.data.objects.remove(bpy.data.objects[n_],do_unlink=True)
