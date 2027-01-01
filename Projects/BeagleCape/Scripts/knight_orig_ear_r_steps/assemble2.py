# ear = exact skin faces + zipper strip (seam -> S_trim boundary) + S_trim. Offline numpy; checks in blender after.
import numpy as np, collections, sys
from scipy.spatial import cKDTree
d=np.load('orig.npz'); VO,FO=d['V'],d['F']; ear=np.load('ear_faces.npy'); path=np.load('seamR.npy')
st=np.load('S_trim.npz'); VS,FS=st['V'],st['F']
# S boundary loop ordered
E=np.r_[FS[:,[0,1]],FS[:,[1,2]],FS[:,[2,0]]]; cnt=collections.Counter(map(tuple,np.sort(E,1)))
adj=collections.defaultdict(list)
for u,v in [k for k,c in cnt.items() if c==1]: adj[u].append(v); adj[v].append(u)
s0=next(iter(adj)); Lb=[s0]; prev=None; cur=s0
while True:
    nx=[x for x in adj[cur] if x!=prev]; nxt=nx[0]
    if nxt==s0: break
    prev,cur=cur,nxt; Lb.append(cur)
Lb=np.array(Lb); A_=VO[path]; B_=VS[Lb]
# align direction: compare correspondence monotonicity
tB=cKDTree(B_); _,j=tB.query(A_)
dj=np.diff(np.r_[j,j[:1]]); dj=(dj+len(B_)//2)%len(B_)-len(B_)//2
if np.median(dj)<0: Lb=Lb[::-1]; B_=B_[::-1]; tB=cKDTree(B_); _,j=tB.query(A_)
# start B at correspondence of A[0]
Lb=np.roll(Lb,-j[0]); B_=VS[Lb]
# optimal tiling by DP (min total diagonal length), A start fixed, B start = nearest to A[0]
na,nb=len(A_),len(B_)
A2=np.r_[A_,A_[:1]]; B2=np.r_[B_,B_[:1]]
INF=1e18; C=np.full((na+1,nb+1),INF); P=np.zeros((na+1,nb+1),np.int8); C[0,0]=0
dAB=lambda i,k: np.linalg.norm(A2[i]-B2[k])
for i in range(na+1):
    for k in range(nb+1):
        if i==0 and k==0: continue
        best=INF; arg=0
        if i>0 and C[i-1,k]<INF:
            v=C[i-1,k]+dAB(i,k)
            if v<best: best=v; arg=1
        if k>0 and C[i,k-1]<INF:
            v=C[i,k-1]+dAB(i,k)
            if v<best: best=v; arg=2
        C[i,k]=best; P[i,k]=arg
i,k=na,nb; tris=[]
while i>0 or k>0:
    if P[i,k]==1: tris.append(('A',(i-1)%na,'A',i%na,'B',k%nb)); i-=1
    else: tris.append(('A',i%na,'B',(k-1)%nb,'B',k%nb)); k-=1
# assemble global mesh: skin verts from VO (compact), S verts
Fs=FO[ear]; us,inv=np.unique(Fs,return_inverse=True); Vs=VO[us]; Fs=inv.reshape(-1,3)
uS,invS=np.unique(FS,return_inverse=True); VSc=VS[uS]; FSc=invS.reshape(-1,3)+len(Vs)
pos={int(u):kk for kk,u in enumerate(us)}; posS={int(u):kk+len(Vs) for kk,u in enumerate(uS)}
gA=[pos[int(p)] for p in path]; gB=[posS[int(x)] for x in Lb]
strip=np.array([[ (gA if t[0]=='A' else gB)[t[1]], (gA if t[2]=='A' else gB)[t[3]], (gA if t[4]=='A' else gB)[t[5]] ] for t in tris])
V=np.r_[Vs,VSc]; F=np.r_[Fs,FSc,strip]
np.savez('ear_final.npz',V=V,F=F,nskin=len(Fs),nS=len(FSc),gA=np.array(gA),gB=np.array(gB),us=us)
print('skin',len(Fs),'S',len(FSc),'strip',len(strip),'mean strip width %.2f'%np.linalg.norm(A_-B_[j[0]*0+cKDTree(B_).query(A_)[1]],axis=1).mean())
