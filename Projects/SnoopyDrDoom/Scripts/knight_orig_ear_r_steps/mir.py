import numpy as np, json
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
x=np.load(r'D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_band_sym.npy')
m0=np.array([.966,-.259,0]); p0=np.array([1.7,4.8,87])
def T(p):
    p=p-[200,0,0]; Q=p-2*((p-p0)@m0)[:,None]*m0
    return R.from_rotvec(x[:3]).apply(Q-p0)+p0+x[3:]+[200,0,0]
o=np.load('orig.npz'); V,F=o['V'],o['F']; e=np.load('earl.npz'); EL=e['V']
P=np.array(json.load(open('picks.json')))+[85,0,0]
t=cKDTree(V); d,i=t.query(P); print('picks->Original dist max %.3f mean %.3f'%(d.max(),d.mean()))
ER=T(EL); d2,_=t.query(ER); print('mirrored ear L -> Original surface: median %.2f p90 %.2f max %.2f'%(np.median(d2),np.percentile(d2,90),d2.max()))
print('mirrored earL bbox',ER.min(0).round(1),ER.max(0).round(1))
print('picks bbox',P.min(0).round(1),P.max(0).round(1))
te=cKDTree(ER); d3,_=te.query(P); print('picks -> mirrored earL dist: median %.2f max %.2f'%(np.median(d3),d3.max()))
np.save('picksO.npy',V[i]); np.save('earR_guess.npy',ER)
