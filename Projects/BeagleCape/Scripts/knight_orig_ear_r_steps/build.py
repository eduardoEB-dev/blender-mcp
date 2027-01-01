# EarSolid mesh from fields: top T (lifted on visible lobe), root R, rim rounded at back. World coords.
import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import RegularGridInterpolator as RGI
from scipy.spatial import Delaunay
from matplotlib.path import Path
f=np.load('frame.npz'); c,n,a,b=f['c'],f['n'],f['a'],f['b']; A,B=np.load('grid.npy'); g=A[0]; hh=0.25
d=np.load('fields.npz'); R,T,Om=d['R'],d['T'],d['Om']; Z=np.load('Zvis.npy'); poly=np.load('poly.npy')
# lift on visible lobe: signed distance into Z (mm), kink 0.05 inside the flap side
dz_in=nd.distance_transform_edt(Z)*hh; dz_out=nd.distance_transform_edt(~Z)*hh
sd=np.where(Z,dz_in,-dz_out)
LIFT=1.0; lift=np.where(Z,LIFT,0.0)
# rim: distance to the back/top/bottom part of the boundary (not front margin beyond Z)
front=np.zeros(len(poly),bool)
zr=np.array([[g[np.where(Z[i])[0].max()],g[i]] for i in range(len(g)) if Z[i].any()])
from scipy.spatial import cKDTree
dfront,_=cKDTree(zr).query(poly); front=dfront<1.6
rimpts=poly[~front]
drim,_=cKDTree(rimpts).query(np.c_[A.ravel(),B.ravel()]); drim=drim.reshape(A.shape)
RR=2.5; w=np.sqrt(np.clip(1-(1-np.clip(drim/RR,0,1))**2,0,1))
th=np.maximum(T-R,0.0)
Tf=R+np.maximum(th*w,0.05)+lift
Tf=np.where(Z,np.maximum(Tf,T+lift),Tf)
Tp=d['Tp']; Tf=np.where(~np.isnan(Tp),np.maximum(Tf,Tp),Tf)
np.savez('final_fields.npz',Tf=Tf,R=R,w=w,lift=lift)
# triangulate Omega: boundary poly + interior grid 0.3
gp=np.arange(-23,23,0.3); GA,GB=np.meshgrid(gp,gp); P=np.c_[GA.ravel(),GB.ravel()]
inside=Path(poly).contains_points(P); dpb,_=cKDTree(poly).query(P); P=P[inside&(dpb>0.15)]
nb=len(poly); P2=np.r_[poly,P]
tri=Delaunay(P2).simplices; cen=P2[tri].mean(1); tri=tri[Path(poly).contains_points(cen)]
iT=RGI((g,g),Tf.T,bounds_error=False,fill_value=None); iR=RGI((g,g),R.T,bounds_error=False,fill_value=None)
ht=iT(P2); hr=iR(P2)
# boundary: top and bottom share verts where thin (rim), else wall
def W(p2,h): return c+p2[:,0:1]*a+p2[:,1:2]*b+h[:,None]*n
VT=W(P2,ht); VR=W(P2,hr)
nv=len(P2)
V=np.r_[VT,VR]
F=[tri[:,[0,1,2]], tri[:,[0,2,1]]+nv]
# orient: top normals should point +n
e=np.cross(VT[tri[:,1]]-VT[tri[:,0]],VT[tri[:,2]]-VT[tri[:,0]])@n
if np.mean(e)<0: F=[tri[:,[0,2,1]], tri[:,[0,1,2]]+nv]
# wall along boundary loop (poly order)
wall=[]
for i in range(nb):
    j=(i+1)%nb
    wall+= [[i,j+nv,j],[i,i+nv,j+nv]]
F=np.r_[F[0],F[1],np.array(wall)]
# fix wall orientation consistency later in blender (recalc normals)
np.savez('earsolid.npz',V=V,F=F)
print('verts',len(V),'faces',len(F),'thick min over interior %.3f'%(ht-hr).min(), 'rim pts',len(rimpts),'front pts',front.sum())
