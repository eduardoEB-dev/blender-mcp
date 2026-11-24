import numpy as np,scipy.sparse as sp,collections
from scipy.sparse.linalg import spsolve
d=np.load('w2.npz');X=d['W'];lens=d['lens'];flat=d['flat'];sel=d['sel'];N=len(X)
off=np.r_[0,np.cumsum(lens)[:-1]]
F=np.array([flat[s:s+l] for s,l,k in zip(off,lens,sel) if k]);assert F.shape[1]==3
E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);S=np.sort(E,1);u,cn=np.unique(S,axis=0,return_counts=True)
B=u[cn==1];nb=collections.defaultdict(list)
for a,b in B:nb[a].append(b);nb[b].append(a)
assert all(len(v)==2 for v in nb.values()),'loop not simple'
P=np.array(eval(open('h5_picks.txt').read()))
ia=int(np.argmin(np.linalg.norm(X-P[np.argmin(P[:,1])],axis=1)));ib=int(np.argmin(np.linalg.norm(X-P[np.argmax(P[:,1])],axis=1)))
assert ia in nb and ib in nb
# walk loop from ia
L=[ia];prev=None
while True:
    c=L[-1];n=[x for x in nb[c] if x!=prev][0] if prev is not None else nb[c][0]
    if n==ia:break
    prev=c;L.append(n)
L=np.array(L);k=int(np.where(L==ib)[0][0])
s1=L[:k+1];s2=np.r_[L[k:],ia]
# bottom = segment with lower mean z
if X[s1,2].mean()<X[s2,2].mean():bot,oth=s1,s2[::-1]
else:bot,oth=s2[::-1],s1
# oth runs ia->...->ib via side up, top, side down. corners: leave side where y departs from end y
ya,yb=X[ia,1],X[ib,1]
i0=0
while abs(X[oth[i0+1],1]-ya)<0.2:i0+=1
i1=len(oth)-1
while abs(X[oth[i1-1],1]-yb)<0.2:i1-=1
Ls=oth[:i0+1];T=oth[i0:i1+1];Rs=oth[i1:][::-1]
print('bot',len(bot),'left',len(Ls),X[Ls[-1]].round(2),'top',len(T),'right',len(Rs),X[Rs[-1]].round(2))
def arc(idx):
    q=X[idx];t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];return t/t[-1]
def curve(idx):
    t=arc(idx);q=X[idx];return lambda s:np.stack([np.interp(s,t,q[:,j]) for j in range(3)],-1)
Bc,Tc,Lc,Rc=curve(bot),curve(T),curve(Ls),curve(Rs)
UV=np.zeros((N,2));fix={}
for i,t in zip(bot,arc(bot)):fix[i]=(t,0)
for i,t in zip(T,arc(T)):fix[i]=(t,1)
for i,t in zip(Ls,arc(Ls)):fix[i]=(0,t)
for i,t in zip(Rs,arc(Rs)):fix[i]=(1,t)
vs=np.unique(F);inner=np.array([v for v in vs if v not in fix]);idx={v:i for i,v in enumerate(inner)}
A=sp.lil_matrix((len(inner),len(inner)));rhs=np.zeros((len(inner),2))
ad=collections.defaultdict(set)
for a,b in S:ad[a].add(b);ad[b].add(a)
for v in inner:
    r=idx[v];A[r,r]=len(ad[v])
    for w in ad[v]:
        if w in idx:A[r,idx[w]]-=1
        else:rhs[r]+=fix[w]
A=A.tocsc();uv=np.stack([spsolve(A,rhs[:,j]) for j in range(2)],-1)
U,Vv=uv[:,0],uv[:,1]
Q=(1-Vv)[:,None]*Bc(U)+Vv[:,None]*Tc(U)+(1-U)[:,None]*Lc(Vv)+U[:,None]*Rc(Vv)
c00,c10,c01,c11=X[bot[0]],X[bot[-1]],X[T[0]],X[T[-1]]
Q-=((1-U)*(1-Vv))[:,None]*c00+(U*(1-Vv))[:,None]*c10+((1-U)*Vv)[:,None]*c01+(U*Vv)[:,None]*c11
Y=X.copy();Y[inner]=Q
# flipped check vs uv
def area2(P2):return np.cross(P2[:,1]-P2[:,0],P2[:,2]-P2[:,0])
UVa=np.zeros((N,2));UVa[inner]=uv
for v,t in fix.items():UVa[v]=t
ar=area2(UVa[F]);print('uv flips',(np.sign(ar)!=np.sign(np.median(ar))).sum(),'of',len(F),'move max',np.linalg.norm(Y-X,axis=1).max().round(2))
np.save('w2_Y.npy',Y)
