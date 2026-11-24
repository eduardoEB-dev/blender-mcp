exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read()); exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib2.py").read())
from mathutils import Vector, Matrix
out=[]
def clean(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"crumbs {len(r)-1} (vol {sum(a for a,_,_,_ in r[1:]):.2f}) | "+stats(o)
def extrude_region(bm,R,zbot,ztop=None,name='x'):
    # R faces; top = original coords (or flat ztop); bottom flat zbot; solid below top
    bl=[e for e in bm.edges if sum(1 for f in e.link_faces if f in R)==1]
    nb=bmesh.new(); top={}; bot={}
    for f in R:
        for v in f.verts:
            if v.index not in top:
                top[v.index]=nb.verts.new((v.co.x,v.co.y,v.co.z if ztop is None else ztop)); bot[v.index]=nb.verts.new((v.co.x,v.co.y,zbot))
    up=next(iter(R)).normal.z>0
    for f in R:
        ids=[v.index for v in f.verts]
        t=[top[i] for i in ids]; b_=[bot[i] for i in ids]
        if up: nb.faces.new(t); nb.faces.new(b_[::-1])
        else: nb.faces.new(t[::-1]); nb.faces.new(b_)
    for e in bl:
        f=[f for f in e.link_faces if f in R][0]; vs_=[v.index for v in f.verts]; a,b=e.verts[0].index,e.verts[1].index
        if vs_[(vs_.index(a)+1)%len(vs_)]!=b: a,b=b,a
        if up: nb.faces.new([top[b],top[a],bot[a],bot[b]])
        else: nb.faces.new([top[a],top[b],bot[b],bot[a]])
    nm=sum(1 for e in nb.edges if not e.is_manifold)
    me=bpy.data.meshes.new(name); nb.to_mesh(nb and me) if False else nb.to_mesh(me); nb.free()
    return me,nm,len(bl)
def largest(bm,S):
    best=set(); rest=set(S)
    while rest:
        seed=next(iter(rest)); seen={seed}; st=[seed]
        while st:
            g=st.pop()
            for e in g.edges:
                for h in e.link_faces:
                    if h in S and h not in seen: seen.add(h); st.append(h)
        rest-=seen
        if len(seen)>len(best): best=seen
    return best
def fix_bow(bm,R,excl=()):
    for it in range(50):
        bow=[v for v in bm.verts if sum(1 for e in v.link_edges if sum(1 for f in e.link_faces if f in R)==1)>2]
        if not bow: return it
        for v in bow:
            for f in v.link_faces:
                if f not in excl: R.add(f)
    return -1
SH=Matrix.Translation((220,0,0)); ref=D['_SC_Rest_Rebuild_BEFORE_BOTTOM_SEAL']
me=D['_SC_Rest_Rebuild'].data.copy(); me.transform(SH@ref.matrix_world); HR=mk('_TMP_HatOrig',me)
B=D['V5_Brim']
# 1 brim sweep (as s8), +0.05
bm=bmesh.new(); bm.from_mesh(B.data)
nbk=Vector((-0.56,0.84,0)).normalized()
back=set(f for f in bm.faces if f.normal.dot(nbk)>0.999)
R=largest(bm,set(f for f in bm.faces if f.normal.z<-0.01 and f not in back)); it=fix_bow(bm,R,back)
me,nm,nbd=extrude_region(bm,R,250.0,name='sw'); bm.free(); me.transform(Matrix.Translation((0,0,0.05)))
SW=mk('_TMP_Sweep',me); out.append(f"sweep nm {nm}")
# 2 head base: V5_PlushDog cleaned - hatorig - brim
me=D['V5_PlushDog'].data.copy(); me.transform(D['V5_PlushDog'].matrix_world); H0=mk('_TMP_H0',me); out.append(clean(H0))
HA=mk('_TMP_HA',boolean(H0,HR,'DIFFERENCE')); out.append(clean(HA))
HB=mk('_TMP_HB',boolean(HA,B,'DIFFERENCE')); out.append(clean(HB))
# 3 head outline prism from flat cap at plane
pl=264.98076
bm=bmesh.new(); bm.from_mesh(HB.data)
cap=set(f for f in bm.faces if f.normal.z>0.999 and all(abs(v.co.z-pl)<0.002 for v in f.verts))
cap=largest(bm,cap); it2=fix_bow(bm,cap)
me,nm2,nb2=extrude_region(bm,cap,pl-1.0,ztop=285.0,name='pr'); bm.free()
PR=mk('_TMP_Prism',me); out.append(f"cap faces {len(cap)} bow {it2} prism nm {nm2} | "+stats(PR))
# 4 fill = (hatorig ∩ sweep) ∩ prism
LX=mk('_TMP_LX',boolean(HR,SW,'INTERSECT')); out.append(clean(LX))
FL=mk('_TMP_Fill',boolean(LX,PR,'INTERSECT')); out.append(clean(FL))
HC=mk('_TMP_HC',boolean(HB,FL,'UNION')); out.append(clean(HC))
for nm_,x,y in (('head∩hat',HC,D['V5_HatRest']),('head∩brim',HC,B)):
    m=boolean(x,y,'INTERSECT'); b2=bmesh.new(); b2.from_mesh(m); out.append(f"{nm_} {b2.calc_volume():.3f}"); b2.free(); bpy.data.meshes.remove(m)
me=HC.data; n=len(me.polygons); Nn=np.empty(n*3); me.polygons.foreach_get('normal',Nn); Nn=Nn.reshape(-1,3)
C=np.empty(n*3); me.polygons.foreach_get('center',C); C=C.reshape(-1,3); A=np.empty(n); me.polygons.foreach_get('area',A)
k=(C[:,2]>264.0)&(Nn[:,2]<-0.7); out.append(f"overhang area {A[k].sum():.1f}")
print("\n".join(out))
