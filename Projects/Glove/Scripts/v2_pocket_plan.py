import numpy as np,json,struct,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ni
from scipy.sparse import lil_matrix,csr_matrix
from scipy.sparse.linalg import spsolve
from shapely.geometry import Polygon,Point
from shapely import affinity,contains_xy
S="C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6a01ea2b-0d28-4725-b87c-ff69bb2d39d8/scratchpad/"
def stl(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[80:84])[0]
    a=np.frombuffer(b,dtype=np.dtype([('n','<3f4'),('v','<9f4'),('c','<u2')]),count=n,offset=84); return a['v'].reshape(-1,3).astype(float)
B=stl('STL/EmblemBlack.stl'); G=stl('STL/EmblemGold.stl')
print('black',B.min(0),B.max(0)); print('gold',G.min(0),G.max(0))
d=np.load(S+'hm.npz'); Y,xs,zs=d['Y'],d['xs'],d['zs']; h=.1; f=np.load(S+'fit.npz'); D=f['D'];sl=f['sl']
# emblem outline in STL coords, from json
J=json.load(open('Scripts/emblem.json'))
O=np.array(J['outline'][0]); ctr=(B.min(0)+B.max(0))/2
O=np.c_[O[:,0]-16.5,19-O[:,1]]; E0=Polygon(O).buffer(0)
print('json bbox',E0.bounds,'stl bbox xy',B[:,:2].min(0),B[:,:2].max(0))
C=(1.3,36.1)
c=(1.9,36); rim=[]
for a in np.radians(np.arange(0,360,2)):
    r=np.arange(5,30,.05); px=c[0]+r*np.cos(a); pz=c[1]+r*np.sin(a); q=[(pz-zs[0])/h,(px-xs[0])/h]
    dd=ni.map_coordinates(D,q,order=1); ss=ni.map_coordinates(sl,q,order=1); i0=np.argmax(dd>.15); i1=i0+np.argmax(ss[i0+4:]<.35)+4; rim.append((px[i1],pz[i1]))
R=Polygon(rim).buffer(0)
CUT=affinity.translate(E0,*C).buffer(.15,join_style=1,quad_segs=4)
MASK=R.buffer(1.5).buffer(-.7).union(CUT.buffer(.8)).buffer(.3).buffer(-.3)
print('mask',MASK.bounds,MASK.area, MASK.geom_type)
# harmonic fill on .4 grid
g=.3; gx=np.arange(MASK.bounds[0]-2,MASK.bounds[2]+2,g); gz=np.arange(MASK.bounds[1]-2,MASK.bounds[3]+2,g)
X,Z=np.meshgrid(gx,gz); M=contains_xy(MASK,X,Z)
V=ni.map_coordinates(ni.gaussian_filter(np.nan_to_num(Y,nan=10),4),[(Z-zs[0])/h,(X-xs[0])/h],order=1)+.3
idx=-np.ones(M.shape,int); idx[M]=np.arange(M.sum()); N=M.sum()
A=lil_matrix((N,N)); b=np.zeros(N)
for (j,i),k in zip(zip(*np.where(M)),idx[M]):
    A[k,k]=4
    for dj,di in((1,0),(-1,0),(0,1),(0,-1)):
        o=idx[j+dj,i+di]
        if o>=0: A[k,o]=-1
        else: b[k]+=V[j+dj,i+di]
H=V.copy(); H[M]=spsolve(csr_matrix(A),b)
H=ni.gaussian_filter(H,.0) 
# final surface along cut edge + 0.35
ring=CUT.buffer(.35).exterior; pts=np.array([ring.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,240,endpoint=False)])
ys=ni.map_coordinates(np.nan_to_num(Y,nan=10),[(pts[:,1]-zs[0])/h,(pts[:,0]-xs[0])/h],order=1)
hs=ni.map_coordinates(H,[(pts[:,1]-gz[0])/g,(pts[:,0]-gx[0])/g],order=1)
s=np.minimum(ys,hs)
Pm=np.c_[pts,np.ones(len(pts))]; co=np.linalg.lstsq(Pm,s,rcond=None)[0]; r=s-Pm@co
print('rim plane y=%.4f x %+.4f z %+.3f'%tuple(co),'tilt x deg',np.degrees(np.arctan(co[0])),'z deg',np.degrees(np.arctan(co[1])),'resid std %.2f min %.2f max %.2f'%(r.std(),r.min(),r.max()))
Pl=co[0]*X+co[1]*Z+co[2]; H[M]=np.maximum(H[M],Pl[M]-.2)
np.savez(S+'plan.npz',gx=gx,gz=gz,H=H,M=M,co=co,cut=np.array(CUT.exterior.coords),C=np.array(C))
print('cut pts',len(CUT.exterior.coords))
fig,ax=plt.subplots(1,2,figsize=(13,6.5))
ax[0].scatter(pts[:,0],pts[:,1],c=r,cmap='coolwarm',vmin=-.8,vmax=.8);ax[0].set_aspect(1);ax[0].plot(*MASK.exterior.xy,'k');ax[0].set_title('rim minus plane (+ = behind)')
ax[1].plot(s,label='s');ax[1].plot(Pm@co);plt.savefig(S+'plan.png',dpi=60)
