# brim ramp: fill under brim from head outline (z=pl) easing up to brim underside over Lloc
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SRC=globals().get('SRC','V5_Brim'); L=globals().get('LRAMP',12.0); FR=globals().get('FR',0.6); H=0.4; TOPO=0.3; pl=264.98076
def bvh(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); return BVHTree.FromBMesh(bm),bm
TB,_=bvh(D[SRC]); TH,bmH=bvh(D['V5_PlushDog_Rebuild'])
def up(x,y):
    h=TB.ray_cast(Vector((x,y,250)),Vector((0,0,1)),60); return h[0].z if h[0] else None
cap=set(f for f in bmH.faces if f.normal.z>0.999 and all(abs(v.co.z-pl)<0.002 for v in f.verts))
adj={}
for e in bmH.edges:
    if sum(1 for f in e.link_faces if f in cap)==1:
        a,b=e.verts; adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
v0=next(iter(adj)); loop=[v0]; prev=None
while True:
    nx=[w for w in adj[loop[-1]] if w is not prev][0]
    if nx is v0: break
    prev=loop[-1]; loop.append(nx)
P=np.array([(v.co.x,v.co.y) for v in loop]); n=len(P)
T=np.roll(P,-3,0)-np.roll(P,3,0); N=np.stack([T[:,1],-T[:,0]],1); N/=np.linalg.norm(N,axis=1)[:,None]
q=P[0]+N[0]*0.3
if TH.ray_cast(Vector((q[0],q[1],pl+0.01)),Vector((0,0,-1)),0.05)[0] is not None: N=-N
W=np.zeros(n)
for i in range(n):
    if up(*(P[i]+N[i]*0.5)) is None: continue
    s=0.5
    while s<60 and up(*(P[i]+N[i]*s)) is not None: s+=0.5
    W[i]=s
k=31; Ls=np.minimum(L,FR*W); Ls=np.convolve(np.concatenate([Ls[-k:],Ls,Ls[:k]]),np.ones(2*k+1)/(2*k+1),'same')[k:-k]
Ls=np.minimum(Ls,FR*W)  # never past brim
kd=KDTree(n)
for i in range(n): kd.insert((P[i,0],P[i,1],0),i)
kd.balance()
m=W>0; x0,y0=P[m].min(0)-L-1; x1,y1=P[m].max(0)+L+1
xs=np.arange(x0,x1,H); ys=np.arange(y0,y1,H); nx_,ny_=len(xs),len(ys)
ok=np.zeros((nx_,ny_),bool); DD=np.full((nx_,ny_),-9.0); ZU=np.zeros((nx_,ny_)); zt=np.zeros((nx_,ny_)); zb=np.zeros((nx_,ny_))
for i,x in enumerate(xs):
    for j,y in enumerate(ys):
        c,ci,_=kd.find((x,y,0)); d=(x-P[ci,0])*N[ci,0]+(y-P[ci,1])*N[ci,1]; Ll=Ls[ci]
        if d<-0.6 or d>Ll or Ll<1.0: continue
        z=up(x,y)
        if z is None: continue
        if d<=0:
            if abs(z-pl)>0.05: continue
            qq=P[ci]+N[ci]*0.6; zu=up(*qq)
            if zu is None: continue
        else:
            if z<pl+0.05: continue
            zu=z if d>=0.6 else up(*(P[ci]+N[ci]*0.6))
            if zu is None: continue
        t=min(max(d,0)/Ll,1); s=1-(1-t)**2
        ok[i,j]=True; DD[i,j]=d; ZU[i,j]=zu; zt[i,j]=zu+TOPO; zb[i,j]=pl+(zu+0.1-pl)*s
NS=globals().get('SMOOTH',0)
inner=np.zeros_like(ok); inner[1:-1,1:-1]=ok[1:-1,1:-1]&ok[:-2,1:-1]&ok[2:,1:-1]&ok[1:-1,:-2]&ok[1:-1,2:]
free=inner&(DD>0.4)
for it in range(NS):
    av=zb.copy(); av[1:-1,1:-1]=(zb[:-2,1:-1]+zb[2:,1:-1]+zb[1:-1,:-2]+zb[1:-1,2:])/4
    zb=np.where(free,np.minimum(av,ZU+0.1),zb)
C=ok[:-1,:-1]&ok[1:,:-1]&ok[1:,1:]&ok[:-1,1:]
for it in range(20):
    bad=0
    for i in range(nx_-2):
        for j in range(ny_-2):
            a,b,c_,d_=C[i,j],C[i+1,j],C[i,j+1],C[i+1,j+1]
            if (a and d_ and not b and not c_) : C[i+1,j+1]=False; bad+=1
            elif (b and c_ and not a and not d_): C[i,j+1]=False; bad+=1
    if not bad: break
bm=bmesh.new(); TV={}; BV={}
def tv(i,j):
    if (i,j) not in TV: TV[i,j]=bm.verts.new((xs[i],ys[j],zt[i,j])); BV[i,j]=bm.verts.new((xs[i],ys[j],zb[i,j]))
    return TV[i,j],BV[i,j]
def cell(i,j): return 0<=i<C.shape[0] and 0<=j<C.shape[1] and C[i,j]
for i,j in zip(*np.nonzero(C)):
    cs=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; [tv(*p) for p in cs]
    bm.faces.new([TV[p] for p in cs]); bm.faces.new([BV[p] for p in cs[::-1]])
    for (a,b),nb in zip(zip(cs,cs[1:]+cs[:1]),[(i,j-1),(i+1,j),(i,j+1),(i-1,j)]):
        if not cell(*nb): bm.faces.new([TV[a],BV[a],BV[b],TV[b]])
nm=sum(1 for e in bm.edges if not e.is_manifold)
me=bpy.data.meshes.new('_TMP_Ramp'); bm.to_mesh(me); bm.free()
RP=mk('_TMP_Ramp',me); print("cells",int(C.sum()),"ramp nonmanifold",nm,"| Lloc range",round(Ls[W>0].min(),1),round(Ls.max(),1),"|",stats(RP))
