import numpy as np
from scipy.optimize import least_squares
s=np.load('scratch/eye_side_adjustment.npz');p=s['contour_raw'];c=(p.min(0)+p.max(0))/2
r=np.ptp(p,axis=0)/2

def residual(k):
 cc=k[:2];a,b=np.exp(k[2:4]);t=k[4];R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]);q=(p-cc)@R;return np.sqrt((q[:,0]/a)**2+(q[:,1]/b)**2)-1
fit=least_squares(residual,np.r_[c,np.log(r),0.],loss='soft_l1',f_scale=.02).x
cc=fit[:2];a,b=np.exp(fit[2:4]);t=fit[4];R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]);q=(p-cc)@R;q/=np.sqrt((q[:,0]/a)**2+(q[:,1]/b)**2)[:,None];ellipse=q@R.T+cc
print('ellipse axes',a,b,'deviation',np.percentile(np.linalg.norm(ellipse-p,axis=1),[50,90,100]))
# World height along this shared backing contour locates the anatomical bottom.
source=np.load('scratch/EyeL_black_side_source.npz');plane=(source['w']@s['n']).max();world=p[:,0,None]*s['e1']+p[:,1,None]*s['e2']+plane*s['n'];z=world[:,2];weight=np.clip((z.min()+11-z)/5,0,1);weight=weight*weight*(3-2*weight)
final=s['contour_fair']+(ellipse-s['contour_fair'])*weight[:,None]
np.savez('scratch/eye_bottom_target.npz',curve=final,raw=p,ellipse=ellipse,weight=weight)
print('bottom max move from original',np.linalg.norm(final-p,axis=1).max(),'z cutoff',z.min()+11)
