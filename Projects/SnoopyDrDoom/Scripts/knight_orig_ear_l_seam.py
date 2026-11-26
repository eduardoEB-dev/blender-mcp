import numpy as np, json, scipy.sparse as sp
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
d=np.load('new/orig.npz'); V,F=d['V'],d['F']
cr=np.load('creases.npz'); V1,V2,CH=cr['V1'],cr['V2'],cr['CH']
P=json.load(open(r'G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_ear_l_picks.json'))
picks=np.array([p for p in P if not (abs(p[0]-180.96)<0.1)])
# loop pieces
conn=np.array([(178.72,4.36,110),(179.14,0.03,110),(180.38,-1.98,109),(183.88,-7.61,109),(184.95,-9.53,110),(185.66,-10.73,111)])
ch=CH[CH[:,2]>=112]
# top: picks ordered from cheek top over apex down to V1 side
top_order=[(182.15,-10.35,133)]+[tuple(p) for p in [(181.95,-10.07,133.43),(181.73,-9.84,133.99),(181.49,-9.54,134.53),(180.89,-8.77,135.93),(179.48,-8.96,136.43),(179.10,-11.29,134.73),(179.00,-11.77,134.39),(179.00,-12.94,133.37),(178.11,-14.76,131.24),(177.48,-14.99,130.35)]]
v1=V1[::-1][1:]
bot=np.array([(170.76,-4.36,95),(173.07,-6.23,94),(175.5,-7.0,93.7),(178.39,-5.35,94),(178.06,-2.02,95)])
v2=V2
loop=np.r_[ch,np.array(top_order),v1,bot,v2,conn]
# graph with concavity-favoring weights
E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; fid=np.r_[np.arange(len(F))]*1
fidx=np.r_[np.arange(len(F)),np.arange(len(F)),np.arange(len(F))]
T=V[F]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; fc=T.mean(1)
key=np.sort(E,1); order=np.lexsort((key[:,1],key[:,0])); ks=key[order]; fo=fidx[order]
same=np.all(ks[1:]==ks[:-1],1)
ea=ks[:-1][same]; f1=fo[:-1][same]; f2=fo[1:][same]
ang=np.arccos(np.clip((fn[f1]*fn[f2]).sum(1),-1,1))
concave=((fc[f2]-fc[f1])*fn[f1]).sum(1)>0
cv=np.where(concave,np.clip(ang/np.radians(50),0,1),0)
L=np.linalg.norm(V[ea[:,0]]-V[ea[:,1]],axis=1)
w=L*(1.0-0.85*cv)+1e-6
n=len(V); G=sp.coo_matrix((w,(ea[:,0],ea[:,1])),shape=(n,n)).tocsr(); G=G.maximum(G.T)
G2=sp.coo_matrix((L,(ea[:,0],ea[:,1])),shape=(n,n)).tocsr(); G2=G2.maximum(G2.T)
tree=cKDTree(V); _,snap=tree.query(loop)
# dedupe consecutive
s=[snap[0]]
for x in snap[1:]:
    if x!=s[-1]: s.append(x)
if s[-1]==s[0]: s=s[:-1]
path=[]
for a,b in zip(s,s[1:]+s[:1]):
    dist,pred=dijkstra(G2 if (V[a,2]>135.5 and V[b,2]>135.5) else G,indices=a,return_predecessors=True,limit=8)
    seg=[b]
    while seg[-1]!=a:
        seg.append(pred[seg[-1]]); assert seg[-1]>=0
    path+=seg[::-1][:-1]
path=np.array(path)
print('loop verts',len(path),'unique',len(set(path)))
np.save('seam_path.npy',path)
