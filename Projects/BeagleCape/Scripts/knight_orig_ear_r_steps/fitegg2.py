import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
v4=np.load('v4ear.npz'); P4,F4=v4['V'],v4['F']
E=np.load('ear_fixed_r3.npz'); VE,FE,ns=E['V'],E['F'],int(E['nskin'])
f=np.load('frame.npz'); c,a,b,n=f['c'],f['a'],f['b'],f['n']
fn=np.cross(VE[FE[:ns,1]]-VE[FE[:ns,0]],VE[FE[:ns,2]]-VE[FE[:ns,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
T=VE[np.unique(FE[:ns][(fn@n)>-0.2])]
# V4 basis: out=+x, front=-y, up=+z  -> knight: n, a, b
M0=np.c_[n,a,b] @ np.array([[1,0,0],[0,-1,0],[0,0,1.]])   # maps V4 xyz to knight
m4=P4.mean(0); mk=VE.mean(0)
def xf(p):
    Q=(P4-m4)@M0.T*np.exp(p[6])
    return R.from_rotvec(p[:3]).apply(Q)+mk+p[3:6]
def res(p):
    d,_=cKDTree(xf(p)).query(T); return d
p0=np.zeros(7); p0[6]=np.log(0.5)
r=least_squares(res,p0,loss='soft_l1',f_scale=0.5,max_nfev=80)
X=xf(r.x); d=res(r.x)
print('fit median %.2f p90 %.2f max %.2f scale %.3f rot deg %.1f'%(np.median(d),np.percentile(d,90),d.max(),np.exp(r.x[6]),np.degrees(np.linalg.norm(r.x[:3]))))
print('extents',X.min(0).round(1),X.max(0).round(1))
np.savez('egg_u.npz',V=X,F=F4)
