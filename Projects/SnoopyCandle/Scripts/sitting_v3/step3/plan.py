# foot back plane + the thin-fin cutter between the two foot sockets
import numpy as np
from scipy.interpolate import griddata
from scipy.spatial import cKDTree
from skimage.measure import find_contours
r={k:np.load(f'V6_Foot{k}_raw.npz') for k in 'LR'}; GAP=.15; out={}
def grow(P,nt,nf,g):
    A=P.reshape(nt,nf,3); du=np.roll(A,-1,1)-np.roll(A,1,1); dv=np.gradient(A,axis=0); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=2)[...,None]+1e-12
    if ((A-A.mean((0,1)))*N).sum()<0: N=-N
    return (A+g*N).reshape(-1,3)
C={k:grow(v['P'],int(v['nt']),int(v['nf']),GAP) for k,v in r.items()}
CX=462.7; s=C['L']; s=s[(s[:,0]>r['L']['O'][0]+15)]; y=np.arange(-130,-40,.25); z=np.arange(30,125,.25); Yg,Zg=np.meshgrid(y,z,indexing='ij'); X=griddata(s[:,1:],s[:,0],(Yg,Zg),'linear'); half=CX-X; half=np.where(np.isfinite(half),half,99)
print('narrowest half wall between sockets',np.nanmin(half).round(2)); con=max(find_contours(half,.85),key=len); con=np.c_[y[0]+con[:-1,0]*.25,z[0]+con[:-1,1]*.25][::3]; print('fin cut y',con[:,0].min(),con[:,0].max(),'z',con[:,1].min(),con[:,1].max())
np.savez('cut.npz',L=C['L'],R=C['R'],fin=con)
