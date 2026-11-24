import bpy,bmesh,heapq,collections
from mathutils import Vector
C=Vector(CC);R=RR
src=bpy.data.objects['TMP_HoodShell_Wave'];assert src.mode=='OBJECT' and len(src.data.vertices)==NV
bm=bmesh.new();bm.from_mesh(src.data);bm.verts.ensure_lookup_table()
def near(v,r=10):return (v.co-C).length<r
seed=[v for v in bm.verts if near(v,8) and any(e.is_boundary for e in v.link_edges)]
print('seed',len(seed))
D={v:0.0 for v in seed};h=[(0.0,v.index) for v in seed];heapq.heapify(h)
while h:
    d,i=heapq.heappop(h);v=bm.verts[i]
    if d>D.get(v,1e9):continue
    for e in v.link_edges:
        w=e.other_vert(v);nd=d+e.calc_length()
        if nd<R and nd<D.get(w,1e9):D[w]=nd;heapq.heappush(h,(nd,w.index))
df={f for v in D for f in v.link_faces}
bmesh.ops.delete(bm,geom=list(df),context='FACES_ONLY')
for it in range(10):
    bad={f for f in bm.faces if near(f.verts[0]) and sum(e.is_boundary for e in f.edges)>=2}
    pin=[v for v in bm.verts if near(v) and sum(e.is_boundary for e in v.link_edges)>2]
    bad|={f for v in pin for f in v.link_faces}
    if not bad:break
    bmesh.ops.delete(bm,geom=list(bad),context='FACES_ONLY')
loose=[v for v in bm.verts if not v.link_faces and near(v,15)];bmesh.ops.delete(bm,geom=loose,context='VERTS')
be=[e for e in bm.edges if e.is_boundary and near(e.verts[0],12)]
adj=collections.defaultdict(list)
for e in be:
    for v in e.verts:adj[v].append(e)
seen=set();comps=[]
for e in be:
    if e in seen:continue
    st=[e];c=[]
    while st:
        x=st.pop()
        if x in seen:continue
        seen.add(x);c.append(x);st+=[y for v in x.verts for y in adj[v]]
    comps.append(c)
newf=[]
for c in comps:
    vs={v for e in c for v in e.verts};deg=collections.Counter(v for e in c for v in e.verts)
    print('comp',len(c),'odd',sum(d!=2 for d in deg.values()),[round(x,1) for x in list(vs)[0].co])
    ends=[v for v,d in deg.items() if d==1]
    if len(ends)==2 and all(d<=2 for d in deg.values()):
        g=(ends[0].co-ends[1].co).length;print(' ends',[round(x,2) for x in ends[0].co],[round(x,2) for x in ends[1].co],'gap',round(g,2),'edge exists',bm.edges.get(ends) is not None)
        if g<GAP and bm.edges.get(ends) is None:c=c+[bm.edges.new(ends)];deg=collections.Counter(v for e in c for v in e.verts)
    if any(d!=2 for d in deg.values()):print(' skip',dict(collections.Counter(deg.values())));continue
    r=bmesh.ops.holes_fill(bm,edges=c,sides=100000)
    if not r['faces']:print('fill failed');continue
    newf+=bmesh.ops.triangulate(bm,faces=r['faces'],quad_method='BEAUTY',ngon_method='BEAUTY')['faces']
nfs={f for f in newf if f.is_valid}
for it in range(20000):
    es=[e for e in {e for f in nfs for e in f.edges} if len(e.link_faces)==2]
    es=[e for e in es if e.calc_length()>0.5]
    if not es:break
    es.sort(key=lambda e:-e.calc_length())
    done=set();ns=0
    for e in es:
        if not e.is_valid or e in done or len(e.link_faces)!=2:continue
        fs=list(e.link_faces)
        if any(len(f.verts)!=3 for f in fs):continue
        # longest-edge rule: only split if e is longest in both faces
        if any(f in nfs and max(x.calc_length() for x in f.edges)>e.calc_length()+1e-9 for f in fs):continue
        opp=[[v for v in f.verts if v not in e.verts][0] for f in fs]
        a0,b0=e.verts
        ne,nv=bmesh.utils.edge_split(e,a0,0.5)
        for f,o in zip(fs,opp):
            inn=f in nfs
            f2,l=bmesh.utils.face_split(f,nv,o)
            if inn:nfs.add(f2)
            done|=set(f.edges)|set(f2.edges)
        ns+=1
    if ns==0:print('stuck',len(es));break
newf=[f for f in nfs if f.is_valid]
print('bisect iters',it)
for f in bm.faces:f.select=False
for f in newf:f.select=True
nb=[e for e in bm.edges if e.is_boundary];print('deleted',len(df),'new faces',len(newf),'open total',len(nb),'open within 12',sum(near(e.verts[0],12) for e in nb),'nonmanifold>2',sum(len(e.link_faces)>2 for e in bm.edges))
if DO:
    o=bpy.data.objects.get('TMP_W2')
    if o:bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('TMP_W2');bm.to_mesh(me);o=bpy.data.objects.new('TMP_W2',me);src.users_collection[0].objects.link(o);o.hide_set(True);print('verts',len(me.vertices))
bm.free()
