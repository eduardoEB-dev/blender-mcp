import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from source import *
from collections import Counter
a=np.load(root/'scratch/shells.npz')
j=np.load(root/'scratch/joint.npz')
v=a['v']; c=a['c']; axes=a['axes']; axis=axes[2]
def tree(v,f):
    u,ix=np.unique(f,return_inverse=True)
    return BVHTree.FromPolygons(v[u].tolist(),ix.reshape(-1,3).tolist(),all_triangles=True)
local=a['head'][np.any(np.linalg.norm(v[a['head']]-c,axis=2)<24,axis=1)]
hf=np.vstack((local,j['hc']))
ef=np.vstack((a['ear'],j['ec']))
h=tree(j['hv'],hf)
detail={}
for d in (0,.001,.005,.01,.02,.05,2.45,2.5,2.6,2.7,2.9,3):
    e=tree(j['ev']-axis*d,ef)
    pairs=e.overlap(h)
    ct=Counter(('ear cap' if i>=len(a['ear']) else 'ear skin')+' / '+('head cap' if b>=len(local) else 'head skin') for i,b in pairs)
    info=dict(pairs=len(pairs),classification=dict(ct))
    if d>0 and pairs:
        info['head_triangle_centers_mm']=[j['hv'][hf[b]].mean(0).tolist() for i,b in pairs]
    detail[str(d)]=info
for k,shell,cap in [('ear',a['ear'],j['ec']),('head',local,j['hc'])]:
    xyz=j['ev' if k=='ear' else 'hv']
    p=tree(xyz,cap).overlap(tree(xyz,shell))
    detail[k+'_cap_skin_nonshared']=[
        dict(cap=cap[i].tolist(),skin=shell[b].tolist(),cap_local=((xyz[cap[i]]-c)@axes.T).tolist(),
        skin_local=((xyz[shell[b]]-c)@axes.T).tolist())
        for i,b in p if not set(cap[i]).intersection(shell[b])]
(root/'logs/collision_detail.json').write_text(json.dumps(detail,indent=2))
print({k:x for k,x in detail.items() if 'nonshared' not in k})

