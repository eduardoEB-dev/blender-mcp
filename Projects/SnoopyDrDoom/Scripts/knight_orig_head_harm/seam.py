import numpy as np, re, json, scipy.sparse as sp, collections
from scipy.sparse.csgraph import dijkstra, connected_components
from scipy.spatial import cKDTree
d=np.load('orig.npz'); V=d['V']; lt=d['loop_total']; vi=d['vi']
# fan-triangulate polys, keep face id
st=np.r_[0,np.cumsum(lt)[:-1]]
tri=[];fid=[]
for k in range(3,lt.max()+1):
    sel=np.where(lt==k)[0]
    if not len(sel): continue
    for j in range(1,k-1):
        tri.append(np.c_[vi[st[sel]],vi[st[sel]+j],vi[st[sel]+j+1]]); fid.append(sel)
F=np.vstack(tri); FID=np.concatenate(fid)
print('tris',len(F))
txt=open(r'D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Head.md').read()
rows=[tuple(map(float,m)) for m in re.findall(r'^\| \d+ \| ([-\d.]+) \| ([-\d.]+) \| ([-\d.]+) \|',txt,re.M)]
tr=cKDTree(V)
import json
seqi=json.load(open('order.json')); Pp=np.array(rows)[np.array(seqi)-1]
_,sn=tr.query(Pp); snapo=list(dict.fromkeys(sn.tolist()))
# edge graph with concave weighting
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; fidx=np.tile(np.arange(len(F)),3)
key=np.sort(E,1); oo=np.lexsort((key[:,1],key[:,0])); ks=key[oo]; fo=fidx[oo]
same=np.all(ks[1:]==ks[:-1],1); ea=ks[:-1][same]; f1=fo[:-1][same]; f2=fo[1:][same]
T=V[F]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; fc=T.mean(1)
ang=np.arccos(np.clip((fn[f1]*fn[f2]).sum(1),-1,1)); concave=((fc[f2]-fc[f1])*fn[f1]).sum(1)>0
cv=np.where(concave,np.clip(ang/np.radians(50),0,1),0)
Le=np.linalg.norm(V[ea[:,0]]-V[ea[:,1]],axis=1); w=Le*(1-0.85*cv)+1e-6
nv=len(V); G=sp.coo_matrix((w,(ea[:,0],ea[:,1])),shape=(nv,nv)).tocsr(); G=G.maximum(G.T)
path=[snapo[0]]
for a,b in zip(snapo,snapo[1:]+snapo[:1]):
    if a==b: continue
    _,pred=dijkstra(G,indices=a,return_predecessors=True,limit=20); seg=[b]
    while seg[-1]!=a: seg.append(pred[seg[-1]])
    path+=seg[::-1][1:]
path=path[:-1]
# remove back-and-forth spurs: ensure simple loop
c=collections.Counter(path); dup=[k for k,v in c.items() if v>1]
print('path verts',len(path),'dups',len(dup))
def simplify(p):
    while True:
        pos={}; hit=None
        for i,v in enumerate(p):
            if v in pos: hit=(pos[v],i); break
            pos[v]=i
        if hit is None: return p
        i,j=hit; n=len(p)
        inner=j-i; outer=n-inner
        p = p[:i]+p[j:] if inner<=outer else p[i:j]
path=simplify(path)
pl=sum(np.linalg.norm(V[path[i]]-V[path[(i+1)%len(path)]]) for i in range(len(path)))
# concavity stats along path
emap={tuple(e):i for i,e in enumerate(ea)}
ids=[emap[tuple(sorted((path[i],path[(i+1)%len(path)])))] for i in range(len(path))]
print('loop verts',len(path),'len',round(pl,1),'concave frac',np.mean(concave[ids]).round(2),'mean bend deg',np.degrees(ang[ids]).mean().round(1))
ed=set(tuple(sorted((path[i],path[(i+1)%len(path)]))) for i in range(len(path)))
blocked=np.array([tuple(e) in ed for e in ea])
A=sp.coo_matrix((np.ones((~blocked).sum()),(f1[~blocked],f2[~blocked])),shape=(len(F),len(F)))
nc,lab=connected_components(A,directed=False)
cnt=collections.Counter(lab); print('components',nc,cnt.most_common(4))
np.savez('seam.npz',path=np.array(path),lab=lab,F=F,FID=FID)
for nm,c in cnt.most_common(2):
    m=lab==nm; vv=np.unique(F[m]); print(nm,'faces',c,'bbox',V[vv].min(0).round(1),V[vv].max(0).round(1),'area',round(0.5*np.linalg.norm(np.cross(T[m,1]-T[m,0],T[m,2]-T[m,0]),axis=1).sum()))
