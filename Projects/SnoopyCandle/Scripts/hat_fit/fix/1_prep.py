"""venv python, cwd = work folder with raw/, rm.npz (radius maps from c3): left ear tab outline -> tab.npz ; clean hat wall under the old key slots -> rm.npz is used by 2_fix"""
import sys,os; sys.path.insert(0,os.getcwd())
from sl import *
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
from skimage.measure import find_contours
g=ras(*load("EarL"),263.); d=(edt(g)-edt(~g))*R; d=gaussian_filter(d,1.5)
out={}
for n,l in(("tab",.25),("cham",1.05),("pocket",-.05)):
    c=max(find_contours(d,l),key=len)[:-1]; p=np.c_[X0+(c[:,1]+.5)*R,Y0+(c[:,0]+.5)*R]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[p,p[:1]],axis=0).T))]; N=200; q=np.linspace(0,s[-1],N,endpoint=False); pp=np.r_[p,p[:1]]; p=np.c_[np.interp(q,s,pp[:,0]),np.interp(q,s,pp[:,1])]
    a=(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)).sum()/2; p=p if a>0 else p[::-1]; out[n]=p; print(n,len(p),"area",round(abs(a),1),p.min(0).round(2),p.max(0).round(2))
np.savez("tab.npz",**out)
