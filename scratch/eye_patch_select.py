import numpy as np,shapely
from shapely.geometry import MultiPoint,Polygon
from collections import Counter
s=np.load('scratch/eye_patch_PlushDog.npz');w=s['w'];f=s['f'];n=np.array([.25256,.91693,-.30897]);n/=np.linalg.norm(n);e1=np.cross([0,0,1],n);e1/=np.linalg.norm(e1);e2=np.cross(n,e1)
for side in ['L','R']:
 nn=n.copy();a=e1.copy();b=e2.copy()
 if side=='R':nn[0]*=-1;a[0]*=-1;b[0]*=-1
 eye=np.load('scratch/eye_contour_Eye'+side+'_black.npz')['w'];uv=np.c_[w@a,w@b];poly=MultiPoint(np.c_[eye@a,eye@b]).convex_hull.buffer(2)
 inside=shapely.contains_xy(poly,uv[:,0],uv[:,1])&(w[:,1]<-25)
 sel=np.where(np.all(inside[f],axis=1))[0];edges=np.vstack([f[sel][:,[0,1]],f[sel][:,[1,2]],f[sel][:,[2,0]]]);edges=np.sort(edges,axis=1);un,cnt=np.unique(edges,axis=0,return_counts=True);bd=un[cnt==1];count=Counter(bd.ravel());print(side,'faces',len(sel),'boundary',len(bd),'degrees',Counter(count.values()))
 np.savez('scratch/eye_patch_select_'+side+'.npz',sel=sel,boundary=bd,e1=a,e2=b,n=nn)
