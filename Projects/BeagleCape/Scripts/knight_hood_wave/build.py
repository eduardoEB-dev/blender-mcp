import numpy as np,json,sys
from scipy.spatial import cKDTree,Delaunay
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix,csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import spsolve
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.0   # tangent strength
d=np.load('shell.npz');W=d['W'];lens=d['lens'];flat=d['flat']
loop=list(np.load('loop2.npy'));ni=int(np.load('ninner.npy'))
inner=loop[:ni];outer=loop[ni:]
kd=cKDTree(W)
bl=kd.query([367.1029052734375,-5.781423568725586,95.47919464111328])[1]
# B-left may not be on loop exactly: nearest loop vert
j=int(np.argmin(np.linalg.norm(W[outer]-W[bl],axis=1)))
top=outer[:j+1][::-1]          # B-left -> ... -> rim start (right)
left=[inner[0]]+outer[j:][::-1]  # inner start -> ... -> B-left  (reversed tail)
left=[inner[0]]+outer[j+1:][::-1]+[outer[j]]
print('inner',len(inner),'top',len(top),'left',len(left))
def arc(P):s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return s/s[-1],s[-1]
Ci=W[inner];Co=W[top];Cl=W[left]
si,Li=arc(Ci);so,Lo=arc(Co);sl,Ll=arc(Cl)
print('lens',Li.round(1),Lo.round(1),Ll.round(1))
# mesh adjacency (edges) for tangents
off=np.r_[0,np.cumsum(lens)[:-1]]
E=np.vstack([np.c_[flat[s:s+l],np.roll(flat[s:s+l],-1)] for s,l in zip(off,lens)])
n=len(W);el=np.linalg.norm(W[E[:,0]]-W[E[:,1]],axis=1)
G=coo_matrix((el,(E[:,0],E[:,1])),shape=(n,n)).tocsr();G=G.maximum(G.T)
bdall=np.unique(np.load('bd_all.npy'))
def cross_tan(C,ids,R=2.0):
    T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12
    out=[]
    D=dijkstra(G,indices=ids,limit=R)
    for k,i in enumerate(ids):
        m=np.isfinite(D[k]);m[bdall]=False
        nb=np.where(m)[0]
        if len(nb)==0: out.append(np.zeros(3));continue
        v=W[i]-W[nb].mean(0);v-=T[k]*(v@T[k]);out.append(v/(np.linalg.norm(v)+1e-12))
    return np.array(out)
Ti=cross_tan(Ci,inner);To=cross_tan(Co,top)
np.savez('tans.npz',Ti=Ti,To=To)
# resample helper: smoothed curve as function of u
def sm(C,s,sig):
    # smooth by arclength gaussian
    u=np.linspace(0,1,400);Cu=np.stack([np.interp(u,s,C[:,k]) for k in range(3)],1)
    return u,gaussian_filter1d(Cu,sig,axis=0,mode='nearest')
# DTW correspondence inner<->outer
N1,N2=300,600
ua=np.linspace(0,1,N1);ub=np.linspace(0,1,N2)
Ar=np.stack([np.interp(ua,si,gaussian_filter1d(Ci[:,k],1)) for k in range(3)],1)
Br=np.stack([np.interp(ub,so,Co[:,k]) for k in range(3)],1)
C=np.linalg.norm(Ar[:,None]-Br[None],axis=2)
Dp=np.full((N1+1,N2+1),np.inf);Dp[0,0]=0
for i in range(1,N1+1):
    r=Dp[i-1];row=np.empty(N2+1);row[0]=np.inf
    a=np.minimum(r[1:],r[:-1])  # from (i-1,j) or (i-1,j-1)
    cur=C[i-1]+a
    # allow (i,j-1) moves: cumulative min scan
    out=np.empty(N2);best=np.inf
    for j in range(N2):
        best=min(cur[j],best+C[i-1,j]) if j>0 else cur[j]
        out[j]=best
    Dp[i,1:]=out
i,j=N1,N2;path=[(i-1,j-1)]
while i>1 or j>1:
    c=[(Dp[i-1,j-1],i-1,j-1),(Dp[i-1,j],i-1,j),(Dp[i,j-1],i,j-1)]
    _,i,j=min(c);path.append((i-1,j-1))
path=np.array(path[::-1])
mapb=np.zeros(N2)
for jj in range(N2): mapb[jj]=ua[path[path[:,1]==jj,0]].mean()
mapb=gaussian_filter1d(mapb,8,mode='nearest');mapb=np.maximum.accumulate(mapb);mapb=(mapb-mapb[0])/(mapb[-1]-mapb[0])
so_u=np.interp(so,ub,mapb)   # outer verts -> u
so=so_u
uu,Ais=sm(Ci,si,6);_,Bos=sm(Co,so,6)
_,Tis=sm(Ti,si,12);_,Tos=sm(To,so,12)
Tis/=np.linalg.norm(Tis,axis=1,keepdims=True);Tos/=np.linalg.norm(Tos,axis=1,keepdims=True)
# param domain
Lu=Li*0.6+Lo*0.4;H=float(np.median(np.linalg.norm(Ais-Bos,axis=1)))
eps=0.02
def bulge(t):return eps*np.sin(np.pi*t)
pb=np.c_[si*Lu,-bulge(si)];pt=np.c_[so*Lu,H+bulge(so)]
pl=np.c_[-bulge(sl[1:-1]),sl[1:-1]*H]
bid=np.array(inner+top+left[1:-1]);bp=np.vstack([pb,pt,pl])
h=0.7
gx,gy=np.meshgrid(np.arange(h,Lu-h/2,h),np.arange(h,H-h/2,h))
ip=np.c_[gx.ravel(),gy.ravel()]
kb=cKDTree(bp);ip=ip[kb.query(ip)[0]>0.45*h]
UV=np.vstack([bp,ip]);nb_=len(bp)
tri=Delaunay(UV).simplices
print('Lu',Lu.round(1),'H',round(H,2),'pts',len(UV),'tris',len(tri))
# Hermite-Coons
def at(F,u):return np.stack([np.interp(u,uu,F[:,k]) for k in range(3)],1)
u=UV[:,0]/Lu;t=np.clip(UV[:,1]/H,0,1)
A=at(Ais,u);B=at(Bos,u);TA=at(Tis,u);TB=at(Tos,u)
D=np.linalg.norm(B-A,axis=1,keepdims=True)
h00=(1-3*t**2+2*t**3)[:,None];h01=(3*t**2-2*t**3)[:,None];h10=(t-2*t**2+t**3)[:,None];h11=(t**3-t**2)[:,None]
P=h00*A+h01*B+K*D*(h10*TA+h11*(-TB))
# left side correction with falloff in u
Lc=np.stack([np.interp(t,sl,Cl[:,k]) for k in range(3)],1)
t0=np.zeros_like(u);A0=at(Ais,t0);B0=at(Bos,t0);TA0=at(Tis,t0);TB0=at(Tos,t0);D0=np.linalg.norm(B0-A0,axis=1,keepdims=True)
P0=h00*A0+h01*B0+K*D0*(h10*TA0+h11*(-TB0))
wl=np.clip(1-UV[:,0]/(1.5*H),0,1);wl=(wl**2*(3-2*wl))[:,None]
P+=wl*(Lc-P0)
# exact boundary via harmonic displacement
Pex=P.copy();Pex[:nb_]=W[bid]
disp=np.zeros_like(P);disp[:nb_]=W[bid]-P[:nb_]
e=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);m=len(UV)
Ad=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(m,m)).tocsr();Ad=((Ad+Ad.T)>0).astype(float)
L=csr_matrix(np.diag(np.asarray(Ad.sum(1)).ravel()))-Ad if m<0 else None
import scipy.sparse as sp
L=sp.diags(np.asarray(Ad.sum(1)).ravel())-Ad
fr=np.arange(nb_,m);fx=np.arange(nb_)
Lff=L[fr][:,fr].tocsc();Lfx=L[fr][:,fx]
for k in range(3): disp[fr,k]=spsolve(Lff,-Lfx@disp[fx,k])
V=P+disp
np.savez('patch.npz',V=V,F=tri,bid=bid,nb=nb_,UV=UV)
print('z range',V[:,2].min().round(2),V[:,2].max().round(2))
