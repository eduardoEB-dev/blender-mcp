import numpy as np, sys
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter
SA,SZ,PUSH,ZUP,ZDN=[float(x) for x in sys.argv[1:6]]
C=np.array([234.3045,2.6945])
h=np.load('hat_cur.npz'); v=h['v']; f=h['f']; c=np.load('cuff_cur.npz'); cv=c['v']
def polar(p):
    q=p[:,:2]-C; return np.hypot(q[:,0],q[:,1]), np.degrees(np.arctan2(q[:,1],q[:,0])), p[:,2]
r,th,z=polar(v); cr,cth,cz=polar(cv)
DA,DZ=0.5,0.5; Z0=255; NA=720; NZ=int((320-Z0)/DZ)
def bins(t,zz): return ((t+180)/DA).astype(int)%NA, np.clip(((zz-Z0)/DZ).astype(int),0,NZ-1)
# cuff top per theta (1 deg) and cuff inner radius map
ia1=((cth+180)//1).astype(int)%360; ctop=np.full(360,-1e9); np.maximum.at(ctop,ia1,cz)
ia,iz=bins(cth,cz); CI=np.full((NA,NZ),np.inf); np.minimum.at(CI,(ia,iz),cr)
CI=minimum_filter(np.where(np.isfinite(CI),CI,1e9),size=(3,3),mode=('wrap','nearest')); CI[CI>1e8]=np.inf
has=ctop>0; hasx=maximum_filter(has.astype(float),size=9,mode='wrap')>0   # cuff angles +-4 deg
vt=ctop[((th+180)//1).astype(int)%360]; vin=hasx[((th+180)//1).astype(int)%360]
# outer wall verts: r within 1.5 of local max
ha,hz=bins(th,z); RM=np.full((NA,NZ),-1.0); np.maximum.at(RM,(ha,hz),r)
RM=maximum_filter(RM,size=(5,5),mode=('wrap','nearest'))
outer=(r>RM[ha,hz]-1.5)&(r>57)
def angd(a,b): return np.abs(((a-b+180)%360)-180)
slot=(np.minimum(angd(th,70),angd(th,-170))<4.5)&(z<289)
endz=(np.minimum(angd(th,-123.5),angd(th,22.5))<7)
zone=vin&outer&(z<np.where(vt>0,vt,0)+ZUP)&(z>258)&~slot
print('zone verts',zone.sum())
# smoothed r map from zone verts
S=np.zeros((NA,NZ)); N=np.zeros((NA,NZ)); np.add.at(S,(ha[zone],hz[zone]),r[zone]); np.add.at(N,(ha[zone],hz[zone]),1)
sa=SA/DA; sz=SZ/DZ
RS=gaussian_filter(S,(sa,sz),mode=('wrap','nearest'))/np.maximum(gaussian_filter(N,(sa,sz),mode=('wrap','nearest')),1e-9)
fa=(th+180)/DA-0.5; fz=(z-Z0)/DZ-0.5; a0=np.floor(fa).astype(int); z0=np.floor(fz).astype(int); ta=fa-a0; tz=fz-z0
def bil(G):
    A0=a0%NA; A1=(a0+1)%NA; Z0_=np.clip(z0,0,NZ-1); Z1=np.clip(z0+1,0,NZ-1)
    return G[A0,Z0_]*(1-ta)*(1-tz)+G[A1,Z0_]*ta*(1-tz)+G[A0,Z1]*(1-ta)*tz+G[A1,Z1]*ta*tz
rs=bil(RS)
ci=bil(np.where(np.isfinite(CI),CI,0)); ciok=(bil(np.isfinite(CI).astype(float))>0.99)
# push-out under cuff: target >= cuff inner + PUSH (only where cuff present at this theta,z)
under=ciok&(z<vt-0.2)&(ci-rs<2.0)
tgt=rs
# weights: feather top of zone, angular edge of zone
w=zone*np.clip((vt+ZUP-z)/2.0,0,1)*np.maximum(np.clip((z-(vt-ZDN))/1.5,0,1),endz*np.clip((z-262)/2,0,1))
w=w*np.clip((r-(RM[ha,hz]-1.5))/0.5,0,1)
dr=(tgt-r)*w; dr[~np.isfinite(dr)]=0
print('dr out max %.2f in max %.2f | p99 abs %.2f | pushed %d'%(dr.max(),dr.min(),np.percentile(np.abs(dr[w>0]),99),(under&(w>0)&(ci+PUSH>rs)).sum()))
q=v[:,:2]-C; u=q/np.hypot(q[:,0],q[:,1])[:,None]
v2=v.copy(); v2[:,0]+=u[:,0]*dr; v2[:,1]+=u[:,1]*dr
np.savez('hat_side3.npz',v=v2,f=f)
