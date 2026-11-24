exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read()); exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib2.py").read())
from mathutils import Vector
out=[]
B=D['V5_Brim']
bm=bmesh.new(); bm.from_mesh(B.data); bm.faces.ensure_lookup_table()
nb_=Vector((-0.56,0.84,0)).normalized()
back=set(f for f in bm.faces if f.normal.dot(nb_)>0.999)
down=set(f for f in bm.faces if f.normal.z<-0.01 and f not in back)
def comp(seed,S):
    seen={seed}; st=[seed]
    while st:
        g=st.pop()
        for e in g.edges:
            for h in e.link_faces:
                if h in S and h not in seen: seen.add(h); st.append(h)
    return seen
best=set(); rest=set(down)
while rest:
    c=comp(next(iter(rest)),down); rest-=c
    if len(c)>len(best): best=c
R=best; added=0
for it in range(50):
    bow=[v for v in bm.verts if sum(1 for e in v.link_edges if sum(1 for f in e.link_faces if f in R)==1)>2]
    if not bow: break
    for v in bow:
        for f in v.link_faces:
            if f not in R and f not in back: R.add(f); added+=1
out.append(f"back faces {len(back)}, down {len(down)}, main {len(best)}, bowtie iters {it} added {added}")
bl=[e for e in bm.edges if sum(1 for f in e.link_faces if f in R)==1]
nb=bmesh.new(); top={}; bot={}
for f in R:
    for v in f.verts:
        if v.index not in top: top[v.index]=nb.verts.new(v.co); bot[v.index]=nb.verts.new((v.co.x,v.co.y,250.0))
for f in R:
    ids=[v.index for v in f.verts]
    nb.faces.new([top[i] for i in reversed(ids)]); nb.faces.new([bot[i] for i in ids])
for e in bl:
    f=[f for f in e.link_faces if f in R][0]; vs_=[v.index for v in f.verts]; a,b=e.verts[0].index,e.verts[1].index
    if vs_[(vs_.index(a)+1)%len(vs_)]!=b: a,b=b,a
    nb.faces.new([top[a],top[b],bot[b],bot[a]])
out.append(f"sweep nonmanifold {sum(1 for e in nb.edges if not e.is_manifold)}")
me=bpy.data.meshes.new('x'); nb.to_mesh(me); nb.free(); bm.free()
sw=mk('_TMP_BrimSweep',me)
s1=shifted(sw,0.05,'_TMP_SweepUp005')
for n in ('_TMP_SweepUp05',):
    o=D.get(n)
    if o: m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
def clean(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"crumbs {len(r)-1} (vol {sum(a for a,_,_,_ in r[1:]):.2f}) | "+stats(o)
hn=mk('_TMP_HatNew',boolean(D['V5_HatRest'],s1,'DIFFERENCE')); out.append(clean(hn))
lx=mk('_TMP_LipX',boolean(D['V5_HatRest'],s1,'INTERSECT')); out.append(clean(lx))
c=mk('_TMP_HeadC',boolean(D['_TMP_HeadB'],lx,'UNION')); out.append(clean(c))
print("\n".join(out))
