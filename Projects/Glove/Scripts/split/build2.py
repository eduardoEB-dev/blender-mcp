import numpy as np, struct, sys, shapely
from shapely.geometry import Polygon, Point
from load import load
from cut import section_loops, edge_pt
V,T=load('3D/Objects/object_1.model')
C=4.6; BL,BH,BT=20.0,8.0,2.0; CL=0.2; SL,SW=BL+2*CL,BT+2*CL; DEPTH=BH/2+0.25; ANG=[0,60,120]
loops,d=section_loops(V,T,1,C)
assert len(loops)==1
lp=loops[0]
ring=np.array([edge_pt(V,d,e)[[0,2]] for e in lp])
poly=Polygon(ring); print('section area',round(poly.area),'valid',poly.is_valid)
P=V[T]
def thick(x,z,side):
    # distance from cut plane to surface along y on given side (-1: y<C, +1: y>C) at (x,z): ray cast
    o=np.array([x,C,z]); dr=np.array([0,side,0.])
    e1=P[:,1]-P[:,0]; e2=P[:,2]-P[:,0]; h=np.cross(dr,e2); a=np.einsum('ij,ij->i',e1,h)
    ok=np.abs(a)>1e-12; f=np.zeros_like(a); f[ok]=1/a[ok]; s=o-P[:,0]; u=f*np.einsum('ij,ij->i',s,h)
    q=np.cross(s,e1); v=f*(q@dr); t=f*np.einsum('ij,ij->i',e2,q)
    m=ok&(u>=0)&(v>=0)&(u+v<=1)&(t>1e-6)
    return t[m].min() if m.any() else 0
def slot_pts(x,z,ang):
    a=np.radians(ang); u=np.array([np.cos(a),np.sin(a)]); v=np.array([-u[1],u[0]])
    return [np.array([x,z])+su*SL/2*u+sv*SW/2*v for su,sv in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def slot_ok(x,z,ang):
    rect=Polygon(slot_pts(x,z,ang))
    if not poly.buffer(-3).contains(rect): return False
    a=np.radians(ang); u=np.array([np.cos(a),np.sin(a)])
    for t in np.linspace(-SL/2,SL/2,5):
        px,pz=np.array([x,z])+t*u
        if min(thick(px,pz,-1),thick(px,pz,1))<DEPTH+1.5: return False
    return True
cands=[[x,z] for x in np.arange(-40,41,3.0) for z in np.arange(-46,34,3.0) if poly.buffer(-8).contains(Point(x,z))]
cands=np.array(cands); print('grid',len(cands))
okc={ang:[c for c in cands if slot_ok(c[0],c[1],ang)] for ang in ANG}
print({a:len(v) for a,v in okc.items()})
best=None
A0,A1,A2=[np.array(okc[a]) for a in ANG]
rng=np.random.default_rng(0)
for _ in range(20000):
    p=[A[rng.integers(len(A))] for A in (A0,A1,A2)]
    ar=abs((p[1][0]-p[0][0])*(p[2][1]-p[0][1])-(p[1][1]-p[0][1])*(p[2][0]-p[0][0]))/2
    if best is None or ar>best[0]: best=(ar,p)
pins=[(p[0],p[1],ang) for p,ang in zip(best[1],ANG)]
print('biscuits (x,z,angle):',[(round(a,1),round(b,1),c) for a,b,c in pins])
def half(side):
    """side -1 keeps y<C, +1 keeps y>C. returns verts, tris (outward)"""
    s=np.sign(d)
    keep=(s==side)
    verts=list(V); vid={}
    def ep(e):
        if e not in vid: vid[e]=len(verts); verts.append(edge_pt(V,d,e))
        return vid[e]
    tris=[]
    for t in T:
        k=keep[t]
        if k.all(): tris.append(list(t)); continue
        if not k.any(): continue
        # rotate so pattern handled generally: walk polygon clipping
        out=[]
        for m in range(3):
            a,b=t[m],t[(m+1)%3]
            if keep[a]: out.append(a)
            if keep[a]!=keep[b]: out.append(ep((min(a,b),max(a,b))))
        for m in range(1,len(out)-1): tris.append([out[0],out[m],out[m+1]])
    # cap with pin holes
    ringidx=[ep(e) for e in lp]
    key={}
    for i in ringidx: key[tuple(np.round(np.array(verts[i])[[0,2]],9))]=i
    holes=[]; hole_rings=[]
    for (x,z,ang) in pins:
        hr=[]; pts=[]
        for q in slot_pts(x,z,ang):
            p=np.array([q[0],C,q[1]]); hr.append(len(verts)); verts.append(p)
            key[tuple(np.round(p[[0,2]],9))]=hr[-1]; pts.append(q)
        holes.append(pts); hole_rings.append(hr)
    cap=Polygon(ring,holes)
    tri=shapely.constrained_delaunay_triangles(cap)
    ncap=0
    for g in tri.geoms:
        cs_=np.array(g.exterior.coords)[:3]
        ids=[key[tuple(np.round(c,9))] for c in cs_]
        a,b,c_=[np.array(verts[i]) for i in ids]
        nrm=np.cross(b-a,c_-a)[1]
        # outward normal of cap = -side direction... keep y<C: outward +y
        want=-side
        if np.sign(nrm)!=want: ids=[ids[0],ids[2],ids[1]]
        tris.append(ids); ncap+=1
    # slot walls + floor
    for (x,z,ang),hr in zip(pins,hole_rings):
        y2=C+side*DEPTH; r2=[]
        for i in hr:
            p=np.array(verts[i]).copy(); p[1]=y2; r2.append(len(verts)); verts.append(p)
        cen=np.array([x,C+side*DEPTH/2,z]); n=len(hr)
        faces=[]
        for m in range(n):
            a,b=hr[m],hr[(m+1)%n]; a2,b2=r2[m],r2[(m+1)%n]
            faces+=[[a,b,b2],[a,b2,a2]]
        faces+=[[r2[0],r2[1],r2[2]],[r2[0],r2[2],r2[3]]]
        for f in faces:
            pa,pb,pc=[np.array(verts[i]) for i in f]
            nr=np.cross(pb-pa,pc-pa)
            if nr@(cen-(pa+pb+pc)/3)<0: f=[f[0],f[2],f[1]]
            tris.append(f)
    verts=np.array(verts); tris=np.array(tris)
    used=np.unique(tris); remap=-np.ones(len(verts),int); remap[used]=np.arange(len(used))
    return verts[used],remap[tris]
def check(v,t,name):
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
    u,c=np.unique(np.sort(e,1),axis=0,return_counts=True)
    du,dc=np.unique(e,axis=0,return_counts=True)
    p=v[t]; vol=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6
    print(name,'tris',len(t),'bad edges',(c!=2).sum(),'dup directed',(dc>1).sum(),'vol cm3',round(vol/1000,2))
    return (c!=2).sum()==0 and (dc>1).sum()==0 and vol>0
def write_stl(p,v,t):
    tri=v[t]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    with open(p,'wb') as f:
        f.write(b'\0'*80+struct.pack('<I',len(t)))
        for nn,tt in zip(n,tri): f.write(struct.pack('<12fH',*nn,*tt.ravel(),0))
ok=True
for side,name in [(-1,'A'),(1,'B')]:
    v,t=half(side)
    ok&=check(v,t,name)
    # lay cut face down
    if side==-1: L=np.c_[v[:,0], v[:,2], C-v[:,1]]
    else:        L=np.c_[v[:,0],-v[:,2], v[:,1]-C]
    L[:,:2]-=(L[:,:2].min(0)+L[:,:2].max(0))/2
    print(name,'laid size',(L.max(0)-L.min(0)).round(1),'zmin',L[:,2].min().round(4))
    pt=L[t]; n=np.cross(pt[:,1]-pt[:,0],pt[:,2]-pt[:,0]); A=np.linalg.norm(n,axis=1)/2; nz=n[:,2]/(2*A+1e-12)
    zc=pt[:,:,2].mean(1); ov=(nz<-0.707)&(zc>0.3)
    print(name,'overhang mm2',A[ov].sum().round(),'max z of overhang',zc[ov].max().round(1) if ov.any() else 0, 'area>2mm up',A[ov&(zc>2)].sum().round())
    write_stl('GloveV2_Half%s.stl'%name,L,t)

def biscuit(ox,oy):
    r=1.5; pts=[]
    for cx,cy,a0 in [(BL/2-r,BH/2-r,0),(-BL/2+r,BH/2-r,90),(-BL/2+r,-BH/2+r,180),(BL/2-r,-BH/2+r,270)]:
        for a in np.radians(np.linspace(a0,a0+90,7)): pts.append([cx+r*np.cos(a)+ox,cy+r*np.sin(a)+oy])
    pts=np.array(pts); n=len(pts)
    v=np.r_[np.c_[pts,np.zeros(n)],np.c_[pts,np.full(n,BT)],[[ox,oy,0],[ox,oy,BT]]]
    t=[]
    for m in range(n):
        k=(m+1)%n; t+=[[m,k,n+k],[m,n+k,n+m],[2*n,k,m],[2*n+1,n+m,n+k]]
    return v,np.array(t)
vs=[];ts=[];off=0
for i in range(3):
    v,t=biscuit(0,i*(BH+6)); vs.append(v); ts.append(t+off); off+=len(v)
v=np.vstack(vs); t=np.vstack(ts); v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))/2
ok&=check(v,t,'Biscuits'); write_stl('GloveV2_Biscuits.stl',v,t)
print('ALL OK' if ok else 'FAIL')
