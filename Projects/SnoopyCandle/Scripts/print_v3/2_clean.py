"""red/*.npz -> ok/*.npz : every edge used by exactly 2 triangles (drops zero-thickness triangle pairs, splits doubled diagonals). cwd = work folder"""
import numpy as np,glob,os,json
os.makedirs("ok",exist_ok=True); rep={}
def edges(t):
    d=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); u,inv,n=np.unique(np.sort(d,1),axis=0,return_inverse=True,return_counts=True); return d,u,inv.ravel(),n
def drop_pairs(t):
    k=np.sort(t,1); u,inv,n=np.unique(k,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel()
    if (n<2).all(): return t
    par=np.array([1 if ((a<b)+(b<c)+(c<a))==2 else -1 for a,b,c in t[n[inv]>1]]); ix=np.where(n[inv]>1)[0]; kill=[]
    g={}
    for i,p in zip(ix,par): g.setdefault(inv[i],{1:[],-1:[]})[p].append(i)
    for q in g.values():
        m=min(len(q[1]),len(q[-1])); kill+=q[1][:m]+q[-1][:m]
    return np.delete(t,kill,0)
for f in sorted(glob.glob("red/*.npz")):
    k=os.path.basename(f)[:-4]; z=np.load(f); ctr=z["ctr"]; v=list(map(tuple,(z["v"]-ctr))); t=z["t"].copy(); log=[]
    for it in range(12):
        t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,2]!=t[:,0])]; t=drop_pairs(t); d,u,inv,n=edges(t); log.append((int((n==1).sum()),int((n==3).sum()),int((n>3).sum())))
        bad=np.where(n>3)[0]
        if not len(bad): break
        V=np.array(v); used=set(); add=[]; rm=[]
        for e in bad:
            a,b=u[e]; T=np.where(inv==e)[0]%len(t); 
            if len(set(T))!=len(T) or any(x in used for x in T): continue
            nn=[]; 
            for x in T: p=V[t[x]]; c=np.cross(p[1]-p[0],p[2]-p[0]); nn.append(c/max(np.linalg.norm(c),1e-15))
            fw=[any(t[x][j]==a and t[x][(j+1)%3]==b for j in range(3)) for x in T]; F=[i for i in range(len(T)) if fw[i]]; B=[i for i in range(len(T)) if not fw[i]]
            if not F or not B: continue
            i,j=max(((i,j) for i in F for j in B),key=lambda p:nn[p[0]]@nn[p[1]]); m=len(v); v.append(tuple(np.float32((V[a]+V[b])/2+0.0*nn[i]).astype(float)))
            for x in (T[i],T[j]):
                c=[w for w in t[x] if w not in(a,b)][0]; o=[a,b] if any(t[x][q]==a and t[x][(q+1)%3]==b for q in range(3)) else [b,a]; add+=[(o[0],m,c),(m,o[1],c)]; rm.append(x); used.add(x)
        t=np.concatenate([np.delete(t,rm,0),np.array(add,int).reshape(-1,3)])
    V=np.array(v); un=np.unique(t); mp=np.full(len(V),-1); mp[un]=np.arange(len(un)); V=V[un]; t=mp[t]; d,u,inv,n=edges(t)
    dd=np.sort(d,1); sg=np.where(d[:,0]<d[:,1],1,-1); bal=np.bincount(inv,sg); w=np.unique(V.astype(np.float32),axis=0)
    vol=float(np.einsum('ij,ij->i',V[t[:,0]],np.cross(V[t[:,1]],V[t[:,2]])).sum()/6)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    nc,lab=connected_components(coo_matrix((np.ones(len(u)),(u[:,0],u[:,1])),shape=(len(V),len(V))),directed=False)
    rep[k]=dict(tris=len(t),nonman=int((n!=2).sum()),unbalanced=int((bal!=0).sum()),shells=int(nc),twin_verts=len(V)-len(w),vol=round(vol,1)); print(k,rep[k],"passes",log[:4],flush=True); np.savez("ok/"+k+".npz",v=V+ctr,t=t)
json.dump(rep,open("ok/report.json","w"),indent=1)
