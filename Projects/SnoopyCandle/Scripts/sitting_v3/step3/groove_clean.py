"""Fill the GLB's uneven sole grooves and recut them on the same centre lines: even width/depth. in foot_s.npz -> j/foot_s.npz, j/groove.npy"""
import numpy as np
from scipy.interpolate import griddata,RegularGridInterpolator
from scipy.ndimage import grey_closing,gaussian_filter,label
from scipy.spatial import cKDTree
WID,DEP,FILL=2.2,2.0,3.4
q=np.load('foot_s.npz'); P=q['S'][...,None]*q['D']*288; sh=P.shape; th=np.repeat((np.arange(sh[0])+.5)*180/sh[0],sh[1]); P=P.reshape(-1,3); A=P[th<80]; H=.2
x=np.arange(-46,46,H); z=np.arange(-46,52,H); X,Z=np.meshgrid(x,z,indexing='ij'); Y=griddata(A[:,[0,2]],A[:,1],(X,Z),'linear'); bad=~np.isfinite(Y); Y[bad]=np.nanmax(Y); k=int(3.2/H); f=np.hypot(*np.mgrid[-k:k+1,-k:k+1])<=k
D=grey_closing(-Y,footprint=f)+Y; D[bad]=0; D=gaussian_filter(D,1.5); D[np.hypot(X,Z)>38]=0
lines=[]
for lo,hi in((-24,-14),(-13,-1),(3,15),(18,29)):
    k=(x>lo)&(x<hi); d=D[k]; pk=d.max(0); ok=pk>.3; zz=z[ok]; xx=x[k][d.argmax(0)[ok]]; c=np.polyfit(zz,xx,3)
    for _ in range(4): r=np.abs(np.polyval(c,zz)-xx); g=r<max(.5,2*np.median(r)); c=np.polyfit(zz[g],xx[g],3,w=pk[ok][g])
    z0,z1=zz[g].min()+.6,zz[g].max()-.6; t=np.arange(z0,z1,.1); lines.append(np.c_[np.polyval(c,t),t]); print('groove x',np.polyval(c,0).round(1),'z',z0.round(1),z1.round(1),'centre line error',np.abs(np.polyval(c,zz[g])-xx[g]).max().round(2))
T=cKDTree(np.vstack(lines)); sole=np.where(th<66)[0]; d=np.full(len(P),99.); d[sole]=T.query(P[sole][:,[0,2]])[0]
good=np.where((d>FILL)&(th<80))[0]; sub=good[::3]; K=cKDTree(P[sub][:,[0,2]]); todo=np.where(d<FILL+1.2)[0]; nb=K.query_ball_point(P[todo][:,[0,2]],6.5); new=P[todo,1].copy()
for i,(v,n) in enumerate(zip(todo,nb)):
    n=np.array(n); n=n[::max(1,len(n)//250)]; o=P[sub[n]]; u=(o[:,0]-P[v,0])/6.5; w=(o[:,2]-P[v,2])/6.5; g=np.exp(-3*(u*u+w*w)); M=np.c_[np.ones(len(u)),u,w,u*u,u*w,w*w]*g[:,None]; new[i]=np.linalg.lstsq(M,o[:,1]*g,rcond=1e-8)[0][0]
s=np.clip((FILL+1.2-d[todo])/1.2,0,1); s=s*s*(3-2*s); Q=P.copy(); Q[todo,1]=P[todo,1]*(1-s)+new*s; print('filled sole: deepest fill',(P[todo,1]-Q[todo,1]).max().round(2),'highest shave',(Q[todo,1]-P[todo,1]).max().round(2))
# even mesh again: same star directions on the filled sole
D0=q['D'].reshape(-1,3); r=np.linalg.norm(Q,axis=1); gn=lambda V:np.c_[V[:,0]/-V[:,1],V[:,2]/-V[:,1]]; src=np.where(th<72)[0]; dst=np.where(th<66)[0]
rn=griddata(gn(Q[src]),r[src],gn(D0[dst]),'linear'); ok=np.isfinite(rn); w=np.clip((66-th[dst])/5,0,1); r[dst[ok]]=r[dst[ok]]*(1-w[ok])+rn[ok]*w[ok]; Q[dst]=np.where(w[:,None]>=1,D0[dst]*r[dst][:,None],Q[dst])
# snap the points next to each groove edge exactly onto it
L=np.vstack(lines); base=Q.copy(); d[:]=99; dd,ii=T.query(Q[dst][:,[0,2]]); near=np.abs(dd-WID/2)<.17; v=dst[near]; c=L[ii[near]]; e=Q[v][:,[0,2]]-c; e/=np.linalg.norm(e,axis=1)[:,None]; t=c+e*WID/2
yy=griddata(base[dst][:,[0,2]],base[dst][:,1],t,'linear'); g=np.isfinite(yy); Q[v[g],0]=t[g,0]; Q[v[g],2]=t[g,1]; Q[v[g],1]=yy[g]; dd[near]=np.where(g,WID/2,dd[near]); d[dst]=dd; print('snapped',g.sum())
u=np.clip(d/(WID/2),0,1); Q[:,1]+=np.where(d<WID/2,DEP*(1-u**4),0)
r=np.linalg.norm(Q,axis=1); np.savez('j/foot_s.npz',S=(r/288).reshape(sh[:2]),D=(Q/r[:,None]).reshape(sh)); np.save('j/groove.npy',np.r_[d,99,99]); M=d<WID/2; print('black depth front to back mm',np.ptp(Q[M][:,1]).round(1),'verts',M.sum())
