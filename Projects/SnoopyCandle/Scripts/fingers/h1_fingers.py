"""fingers 2/3 (venv): three fingers, two crisp grooves per hand (layout from user's Tripo dog: front/mid/back finger 28/32/40 % of the width, grooves ~24 % of the arm).
Arm as signed distance on a grid, old thumb notch rounded off, grooves carved, marching cubes. cwd = work folder. args: side(L|R) D(depth) T0(groove start from tip) out"""
import sys,time,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates,gaussian_filter,gaussian_filter1d
from skimage.measure import marching_cubes
t_=time.time(); side,D,T0,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; H=.25; ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1)); say=lambda *a:print(side,round(time.time()-t_),"s",*a,flush=True)
def dense(c,t,s=.4):
    v=c[t]; n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); ok=np.linalg.norm(n,axis=1)>2e-3; v,n=v[ok],n[ok]; n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]; L=np.sqrt(((v-np.roll(v,1,1))**2).sum(2)).max(1); P=[];N=[]; k=np.clip(np.ceil(L/s).astype(int),1,60)
    for m in np.unique(k):
        q=v[k==m]; i,j=np.meshgrid(np.arange(m),np.arange(m),indexing="ij"); g=i+j<m; b1=(i[g]+1/3)/m; b2=(j[g]+1/3)/m; P.append((q[:,None,0]*(1-b1-b2)[None,:,None]+q[:,None,1]*b1[None,:,None]+q[:,None,2]*b2[None,:,None]).reshape(-1,3)); N.append(np.repeat(n[k==m],g.sum(),0))
    return np.concatenate(P),np.concatenate(N)
class S:
    def __init__(s,c,t): s.P,s.N=dense(c,t); s.T=cKDTree(s.P); _,j=s.T.query(s.P,8,workers=8); s.N=np.median(s.N[j],axis=1); s.N/=np.maximum(np.linalg.norm(s.N,axis=1),1e-9)[:,None]
    def __call__(s,x): d,i=s.T.query(x,workers=8); h=((x-s.P[i])*s.N[i]).sum(1); return np.where(d<1.2,h,np.sign(h)*d)
class Grid:
    def __init__(g,lo,hi,h): g.lo,g.h=np.asarray(lo,float),h; g.n=np.ceil((hi-g.lo)/h).astype(int)+1; g.sh=tuple(g.n)
    def pts(g,i=None):
        i=np.arange(np.prod(g.n)) if i is None else i; return g.lo+g.h*np.stack(np.unravel_index(i,g.sh),1)
    def sdf(g,s,iso=0.,band=2.):   # exact near iso, interpolated elsewhere
        K=Grid(g.lo,g.lo+g.h*g.n+3.,3.); C=s(K.pts()).reshape(K.sh); F=map_coordinates(C,[ (q*g.h/3.) for q in np.meshgrid(*[np.arange(n) for n in g.n],indexing="ij")],order=1,mode="nearest").ravel(); k=np.where(abs(F-iso)<band+3.)[0]; F[k]=s(g.pts(k)); return F
q=np.load(f"hd_V5_PlushArm{side}.npz"); c,t=q["c"],q["t"]; b=np.load("hd_V5_Body.npz"); k=((b["c"][b["t"]]>c.min(0)-12)&(b["c"][b["t"]]<c.max(0)+12)).all((1,2)); arm=S(c,t); body=S(b["c"],b["t"][k])
sx=-1 if side=="L" else 1; o=np.array([sx*.93,-.33,.12]); o/=np.linalg.norm(o)
p=c[body(c)>.3]; q_=p-p.mean(0); q_=q_-np.outer(q_@o,o); a=np.linalg.svd(q_[::5],full_matrices=False)[2][0]; a*=-np.sign(a[2]); w=np.cross(a,o); w*=-np.sign(w[1])   # a: down the arm, w: towards the front
tip=(p@a).max(); say("axis",a.round(2),"front",w.round(2),"arm length",round(np.ptp(p@a),1),"width at 6/12/20/30 mm",[round(float(np.ptp(p[abs(p@a-(tip-d))<.6]@w)),1) for d in(6,12,20,30)])
r=p[abs(p@a-(tip-18))<1.]@w; w0,w1=r.min(),r.max(); g=[w0+(w1-w0)*f for f in(.30,.585)]; h=(w1-w0)*.16
G0=Grid(c.min(0)-10,c.max(0)+10,H); X=G0.pts(); F=G0.sdf(arm); say("grid",G0.sh)
# old thumb notch + corner rounded off, hand only
u=X@a; G=gaussian_filter(F.reshape(G0.sh),4/H,truncate=2.5).ravel()-.8; G=F+(G-F)*ss((u-(tip-34))/18); m=abs(F)<.2; say("hand rounding moves skin by p5/50/95/max",np.percentile((F-G)[m&(u>tip-20)],[0,5,50,95,100]).round(2))
# grooves: each finger a rounded lobe, groove = where two lobes meet
k=np.where((abs(G)<7)&(u>tip-T0-1))[0]; s=X[k]@w; mid=(g[0]+g[1])/2; hm=(g[1]-g[0])/2; P_=2.4; sx_=np.arange(s.min()-3,s.max()+3,.02)   # lobe profile across the hand, groove bottom rounded (.4 mm)
q=np.where(sx_<g[0],np.clip(1-(g[0]-sx_)/h,0,1),np.where(sx_>g[1],np.clip(1-(sx_-g[1])/h,0,1),abs(sx_-mid)/hm)); lobe=np.interp(s,sx_,gaussian_filter1d(1-(1-np.clip(q,0,1)**P_)**(1/P_),.4/.02))
G[k]+=D*ss((u[k]-(tip-T0))/9)*ss((body(X[k])+.3)/3.3)*lobe
v,f,_,_=marching_cubes(gaussian_filter(G.reshape(G0.sh),.8),0,spacing=(H,)*3); v+=G0.lo; vol=np.einsum("ij,ij->i",v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
if vol<0: f=f[:,::-1]
import scipy.sparse as sp   # even out the triangles: points slide along the surface only
E_=np.concatenate([f[:,:2],f[:,1:],f[:,[2,0]]]); W=sp.coo_matrix((np.ones(len(E_)*2),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),(len(v),)*2).tocsr(); W.data[:]=1; W=sp.diags(1/np.asarray(W.sum(1)).ravel())@W
for _ in range(6):
    N=np.zeros_like(v); n_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3): np.add.at(N,f[:,k],n_)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; dv=W@v-v; v=v+.6*(dv-(dv*N).sum(1)[:,None]*N)
e=abs(arm(v[v@a<tip-46])); np.savez(out,c=v,t=f); say("fingers front/mid/back",np.round([w1-g[1],g[1]-g[0],g[0]-w0],1),"| verts",len(v),"vol",round(abs(vol)),"| rest of arm off by p99/max",np.percentile(e,[99,100]).round(3))
