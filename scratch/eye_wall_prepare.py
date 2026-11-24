import numpy as np
from scipy.interpolate import CubicSpline
s=np.load('scratch/EyeL_black_side_source.npz');w=s['w'];a=np.load('scratch/eye_side_adjustment.npz');z=np.load('scratch/eye_wall_loops.npz');n=s['n'];e1=a['e1'];e2=a['e2'];total=float(a['total']);fair=a['contour_fair'];curve=CubicSpline(np.linspace(0,total,len(fair)+1),np.vstack([fair,fair[:1]]),axis=0,bc_type='periodic')
front=z['front'];back=z['back'];param=a['tparam']
# Parametrize the fixed front seam by arc length in its original topological order.
p=param[front];step=np.angle(np.exp(2j*np.pi*np.diff(np.r_[p,p[0]])/total));
if np.median(step)<0:front=front[::-1]
start=np.argmin(param[front]);front=np.roll(front,-start);q=w[front]
from scipy.optimize import isotonic_regression
values=np.unwrap(param[front]/total*2*np.pi)*total/(2*np.pi)
print('front reversals',sum(np.diff(values)<0),'largest',np.min(np.diff(values)))
eps=1e-6;tfront=isotonic_regression(values-np.arange(len(values))*eps,increasing=True).x+np.arange(len(values))*eps
assert tfront[-1]-tfront[0]<total
qv=np.c_[q@e1,q@e2,q@n]
def cf(tt):return np.column_stack([np.interp(tt,tfront,qv[:,k],period=total) for k in range(3)])
order=np.argsort(param[back]);back=back[order];tb=param[back];plane=float(np.mean(w[back]@n));newbackuv=curve(tb);newback=newbackuv[:,0,None]*e1+newbackuv[:,1,None]*e2+(w[back]@n)[:,None]*n
N=256;tt=np.arange(N)*total/N;frontref=cf(tt);target=curve(tt);rows=[]
for level in np.linspace(0,1,14)[1:-1]:
 depth=frontref[:,2]+(plane-frontref[:,2])*level;blend=np.clip((depth-frontref[:,2])/1.2,0,1);blend=blend*blend*(3-2*blend);uv=frontref[:,:2]+(target-frontref[:,:2])*blend[:,None]
 rows.append(uv[:,0,None]*e1+uv[:,1,None]*e2+depth[:,None]*n)
np.savez('scratch/eye_wall_rebuild.npz',faces=z['faces'],front=front,back=back,tfront=tfront,tback=tb,total=total,rows=np.array(rows),newback=newback)
print('new wall rows',len(rows),'points',len(rows)*N,'back max move',np.linalg.norm(newback-w[back],axis=1).max())
