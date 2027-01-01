import bpy,bmesh,heapq,collections
from mathutils import Vector
P=[Vector(p) for p in PP]
src=bpy.data.objects['TMP_HoodShell_Wave'];assert src.mode=='OBJECT' and len(src.data.vertices)==NV
bm=bmesh.new();bm.from_mesh(src.data);bm.verts.ensure_lookup_table()
from mathutils.kdtree import KDTree
kd=KDTree(len(bm.verts))
for v in bm.verts:kd.insert(v.co,v.index)
kd.balance()
pv=[bm.verts[kd.find(p)[1]] for p in P]
def inbox(v,lo,hi):return all(lo[i]<=v.co[i]<=hi[i] for i in range(3))
strip=[f for f in bm.faces if all(inbox(v,(409,1.7,91.5),(412,2.7,95.7)) for v in f.verts)]
print('strip faces',len(strip),'bnd',sum(sum(e.is_boundary for e in f.edges) for f in strip))
bmesh.ops.delete(bm,geom=strip,context='FACES_ONLY')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces and inbox(v,(409,1.7,91.5),(412,2.7,95.7))],context='VERTS')
C=Vector((410,4.5,94))
be=[e for e in bm.edges if e.is_boundary and (e.verts[0].co-C).length<12]
adj=collections.defaultdict(list)
for e in be:
    for v in e.verts:adj[v].append(e)
def path(a,b,ban):
    D={a:0};prev={};h=[(0,a.index,a)]
    while h:
        d,_,v=heapq.heappop(h)
        if v is b:break
        if d>D[v]:continue
        for e in adj[v]:
            if e in ban:continue
            w=e.other_vert(v);nd=d+e.calc_length()
            if nd<D.get(w,1e9):D[w]=nd;prev[w]=(v,e);heapq.heappush(h,(nd,w.index,w))
    if b not in prev:return None
    es=[];v=b
    while v is not a:v,e=prev[v];es.append(e)
    return es
a=min(pv,key=lambda v:v.co.y);b=max(pv,key=lambda v:v.co.y)
print('ends',[round(x,2) for x in a.co],[round(x,2) for x in b.co],'deg',len(adj[a]),len(adj[b]))
bot=path(a,b,set())
bv={v for e in bot for v in e.verts}
print('bottom',len(bot),'len',round(sum(e.calc_length() for e in bot),2),'picks on it',sum(v in bv for v in pv),'zmax',round(max(v.co.z for v in bv),2))
top=path(a,b,set(bot))
if top:
    tv={v for e in top for v in e.verts};print('top',len(top),'len',round(sum(e.calc_length() for e in top),2),'y',round(min(v.co.y for v in tv),2),round(max(v.co.y for v in tv),2),'z',round(min(v.co.z for v in tv),2),round(max(v.co.z for v in tv),2),'shared verts',len(tv&bv))
cyc=bot+top
r=bmesh.ops.holes_fill(bm,edges=cyc,sides=100000);fs=r['faces'];print('fill faces',len(fs))
newf=bmesh.ops.triangulate(bm,faces=fs,quad_method='BEAUTY',ngon_method='BEAUTY')['faces']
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
nb=[e for e in bm.edges if e.is_boundary];print('new faces',len(newf),'open total',len(nb),'open within 12',sum((e.verts[0].co-C).length<12 for e in nb),'nonmanifold>2',sum(len(e.link_faces)>2 for e in bm.edges))
if DO:
    o=bpy.data.objects.get('TMP_W2')
    if o:bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('TMP_W2');bm.to_mesh(me);o=bpy.data.objects.new('TMP_W2',me);src.users_collection[0].objects.link(o);o.hide_set(True);print('verts',len(me.vertices))
bm.free()
