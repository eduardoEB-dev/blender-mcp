"""Step 15 (2/2): softly pointed tail (cartoon leaf shape, round tip). in.blend (after seat_tip.py) -- out.blend L B RHO UP PW SOFT
Old plug kept up to .4 mm below the REAL edge of the body's seat (measured by rays), then rings swept along a curve; first ring joins the cut edge (no boolean, no seam).
SOFT 0..1 = how much of the shoulder/bump behind the seat is flattened (top + sides, fades out on the belly)."""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; out=A[0]; Ln,B,RHO,UP,PW,SOFT=[float(x) for x in A[1:7]]
ss=lambda x:(lambda q:q*q*q*(q*(6*q-15)+10))(np.clip(x,0,1))
def smooth(f,h): F=np.fft.rfft(f); return np.fft.irfft(F*np.exp(-(np.arange(len(F))/h)**2),len(f))
o=bpy.data.objects["V5_PlushTail"]; off=np.array(o.matrix_world.translation)
n=np.array([0,1,-.2]); n/=np.linalg.norm(n); X=np.array([1.,0,0]); V=np.cross(X,n); V*=np.sign(V[2]); C0=np.array([461.1,68.92,62.1]); K=np.arange(360)/360*2*np.pi-np.pi
def polar(p): d=p-C0; return np.arctan2(d@V,d@X),np.hypot(d@V,d@X),d@n
# plug outline 5 mm deep = true pocket shape (nearer the skin the plug was shaved by the old body surface)
b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],dist=1e-5,plane_co=Vector(C0-5*n-off),plane_no=Vector(n),clear_outer=True); a,r,_=polar(np.array([v.co for v in b.verts if any(e.is_boundary for e in v.link_edges)])+off); b.free(); k=np.argsort(a); r0=np.interp(K,a[k],r[k],period=2*np.pi)
# body seat edge height along n
bd=bpy.data.objects["V5_Body"]; BT=BVHTree.FromPolygons([v.co for v in bd.data.vertices],[tuple(p.vertices) for p in bd.data.polygons]); h=[]
for q,rr in zip(K,r0):
    p=C0+X*np.cos(q)*(rr+.3)+V*np.sin(q)*(rr+.3)+n*20; g=BT.ray_cast(Vector(p),Vector(-n)); h.append((np.array(g[0])-C0)@n)
h=np.array(h); print("[ seat edge height every 30 deg from -180:",h[::30].round(2)); ed=smooth(np.min([np.roll(h,i) for i in range(-6,7)],0),25)-.4; print('[ cut below edge min/max',(h-ed).min().round(2),(h-ed).max().round(2))
b=bmesh.new(); b.from_mesh(o.data); P=np.array([v.co for v in b.verts])+off; a,_,_=polar(P); w=np.interp(a,K,ed,period=2*np.pi)
for v,x in zip(b.verts,w): v.co-=Vector(n*x)
bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],dist=1e-5,plane_co=Vector(C0-off),plane_no=Vector(n),clear_outer=True)
P=np.array([v.co for v in b.verts])+off; a,_,_=polar(P); w=np.interp(a,K,ed,period=2*np.pi)
for v,x in zip(b.verts,w): v.co+=Vector(n*x)
adj={}
for e in b.edges:
    if e.is_boundary:
        for v in e.verts: adj.setdefault(v,[]).append(e.other_vert(v))
assert all(len(x)==2 for x in adj.values()); v0=next(iter(adj)); loop=[v0,adj[v0][0]]
while True:
    x=[y for y in adj[loop[-1]] if y is not loop[-2]][0]
    if x is v0: break
    loop.append(x)
assert len(loop)==len(adj),(len(loop),len(adj)); a,rb,_=polar(np.array([v.co for v in loop])+off)
if np.sum(np.angle(np.exp(1j*(np.roll(a,-1)-a))))<0: loop=loop[::-1]; a=a[::-1]; rb=rb[::-1]
k=np.argsort(a); base=np.interp(K,a[k],rb[k],period=2*np.pi); print('[ cut edge vs deep outline max',abs(base-r0).max().round(3)); bsm=smooth(base,18); print("[ cut edge",len(loop),"pts; outline smoothing max",abs(base-bsm).max().round(3))
# taper profile offset by a sphere of radius RHO -> round tip
x=np.linspace(0,Ln-RHO,4000); g=(B-RHO)*(1-(x/(Ln-RHO))**PW)**.95; d=np.gradient(g,x); d[-1]=d[-2]; q=np.hypot(d,1); px=x-d/q*RHO; pr=g+RHO/q; t=np.linspace(np.arctan2(1,-d[-1]),0,400)[1:]
px=np.r_[px,Ln-RHO+RHO*np.cos(t)]; pr=np.r_[pr,RHO*np.sin(t)]; arc=np.r_[0,np.cumsum(np.hypot(np.diff(px),np.diff(pr)))]; N=int(arc[-1]/.35); s=np.interp(np.linspace(0,arc[-1],N+1),arc,px); R=np.interp(np.linspace(0,arc[-1],N+1),arc,pr); k0=s>.25; s,R=s[k0],R[k0]
z=np.linspace(0,Ln,2001); th=np.radians(-11.31+(UP+11.31)*(z/Ln)**2); cy=np.r_[0,np.cumsum(np.cos(th[1:])*Ln/2000)]; cz=np.r_[0,np.cumsum(np.sin(th[1:])*Ln/2000)]
def full(si,Ri):
    asp=1+.10*(1-ss(si/(Ln*.8))); m=ss((si-.8)/(Ln*.42)); e=Ri*asp/np.sqrt((np.cos(K)*asp)**2+np.sin(K)**2); return bsm*(1-m)+e*m
s1=20.; Rf=lambda q:np.interp(q,px,pr); r1=full(s1,Rf(s1)); m1=(full(s1+.2,Rf(s1+.2))-full(s1-.2,Rf(s1-.2)))/.4; ch=(r1-bsm)/s1; m0=np.minimum(ch+(ch-m1)*.55,.12)   # gently convex run from seat to taper
wt=SOFT*ss((np.sin(K)+.75)/.75)
def soft(si,f):
    if si>=s1: return f
    u=si/s1; H=bsm*(2*u**3-3*u*u+1)+m0*s1*(u**3-2*u*u+u)+r1*(3*u*u-2*u**3)+m1*s1*(u**3-u*u); return f+(H-f)*wt
rings=[]; dbg=[]
for si,Ri in zip(s[:-1],R[:-1]):
    T=np.interp(si,z,th); cc=C0+[0,np.interp(si,z,cy),np.interp(si,z,cz)]; vv=np.array([0,-np.sin(T),np.cos(T)]); hh=ed*(1-ss(si/9.)); f=ss((si+hh-h-.25)/1.8); rr=base*(1-f)+soft(si,full(si,Ri))*f   # plug outline until clear of the seat edge
    dbg.append((si,rr[270],rr[180])); rings.append([b.verts.new(cc+X*(r_*np.cos(k_))+vv*(r_*np.sin(k_))+n*h_-off) for r_,k_,h_ in zip(rr,K,hh)])
print("[ s, top radius, side radius:",[tuple(np.round(x,1)) for x in dbg[::8]])
R0=rings[0]; al=np.unwrap(a); al-=2*np.pi*round((al[0]-K[0])/(2*np.pi)); j0=int(np.round((al[0]-K[0])/(2*np.pi/360))); M=len(loop); i=j=0
KA=lambda j:K[0]+(j0+j)*2*np.pi/360; LA=lambda i:al[i%M]+2*np.pi*(i//M)
while i<M or j<360:
    if j>=360 or (i<M and LA(i+1)<=KA(j+1)): b.faces.new((loop[i%M],loop[(i+1)%M],R0[(j0+j)%360])); i+=1
    else: b.faces.new((loop[i%M],R0[(j0+j+1)%360],R0[(j0+j)%360])); j+=1
for q0,q1 in zip(rings,rings[1:]):
    for j in range(360): b.faces.new((q0[j],q0[(j+1)%360],q1[(j+1)%360],q1[j]))
tip=b.verts.new(C0+[0,np.interp(s[-1],z,cy),np.interp(s[-1],z,cz)]-off)
for j in range(360): b.faces.new((rings[-1][j],rings[-1][(j+1)%360],tip))
bmesh.ops.recalc_face_normals(b,faces=b.faces)
print("[ faces",len(b.faces),"nm",sum(not e.is_manifold for e in b.edges),"flipped",sum(e.is_manifold and not e.is_contiguous for e in b.edges),"vol",round(b.calc_volume(signed=True)),"tip",(np.array(tip.co)+off).round(1)); b.to_mesh(o.data); b.free()
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE")
