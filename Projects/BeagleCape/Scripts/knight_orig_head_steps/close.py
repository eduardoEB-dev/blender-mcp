import numpy as np, json, sys, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra, connected_components
from scipy.spatial import cKDTree
S=sys.argv[1]; d=np.load(S+'/orig.npz'); V,F=d['v'],d['t']; path=np.load(S+'/hseam.npy')
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; fidx=np.tile(np.arange(len(F)),3)
key=np.sort(E,1); o=np.lexsort((key[:,1],key[:,0])); ks=key[o]; fo=fidx[o]
same=np.all(ks[1:]==ks[:-1],1); ea=ks[:-1][same]; f1=fo[:-1][same]; f2=fo[1:][same]
T=V[F]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; fc=T.mean(1)
ang=np.arccos(np.clip((fn[f1]*fn[f2]).sum(1),-1,1)); concave=((fc[f2]-fc[f1])*fn[f1]).sum(1)>0
cv=np.where(concave,np.clip(ang/np.radians(40),0,1),0)
L=np.linalg.norm(V[ea[:,0]]-V[ea[:,1]],axis=1); w=L*(1-0.95*cv)**2+1e-6
bad=np.isin(ea,path[3:-3]).any(1); w[bad]=1e9
n=len(V); G=sp.coo_matrix((w,(ea[:,0],ea[:,1])),shape=(n,n)).tocsr(); G=G.maximum(G.T)
a,b=path[-1],path[0]
dist,pred=dijkstra(G,indices=a,return_predecessors=True)
seg=[b]
while seg[-1]!=a: seg.append(pred[seg[-1]])
seg=seg[::-1]; print('closing len pts',len(seg),'cost',dist[b].round(1),'geo len',np.linalg.norm(np.diff(V[seg],axis=0),axis=1).sum().round(1))
for i in range(0,len(seg),max(1,len(seg)//30)): print(V[seg[i]].round(1))
loop=np.r_[path,seg[1:-1]]; np.save(S+'/hloop.npy',loop)
ed=set(map(tuple,np.sort(np.c_[loop,np.roll(loop,-1)],1)))
ok=np.array([tuple(e) not in ed for e in ea])
nc,lab=connected_components(sp.coo_matrix((np.ones(ok.sum()),(f1[ok],f2[ok])),shape=(len(F),)*2),directed=False)
tr=cKDTree(fc)
for k,s in {'muzzle':(232,-20,118),'red':tuple(json.load(open(S+'/picks1.json'))[12])}.items():
    f=tr.query(s)[1]; print(k,lab[f],(lab==lab[f]).sum())
np.save(S+'/flab.npy',lab)
