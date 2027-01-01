import numpy as np, sys
from scipy.spatial import cKDTree
exec(open('zip.py').read().split("D=np.load('clean_head.npz')")[0].split("TAU=-14.0")[0])
exec('def loops'+open('zip.py').read().split('def loops')[1].split("D=np.load")[0])
R=float(sys.argv[1])
F=np.load('final4.npz'); V,T=F['v'],F['t']; zl=np.load('zipline.npy')
dz,_=cKDTree(zl).query(V)
keep=~(dz[T]<R).any(1); T2=T[keep]
u=np.unique(T2); r=-np.ones(len(V),int); r[u]=np.arange(len(u)); V2=V[u]; T2=r[T2]
L=loops(T2); print('loops',[len(l) for l in L])
assert len(L)==2
# side: loop A = the one closer to front (lower S)
al=np.load('align.npz'); s_,R_,T_=al['s'],al['R'],al['T']
f=np.load('fields6.npz'); 
from scipy import ndimage as ndi
Sv=lambda v: ndi.map_coordinates(f['S'],(((s_*v@R_.T+T_)-f['o'])/float(f['h'])).T,order=1)
L=sorted(L,key=lambda l: Sv(V2[l]).mean()); a=np.array(L[0]); c=np.array(L[1])[::-1]
j0=np.argmin(np.linalg.norm(V2[c]-V2[a[0]],axis=1)); c=np.roll(c,-j0)
# arc-length param matching zipper
def arc(p): d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[p,p[:1]],axis=0),axis=1))]; return d[:-1]/d[-1]
ua,uc=arc(V2[a]),arc(V2[c])
# check direction: compare mid points
if np.linalg.norm(V2[c[len(c)//4]]-V2[a[len(a)//4]])>np.linalg.norm(V2[c[(3*len(c))//4]]-V2[a[len(a)//4]]): print('WARN dir')
na,nc=len(a),len(c); i=j=0; Z=[]
while i<na or j<nc:
    if i>=na: adv='c'
    elif j>=nc: adv='a'
    else: adv='a' if ua[(i+1)%na if i+1<na else 0]+(1 if i+1>=na else 0) < uc[(j+1)%nc]+(1 if j+1>=nc else 0) else 'c'
    ai,ai1=a[i%na],a[(i+1)%na]; cj,cj1=c[j%nc],c[(j+1)%nc]
    if adv=='a': Z.append([ai1,ai,cj]); i+=1
    else: Z.append([cj,cj1,ai]); j+=1
Z=np.array(Z); T3=np.r_[T2,Z]
E=np.r_[T3[:,[0,1]],T3[:,[1,2]],T3[:,[2,0]]]; k=E[:,0].astype(np.int64)*len(V2)+E[:,1]
print('dup directed',len(k)-len(np.unique(k)),'unmatched',(~np.isin(E[:,1].astype(np.int64)*len(V2)+E[:,0],k)).sum())
np.savez('strip0.npz',v=V2,t=T3,nz=len(Z))
