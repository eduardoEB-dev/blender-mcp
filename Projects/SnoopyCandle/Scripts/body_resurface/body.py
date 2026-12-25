"""Resurface the whole visible body skin on one smooth radial surface; existing points are moved (no booleans, no seams).
Kept: neck edge, base edge, tail seat, tongue contact. blender -b V2.blend --python body.py -- out.blend sigma_mm"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out,SG=sys.argv[-2],float(sys.argv[-1]); CX,CY=462.,-11.
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
o=bpy.data.objects["V5_Body"]; me=o.data; assert o.matrix_world.is_identity
def tree(n):
    q=bpy.data.objects[n]; m=q.data; m.calc_loop_triangles(); return BVHTree.FromPolygons([q.matrix_world@v.co for v in m.vertices],[tuple(t.vertices) for t in m.loop_triangles])
BB=tree("V5_Body"); KEEP=[tree("V5_PlushTail"),tree("V5_PlushTongue")]
dt=np.radians(.5); TH=np.arange(720)*dt; Z=np.arange(45.25,182,.5); nt,nz=len(TH),len(Z)
def ray(a,z):
    p=BB.ray_cast(Vector((CX+130*np.cos(a),CY+130*np.sin(a),z)),Vector((-np.cos(a),-np.sin(a),0)))[0]; return np.hypot(p.x-CX,p.y-CY) if p else 0.
R=np.array([[ray(a,z) for z in Z] for a in TH])
# neck edge: first inward jump, or the crease (smallest radius) at the back
j0=int(np.searchsorted(Z,160)); zt=np.zeros(nt)
for i in range(nt):
    d=np.diff(R[i,j0:]); jp=np.where(np.abs(d)>1.5)[0]; e=jp[0] if len(jp) else len(d); zt[i]=Z[j0+int(np.argmin(R[i,j0:j0+e+1]))]
m=8; q=np.pad(zt,m,"wrap"); zt=np.array([q[i:i+2*m+1].min() for i in range(nt)]); K=np.exp(-.5*(np.arange(-m,m+1)/3.)**2); K/=K.sum(); zt=np.convolve(np.pad(zt,m,"wrap"),K,"valid"); print("[ neck edge z by angle",[(int(np.degrees(TH[i])),round(zt[i],1)) for i in range(0,nt,60)])
P=np.stack([CX+R*np.cos(TH)[:,None],CY+R*np.sin(TH)[:,None],np.broadcast_to(Z,R.shape)],-1)
def dkeep(p):
    q=[k.find_nearest(Vector(p),12.)[3] for k in KEEP]; return min([12.]+[x for x in q if x is not None])   # 0 = touching
D=np.full(R.shape,12.); near=(Z<85)[None]&(np.abs(np.degrees(TH)-90)<30)[:,None]|(Z>150)[None]&(np.abs(np.degrees(TH)-270)<40)[:,None]
for i,j in zip(*np.where(near)): D[i,j]=dkeep(P[i,j])
ok=(Z[None]<zt[:,None]-.6)&(R>20)&(D>.6)
from numpy.polynomial import chebyshev as Ch
zz=(Z-112)/68; Vz=Ch.chebvander(zz,9); Vt=np.stack([np.ones(nt)]+[f(n*TH) for n in range(1,9) for f in(np.cos,np.sin)],1); A=(Vt[:,None,:,None]*Vz[None,:,None,:]).reshape(nt*nz,-1); k=ok.ravel(); s=np.random.default_rng(0).permutation(np.where(k)[0])[:60000]
cf=np.linalg.lstsq(A[s],R.ravel()[s],rcond=1e-9)[0]; Bs=(A@cf).reshape(nt,nz); res=np.where(ok,R-Bs,0)
print("[ base fit residual p50/95/max",np.percentile(np.abs(res[ok]),[50,95,100]).round(2))
def gc(F,s,ax,wrap):
    n=int(4*s)+1; K=np.exp(-.5*(np.arange(-n,n+1)/s)**2); return np.apply_along_axis(lambda v: np.convolve(np.pad(v,n,"wrap") if wrap else np.pad(v,n),K,"valid"),ax,F)
gg=lambda F: gc(gc(F,SG/(82*dt),0,True),SG/.5,1,False); T=Bs+gg(res)/np.maximum(gg(ok.astype(float)),1e-6)
ss=lambda u: (lambda v: v*v*(3-2*v))(np.clip(u,0,1)); w=ss((zt[:,None]-.8-Z[None])/5)*ss((Z[None]-45.2)/2.3)*ss((D-.6)/2.5)*(R>20)
ch=np.abs(T-R)[w>.99]; print("[ sigma",SG,"change vs now mm p50/95/99/max",np.percentile(ch,[50,95,99,100]).round(3))
def bil(F,a,z):
    u=(a/dt)%nt; v=np.clip((z-Z[0])/.5,0,nz-1.001); i=u.astype(int)%nt; j=v.astype(int); u=u-np.floor(u); v=v-j; i1=(i+1)%nt; return (F[i,j]*(1-u)+F[i1,j]*u)*(1-v)+(F[i,j+1]*(1-u)+F[i1,j+1]*u)*v
b=bmesh.new(); b.from_mesh(me); vol=b.calc_volume(); st=lambda k: print("[",k,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges)); st("start")
def skin():
    c=np.array([v.co[:] for v in b.verts]); a=np.arctan2(c[:,1]-CY,c[:,0]-CX)%(2*np.pi); r=np.hypot(c[:,0]-CX,c[:,1]-CY); z=c[:,2]; rr=bil(R,a,z); return c,a,r,z,np.where((np.abs(r-rr)<.6)&(z<182),bil(w,a,z),0.)
c,a,r,z,ww=skin(); b.verts.index_update(); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3 and any(ww[v.index]>0 for v in f.verts)]); st("triangulated")
for it in range(12):   # refine coarse skin: split long edges of triangle pairs, longest first (stays closed)
    c,a,r,z,ww=skin(); b.verts.index_update(); b.verts.ensure_lookup_table(); es=sorted([(e.calc_length(),i,e) for i,e in enumerate(b.edges) if ww[e.verts[0].index]>0 and ww[e.verts[1].index]>0 and e.calc_length()>1.1],reverse=True); print("[ long edges",len(es)); n=0
    if not es: break
    for L,_,e in es:
        fs=list(e.link_faces)
        if len(fs)!=2 or any(len(f.verts)!=3 for f in fs) or any(x.calc_length()>L+1e-7 for f in fs for x in f.edges): continue
        op=[next(v for v in f.verts if v not in e.verts) for f in fs]
        if op[0] is op[1]: continue
        _,m=bmesh.utils.edge_split(e,e.verts[0],.5); n+=1
        for f,p in zip(fs,op): bmesh.utils.face_split(f,m,p)
    if n==0: break
st("refined")
c,a,r,z,ww=skin(); rn=r+ww*(bil(T,a,z)-r); mv=np.abs(rn-r); print("[ points moved",(mv>1e-4).sum(),"max mm",mv.max().round(3)); n=np.c_[CX+rn*np.cos(a),CY+rn*np.sin(a),z]; q=ww>0
b.verts.ensure_lookup_table()
for i in np.where(q)[0]: b.verts[i].co=n[i]
b.normal_update(); st("end"); print("[ volume",round(vol,1),"->",round(b.calc_volume(),1)); b.to_mesh(me); b.free(); np.savez(out[:-6]+".npz",R=R,T=T,w=w,zt=zt,TH=TH,Z=Z); bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE")
