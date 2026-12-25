import sys; sys.path.insert(0,"insp"); from common import *
part,out=sys.argv[-2],sys.argv[-1]; H=O[part]; head=part=="head"; tmp=[]; sg=1 if head else -1
def mk(co,Fc):
    m=bpy.data.meshes.new("_b"); m.from_pydata(np.asarray(co).tolist(),[],[list(map(int,x)) for x in Fc]); b=bmesh.new(); b.from_mesh(m); bmesh.ops.triangulate(b,faces=b.faces); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    assert all(e.is_manifold for e in b.edges),sum(not e.is_manifold for e in b.edges); b.to_mesh(m); b.free(); o=bpy.data.objects.new("_b",m); bpy.context.scene.collection.objects.link(o); tmp.append(o); return o
def boo(o,x,op):
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=x; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); assert len(me.polygons)>1e5; o.data=me
def grid(co0,co1,nt,nz):
    I=np.arange(nt*nz).reshape(nt,nz); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); K=nt*nz; Fc=[*q,*(q[:,::-1]+K)]
    for b in(I[:,0],I[-1,:],I[::-1,-1],I[0,::-1]): Fc+=list(np.stack([b[:-1],b[:-1]+K,b[1:]+K,b[1:]],-1))
    return mk(np.vstack([co0.reshape(-1,3),co1.reshape(-1,3)]),Fc)
# 1 shared underside surface
s=np.load("fix/S.npz"); X,Y,N,S0,F=s["X"],s["Y"],s["N"],s["S"],s["F"]
c=F[:-1,:-1]&F[1:,:-1]&F[1:,1:]&F[:-1,1:]
for _ in range(20):    # drop cells that only touch at a corner
    p=np.pad(c,1); bad=(p[1:-1,1:-1]&p[2:,2:]&~p[2:,1:-1]&~p[1:-1,2:])|(p[1:-1,1:-1]&p[2:,:-2]&~p[2:,1:-1]&~p[1:-1,:-2]); 
    if not bad.any(): break
    c&=~bad
from collections import deque
I=np.arange(F.size).reshape(F.shape); q=np.argwhere(c); quad=np.stack([I[q[:,0],q[:,1]],I[q[:,0]+1,q[:,1]],I[q[:,0]+1,q[:,1]+1],I[q[:,0],q[:,1]+1]],-1)
E={}; 
for a in quad:
    for u,v in((a[0],a[1]),(a[1],a[2]),(a[2],a[3]),(a[3],a[0])): E[(u,v)]=1
rim=[(u,v) for u,v in E if (v,u) not in E]; XX,YY=np.meshgrid(X,Y,indexing="ij")
def slab(z0,z1):
    used=np.unique(quad); mp=-np.ones(F.size,int); mp[used]=np.arange(len(used)); K=len(used); P=np.c_[XX.ravel()[used],YY.ravel()[used]]; co=np.vstack([np.c_[P,z0.ravel()[used]],np.c_[P,z1.ravel()[used]]]); return mk(co,[*mp[quad][:,::-1],*(mp[quad]+K)]+[(mp[u],mp[v],mp[v]+K,mp[u]+K) for u,v in rim])
N=np.where(np.isfinite(N),N,170.); S0=np.where(np.isfinite(S0),S0,170.)
if head: cut=slab(N-12,N); fil=slab(N,np.maximum(N,S0)+1.5)
else: cut=slab(N,N+12); fil=slab(np.minimum(N,S0)-1.5,N)
boo(H,cut,"DIFFERENCE"); boo(H,fil,"UNION")
# 1b solid back plane on the body (closes old hairline seams)
if not head:
    u=np.load("fix/um.npz"); pl=.63707*YY+169.5131; from collections import Counter
    bk=(np.abs(u["h"]-pl)<.02)&(np.abs(u["b"]-pl)<.02)&(YY>6)
    for _ in range(3):   # close pin holes left by the seam
        n8=sum(np.roll(np.roll(bk,i,0),j,1).astype(int) for i in(-1,0,1) for j in(-1,0,1)); bk=bk|((n8>=6)&(YY>6)&(np.abs(u["h"]-pl)<.02))
    e=bk.copy()
    for _ in range(3): k=e.copy(); e[1:]&=k[:-1]; e[:-1]&=k[1:]; e[:,1:]&=k[:,:-1]; e[:,:-1]&=k[:,1:]
    c=e[:-1,:-1]&e[1:,:-1]&e[1:,1:]&e[:-1,1:]
    for _ in range(20):
        p=np.pad(c,1); bad=(p[1:-1,1:-1]&p[2:,2:]&~p[2:,1:-1]&~p[1:-1,2:])|(p[1:-1,1:-1]&p[2:,:-2]&~p[2:,1:-1]&~p[1:-1,:-2])
        if not bad.any(): break
        c&=~bad
    q=np.argwhere(c); quad=np.stack([I[q[:,0],q[:,1]],I[q[:,0]+1,q[:,1]],I[q[:,0]+1,q[:,1]+1],I[q[:,0],q[:,1]+1]],-1); E={(x,y):1 for a_ in quad for x,y in((a_[0],a_[1]),(a_[1],a_[2]),(a_[2],a_[3]),(a_[3],a_[0]))}; rim=[(x,y) for x,y in E if (y,x) not in E]
    print("[ back slab cells",len(quad)); boo(H,slab(pl-.5,pl+6),"DIFFERENCE"); boo(H,slab(pl-.7,pl),"UNION")
# 2 nicks at the visible neck line
m=np.load("fix/N.npz")
for nm,t0,t1 in(("R",324.6,337.4),("L",207.1,219.9)):
    if nm=="L" and not head: continue
    t,z,R,cf=m[nm+"_t"],m[f"{nm}_{part}_z"],m[f"{nm}_{part}"],m[nm+"_c"]
    def itf(x,y): x=x-460; return np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3],-1)@cf
    def r(a,zz):
        u=np.clip((a-t[0])/(t[1]-t[0]),0,len(t)-1.001); v=np.clip((zz-z[0])/(z[1]-z[0]),0,len(z)-1.001); i=u.astype(int); j=v.astype(int); p,q=u-i,v-j; return (R[i,j]*(1-p)+R[i+1,j]*p)*(1-q)+(R[i,j+1]*(1-p)+R[i+1,j+1]*p)*q
    def band(cut):
        a=np.arange(t0,t1+.01,.25) if cut else np.arange(t0-.5,t1+.51,.25); nz=22; A=np.repeat(a[:,None],nz+(0 if cut else 2),1); ca,sa=np.cos(np.radians(A)),np.sin(np.radians(A)); far=171.2 if head else 166.4
        zc=np.full(len(a),168.8)
        for _ in range(30): rc=r(a,zc); zc=itf(460+rc*np.cos(np.radians(a)),rc*np.sin(np.radians(a)))
        k=np.linspace(0,1,nz); k=k if cut else np.r_[k,1+.15/abs(far-168.7),1+.3/abs(far-168.7)]; ZZ=zc[:,None]*(1-k)+far*k; ro=r(A,ZZ); e=(A<t0-.01)|(A>t1+.01)|(k[None]>1.001); ro=ro+(1.5 if cut else np.where(e,-.05,.003)); ri=r(A,ZZ)-(2.2 if cut else 2.6)
        zo,zi=ZZ.copy(),ZZ.copy()
        if cut: zo[:,0]-=sg*1.5; zi[:,0]=itf(460+ri[:,0]*ca[:,0],ri[:,0]*sa[:,0])-sg*1.5
        else: zi[:,0]=itf(460+ri[:,0]*ca[:,0],ri[:,0]*sa[:,0])
        zi=np.where(sg*(zi-zi[:,:1])<0,zi[:,:1]+sg*.01*np.arange(zi.shape[1]),zi)
        f=lambda rr,zz: np.stack([460+rr*ca,rr*sa,zz],-1); return grid(f(ro,zo),f(ri,zi),*ZZ.shape)
    C,P=band(True),band(False); boo(H,C,"DIFFERENCE"); boo(H,P,"UNION")
b=bmesh.new(); b.from_mesh(H.data); seen=set(); kill=[]; sh=[]
for v in b.verts:
    if v in seen: continue
    q=[v]; g=[v]; seen.add(v)
    while q:
        for e in q.pop().link_edges:
            for y in e.verts:
                if y not in seen: seen.add(y); q.append(y); g.append(y)
    x=np.array([y.co for y in g]); sh.append((len(g),np.ptp(x,axis=0).round(2).tolist(),x.mean(0).round(1).tolist()))
    if len(g)<200: kill+=g
sh.sort(key=lambda x:-x[0]); print("[ shells",len(sh)); [print("[   ",x) for x in sh[:5]]
bmesh.ops.delete(b,geom=kill,context="VERTS"); b.to_mesh(H.data); print("[",part,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"vol",round(b.calc_volume(),1)); b.free()
for o in tmp: bpy.data.objects.remove(o)
bpy.data.libraries.write(out,{H.data}); print("[ WROTE")
