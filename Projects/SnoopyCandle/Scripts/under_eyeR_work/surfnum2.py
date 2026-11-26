import pickle; from lib2 import *
from scipy.spatial import cKDTree
D,V0,PL=load_head(apply_move=False); _,V,_=load_head(); c0,ax,b1,b2,R=frame(); P=pickle.load(open(SD+'patch_f.pkl','rb'))
Zs=set(P['Z'].tolist()); V2=np.vstack([V,P['EBV'],P['NP']])
def tl(PLx):
    T=[]
    for f in PLx:
        for j in range(1,len(f)-1): T.append((int(f[0]),int(f[j]),int(f[j+1])))
    return np.array(T)
near=np.linalg.norm(V-c0,axis=1)<25
loc=[i for i,f in enumerate(PL) if near[f].all()]
Tbase=tl([PL[i] for i in loc]); Trep=np.vstack([tl([PL[i] for i in loc if i not in Zs]),P['T']])
def dihed(Vx,T):
    n=np.cross(Vx[T[:,1]]-Vx[T[:,0]],Vx[T[:,2]]-Vx[T[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-15)[:,None]
    E=edges_of(T,range(len(T))); mx=np.zeros(len(T))
    for e,fs in E.items():
        if len(fs)==2:
            a=np.degrees(np.arccos(np.clip(n[fs[0]]@n[fs[1]],-1,1))); mx[fs[0]]=max(mx[fs[0]],a); mx[fs[1]]=max(mx[fs[1]],a)
    return mx
def region(Vx,T):
    th,rho,h,_=polar(Vx[T].mean(1),c0,ax,b1,b2,R); return th,rho
for tag,Vx,T in (('checkpoint',V0,Tbase),('repair',V2,Trep)):
    mx=dihed(Vx,T); th,rho=region(Vx,T); s=(th>-158)&(th<-55)
    for lab,m in (('rim band rho<0.6',s&(rho<0.6)&(rho>-0.3)),('strip rho 0.6-3.5',s&(rho>=0.6)&(rho<3.5)),('ref band rho 3.5-6.5',s&(rho>=3.5)&(rho<6.5))):
        print('%-10s %-22s tris %4d dihedral p50 %5.1f p95 %5.1f max %5.1f'%(tag,lab,m.sum(),*np.percentile(mx[m],[50,95,100])))
