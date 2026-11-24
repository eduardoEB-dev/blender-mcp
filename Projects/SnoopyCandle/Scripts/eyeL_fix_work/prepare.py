import numpy as np, ast
from pathlib import Path
from scipy.optimize import least_squares
W=Path('Projects/SnoopyCandle/Scripts/eyeL_fix_work');B=np.load(W/'basis.npy')
d=np.load(W/'EyeL_black.npz');p=d['v']@B;f=d['f'];ctr=(p[:,:2].min(0)+p[:,:2].max(0))/2
# The flat back follows the original outer ring, independently of the raised lid.
from scipy.spatial import ConvexHull
q=p[ConvexHull(p[:,:2]).vertices,:2]
a0=np.arctan2(q[:,1]-ctr[1],q[:,0]-ctr[0]);order=np.argsort(a0);a0=a0[order];rr=np.linalg.norm(q[order]-ctr,axis=1)
a=np.linspace(-np.pi,np.pi,1500,endpoint=False);r=np.interp(a,np.r_[a0[-1]-2*np.pi,a0,a0[0]+2*np.pi],np.r_[rr[-1],rr,rr[0]])
def design(a):return np.column_stack([np.ones_like(a)]+[fun(k*a) for k in range(1,13) for fun in (np.cos,np.sin)])
c=np.linalg.lstsq(design(a),r,rcond=None)[0]
print('outline residual',np.percentile(np.abs(design(a)@c-r),[50,95,100]),'center',ctr)
# Lid end: remove raised material outside the outer ring's inner 0.28 mm band.
coords=[ast.literal_eval(x) for x in Path('Projects/SnoopyCandle/Parts/Eyes.md').read_text().splitlines() if x.startswith('[[')]
end=np.array(coords[1])@B;ac=np.arctan2(*(end[:,:2].mean(0)-ctr)[::-1]);print('end angle',ac)
angles=np.linspace(ac-.17,ac+.17,101);rad=design(angles)@c
inner=ctr+(rad-.28)[:,None]*np.c_[np.cos(angles),np.sin(angles)]
outer=ctr+(rad+5)[:,None]*np.c_[np.cos(angles),np.sin(angles)]
loop=np.vstack([inner,outer[::-1]])
# body cap fitted from clean surrounding head surface
h=np.load(W/'PlushDog.npz');hp=h['v']@B; hf=h['f'];tri=hp[hf];norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-20)
front=np.zeros(len(hp),bool);front[np.unique(hf[norm[:,2]>.35])]=True
bc=np.array(coords[2])@B;uvc=np.array([215.8,227.5]);delta=hp[:,:2]-uvc;dist=np.linalg.norm(delta,axis=1)
ang=np.arctan2(hp[:,1]-ctr[1],hp[:,0]-ctr[0]);rho=np.linalg.norm(hp[:,:2]-ctr,axis=1);outside=rho>design(ang)@c+.35
fit=front&outside&(dist>3.5)&(dist<10)&(hp[:,2]>62)
x,y=delta.T
A=np.c_[np.ones(len(x)),x,y,x*x,x*y,y*y]
coef=least_squares(lambda z:A[fit]@z-hp[fit,2],np.linalg.lstsq(A[fit],hp[fit,2],rcond=None)[0],loss='soft_l1',f_scale=.12).x
pred=A@coef
zone=outside&(((x/3.5)**2+(y/3.0)**2)<1)&(hp[:,2]>pred)
new=hp.copy();blend=np.clip((1-np.sqrt((x/3.5)**2+(y/3.0)**2))/.35,0,1);blend=blend*blend*(3-2*blend)
new[zone,2]-=(hp[zone,2]-pred[zone])*blend[zone]
print('fit samples',fit.sum(),'fit error',np.percentile(np.abs(pred[fit]-hp[fit,2]),[50,95]),'body moved',zone.sum(),'max',np.max(hp[:,2]-new[:,2]))
np.savez(W/'fix.npz',B=B,loop=loop,body=new@B.T,body_ids=np.where(zone)[0],ctr=ctr,c=c,coef=coef,uvc=uvc)
