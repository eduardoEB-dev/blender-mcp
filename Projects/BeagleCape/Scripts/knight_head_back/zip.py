import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
f=np.load('fields6.npz'); Sf,o,h=f['S'],f['o'],float(f['h'])
al=np.load('align.npz'); s_,R_,T_=al['s'],al['R'],al['T']
Sv=lambda v: ndi.map_coordinates(Sf,(((s_*v@R_.T+T_)-o)/h).T,order=1)
TAU=-14.0
def isocut(v,t,s,keep_greater):
    s=s-TAU; s[np.abs(s)<1e-7]=1e-7
    if not keep_greater: s=-s
    pos=s>0; npos=pos[t].sum(1)
    out=[t[npos==3]]; nv=[v]; emap={}; cnt=[len(v)]
    def ev(a,b):
        k=(min(a,b),max(a,b))
        if k not in emap:
            w=s[a]/(s[a]-s[b]); nv.append((v[a]+(v[b]-v[a])*w)[None]); emap[k]=cnt[0]; cnt[0]+=1
        return emap[k]
    for tri in t[(npos==1)|(npos==2)]:
        p=pos[tri]
        # rotate so pattern starts consistent
        for r in range(3):
            a,b,c=np.roll(tri,-r); pa,pb,pc=np.roll(p,-r)
            if npos_:=None: pass
            if (pa and not pb and not pc) or (pa and pb and not pc): break
        if pa and not pb and not pc:
            out.append(np.array([[a,ev(a,b),ev(a,c)]]))
        else: # pa,pb in ; c out
            x,y=ev(b,c),ev(a,c)
            out.append(np.array([[a,b,x],[a,x,y]]))
    V=np.concatenate(nv); Tt=np.concatenate(out)
    used=np.unique(Tt); remap=-np.ones(len(V),int); remap[used]=np.arange(len(used))
    return V[used],remap[Tt]
def loops(t):
    he={}
    E=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]
    key=set(map(tuple,E))
    bnd=[(a,b) for a,b in E if (b,a) not in key]
    nxt={a:b for a,b in bnd}
    L=[];seen=set()
    for a in nxt:
        if a in seen: continue
        lp=[a]; seen.add(a); x=nxt[a]
        while x!=a: lp.append(x); seen.add(x); x=nxt[x]
        L.append(lp)
    return L
D=np.load('clean_head.npz'); M=np.load('M6.npz')
# drop M stray blob: keep largest component
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def largest(v,t):
    n=len(v); A=coo_matrix((np.ones(len(t)*3),(np.r_[t[:,0],t[:,1],t[:,2]],np.r_[t[:,1],t[:,2],t[:,0]])),shape=(n,n))
    _,lab=connected_components(A,directed=False); big=np.bincount(lab[t[:,0]]).argmax()
    tt=t[lab[t[:,0]]==big]; u=np.unique(tt); r=-np.ones(n,int); r[u]=np.arange(len(u)); return v[u],r[tt]
Mv,Mt=largest(M['v'],M['t'])
Av,At=isocut(D['v'],D['t'],Sv(D['v']),False)
Bv,Bt=isocut(Mv,Mt,Sv(Mv),True)
LA=loops(At); LB=loops(Bt)
print('A loops',[len(l) for l in LA],'B loops',[len(l) for l in LB])
np.savez('zip_parts.npz',Av=Av,At=At,Bv=Bv,Bt=Bt)
import pickle; pickle.dump((LA,LB),open('zip_loops.pkl','wb'))
