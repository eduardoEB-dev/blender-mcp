import numpy as np,pickle,json,matplotlib
from scipy import ndimage as ni
matplotlib.use('Agg');import matplotlib.pyplot as plt
from skimage.measure import marching_cubes
from skimage.segmentation import watershed
res=.25;x0,y0,z0=-50,-4,26;O=np.array([x0,y0,z0])
G=np.load('g6.npy')
D=pickle.load(open('cols6.pkl','rb'));c,R,cu,cv,r=[D[k] for k in('c','R','cu','cv','r')]
I=np.indices(G.shape,dtype=np.float32)
X=(I[0]+.5)*res+x0-c[0];Y=(I[1]+.5)*res+y0-c[1];Z=(I[2]+.5)*res+z0-c[2];del I
U=X*R[0,0]+Y*R[0,1]+Z*R[0,2];Vv=X*R[1,0]+Y*R[1,1]+Z*R[1,2];H=X*R[2,0]+Y*R[2,1]+Z*R[2,2]
# tube rings: h, cu, cv, r
rings=np.array([[0,cu,cv,r],[-5,-6.2,-4.6,7.9],[-10,-6.2,-6.0,7.6],[-14,-6.3,-7.0,7.6],[-18,-6.4,-7.5,8.6]])
o=np.argsort(rings[:,0]);hs=rings[o,0]
cx=np.interp(H,hs,rings[o,1]);cy=np.interp(H,hs,rings[o,2]);rr=np.interp(H,hs,rings[o,3])
dT=np.sqrt((U-cx)**2+(Vv-cy)**2)-rr
inz=(H<0)&(H>-18)
dist=ni.distance_transform_edt(G)*res
seed=tuple(((np.array([-29,21,58.])-O)/res).astype(int))
l,nn=ni.label(dist>2.5);cA=l==l[seed]
dA=ni.distance_transform_edt(~cA)*res
mk=np.zeros(G.shape,np.int32)
mk[cA]=1;mk[G&(dA>5.5)]=2
# tube: arm inside, everything else in the band is body
mk[G&inz&(dT<-1.0)]=1
mk[G&inz&(dT>0.6)]=2
mk[G&(H>=0)]=2
# fist: split on neck plane
c2=np.array([-27.18,8.85,39.58]);n2=np.array([.98728,-.09022,.1309]);n2/=np.linalg.norm(n2)
W=(X+c[0]-c2[0])*n2[0]+(Y+c[1]-c2[1])*n2[1]+(Z+c[2]-c2[2])*n2[2]
Xw=X+c[0];Yw=Y+c[1];Zw=Z+c[2]
box=(Xw>-46)&(Xw<-20)&(Yw>1)&(Yw<21)&(Zw>29)&(Zw<50)
mk[G&box&(W<-.4)]=1
mk[G&box&(W>.4)]=2
Lab=watershed(-dist,mk,mask=G)
Arm=Lab==1;Body=(Lab==2)|(G&~Arm)
w=np.where(Arm);print('arm vol',Arm.sum()*res**3,(np.array([a.min() for a in w])*res+O).round(1),(np.array([a.max() for a in w])*res+O).round(1))
dArm=ni.distance_transform_edt(~Arm)*res;dBody=ni.distance_transform_edt(~Body)*res
f=(dBody-dArm).astype(np.float32)
f=ni.gaussian_filter(f,.7)
f=np.minimum(f,(-1.0-H)*2)          # flat top under the seam prism
f[0]=f[-1]=-1;f[:,0]=f[:,-1]=-1;f[:,:,0]=f[:,:,-1]=-1
# keep only comp with arm
v,fa,_,_=marching_cubes(f,0.0);v=(v+.5)*res+O
print(v.shape,fa.shape,v.min(0).round(1),v.max(0).round(1))
np.savez('cut.npz',V=v,F=fa)
fig,ax=plt.subplots(2,4,figsize=(24,12))
for a,y in zip(ax.flat,(8,12,14,16,18,20,23,26)):
    j=int((y-y0)/res);a.imshow((G[:,j,:]*1.+Arm[:,j,:]*1.).T,origin='lower',extent=[x0,-8,z0,80],cmap='viridis');a.contour(f[:,j,:].T,[0],colors='r',linewidths=.5,extent=[x0,-8,z0,80]);a.set_title(f'y={y}');a.grid(alpha=.3)
plt.tight_layout();plt.savefig('part3.png',dpi=55)
