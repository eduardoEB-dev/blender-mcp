import bpy, bmesh, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W=sys.argv[sys.argv.index('--')+1]
d=np.load(W+'/new/orig.npz'); V,F=d['V'],d['F']; ear=np.load(W+'/ear_faces.npy'); loop=np.load(W+'/seam_clean.npy')
import json
L3=V[loop]; c=L3.mean(0); u,s,vt=np.linalg.svd(L3-c); nz=np.array(json.load(open(W+'/planeC.json'))['n']); ax=np.cross(nz,[0,0,1]); ax/=np.linalg.norm(ax); ay=np.cross(nz,ax)
print('loop plane sv',s.round(1),'n',nz.round(3))
P2=np.stack([(L3-c)@ax,(L3-c)@ay],1)
bm=bmesh.new(); vs=[bm.verts.new((p[0],p[1],0)) for p in P2]
for i in range(len(vs)): bm.edges.new((vs[i],vs[(i+1)%len(vs)]))
bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=bm.edges[:])
nb=len(vs); print('faces',len(bm.faces))
for it in range(4):
    inner=[e for e in bm.edges if not e.is_boundary and (e.calc_length()>0.7 or all(v.is_boundary for v in e.verts))]
    if not inner: break
    bmesh.ops.subdivide_edges(bm,edges=inner,cuts=1,use_grid_fill=False)
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    bmesh.ops.beautify_fill(bm,faces=bm.faces[:],edges=[e for e in bm.edges if not e.is_boundary])
# smooth interior in 2D a bit
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
for _ in range(20):
    bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v.index>=nb],factor=0.5,use_axis_x=True,use_axis_y=True,use_axis_z=False)
bm.verts.ensure_lookup_table()
X2=np.array([v.co[:2] for v in bm.verts]); T=np.array([[v.index for v in f.verts] for f in bm.faces]); n=len(X2)
bidx=[int(np.argmin(np.linalg.norm(X2-p,axis=1))) for p in P2]
assert len(set(bidx))==nb and max(np.linalg.norm(X2[bidx]-P2,axis=1))<1e-4
perm=bidx+[i for i in range(n) if i not in set(bidx)]; inv=np.empty(n,int); inv[perm]=np.arange(n)
X2=X2[perm]; T=inv[T]
# cotan Laplacian in 2D
I=[];J=[];Wt=[]
for t in T:
    for k in range(3):
        i,j,o=t[k],t[(k+1)%3],t[(k+2)%3]
        a=X2[i]-X2[o]; b=X2[j]-X2[o]; ct=(a@b)/max(abs(a[0]*b[1]-a[1]*b[0]),1e-12)
        I+=[i,j]; J+=[j,i]; Wt+=[0.5*ct,0.5*ct]
Wm=np.zeros((n,n)); np.add.at(Wm,(np.array(I),np.array(J)),np.array(Wt)); Lp=np.diag(Wm.sum(1))-Wm; print('n',n)
# inward dirs at loop verts
fnm=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
vn=np.zeros_like(V); 
for k in range(3): np.add.at(vn,F[:,k],fnm)
RAD=globals().get('RAD',1.5)
inw=-vn[loop]; inw/=np.linalg.norm(inw,axis=1,keepdims=True)
for _ in range(globals().get('DSM',20)): inw=(np.roll(inw,1,0)+2*inw+np.roll(inw,-1,0)); inw/=np.linalg.norm(inw,axis=1,keepdims=True)
X3=np.zeros((n,3)); X3[:nb]=L3
from math import inf
d2=np.linalg.norm(X2[nb:,None,:]-X2[None,:nb,:],axis=2); jn=d2.argmin(1); dn=d2.min(1)
ring=np.where(dn<RAD)[0]+nb
X3[ring]=L3[jn[ring-nb]]+dn[ring-nb,None]*inw[jn[ring-nb]]
fixed=np.r_[np.arange(nb),ring]; free=np.setdiff1d(np.arange(nb,n),ring)
print('ring',len(ring))
A=Lp[np.ix_(free,free)]; B=Lp[np.ix_(free,fixed)]
X3[free]=np.linalg.solve(A,-B@X3[fixed])
# relax interior (boundary fixed)
nbr=[set() for _ in range(n)]
for t in T:
    for a in t:
        for b in t:
            if a!=b: nbr[a].add(b)
nbr=[np.array(sorted(x)) for x in nbr]
dall=np.r_[np.zeros(nb),dn]
movable=[i for i in range(nb,n) if dall[i]>globals().get('KEEP',0.8)]
for _ in range(globals().get('RELAX',40)):
    Xn=X3.copy()
    for i in movable: Xn[i]=0.5*X3[i]+0.5*X3[nbr[i]].mean(0)
    X3=Xn
np.savez(W+'/cap.npz',X=X3,T=T,nb=nb)
# inside test of cap interior verts vs original
bvh=BVHTree.FromPolygons([Vector(v) for v in V],[tuple(f) for f in F])
out=0; near=[]
for p in X3[nb:]:
    o=Vector(p); cnt=0; dr=Vector((0.31,0.27,0.91)).normalized()
    while True:
        h=bvh.ray_cast(o,dr)
        if h[0] is None: break
        cnt+=1; o=h[0]+dr*1e-4
    if cnt%2==0: out+=1
    near.append(bvh.find_nearest(Vector(p))[3])
near=np.array(near); print('cap verts',n,'outside solid',out,'min dist to skin',near.min().round(3),'p5',np.percentile(near,5).round(2))
