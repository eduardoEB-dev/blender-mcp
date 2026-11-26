from sbuild import *
D=load_parts(); V=D['v0']; PL=polys(D,0); c0,ax,b1,b2,R=frame()
# dense eye samples (join+dome)
pts=[]
for k in (3,4):
    Vk,Tk=tri_mesh(D,k); pts+=[Vk,Vk[Tk].mean(1)]
    bw=np.array([[a,b,1-a-b] for a in (0.2,0.6) for b in (0.2,0.6) if a+b<1]); pts+=[np.einsum('kj,tjd->tkd',bw,Vk[Tk]).reshape(-1,3)]
E=np.vstack(pts); Y=E-c0; eth=np.degrees(np.arctan2(Y@b2,Y@b1)); er=np.hypot(Y@b1,Y@b2); eh=Y@ax
nb=720; bi=np.floor((eth+180)/360*nb).astype(int)%nb
Rmax=np.zeros(nb); np.maximum.at(Rmax,bi,er)
print('eye h range %.3f..%.3f'%(eh.min(),eh.max()))
# eye back plane: h vs position for lowest eye points
lo=eh<eh.min()+0.3; print('eye back: n %d, h spread %.3f'%(lo.sum(),np.ptp(eh[lo])))
# fit plane to eye bottom points (lowest 2% per theta bin)
# where is eye widest (h at Rmax) per theta
hw=np.zeros(nb)
for b in range(nb):
    m=bi==b
    if m.any(): j=np.argmax(np.where(m,er,-1)); hw[b]=eh[j]
print('h at max radius: p10 %.2f p50 %.2f p90 %.2f'%tuple(np.percentile(hw,[10,50,90])))
print('compare frame2 R - Rmax: p5 %.3f p50 %.3f p95 %.3f'%tuple(np.percentile(R-Rmax,[5,50,95])))
# source head pocket: verts with r<Rmax+1.5, h<eye top, steep faces -> radial offset vs Rmax per theta and height
th,rho,h,_=polar(V,c0,ax,b1,b2,R)
Yv=V-c0; vr=np.hypot(Yv@b1,Yv@b2); vb=np.floor((th+180)/360*nb).astype(int)%nb
off=vr-Rmax[vb]
near=np.linalg.norm(Yv,axis=1)<30
wallv=near&(np.abs(off)<1.5)&(h<eh.max())&(h>eh.min()-0.5)
print('pocket wall verts',wallv.sum())
for h0,h1 in [(-12,-9),(-9,-7),(-7,-5),(-5,-3),(-3,-1),(-1,1),(1,3)]:
    m=wallv&(h>=h0)&(h<h1)
    if m.sum()>20: print('  h %3d..%3d n %5d  wall offset from eye outline p10 %.3f p50 %.3f p90 %.3f'%(h0,h1,m.sum(),*np.percentile(off[m],[10,50,90])))
# floor: head verts inside outline (off<-0.5) and low
fl=near&(off<-0.5)
print('head verts inside eye outline: n %d, h p1 %.3f p50 %.3f p99 %.3f'%(fl.sum(),*np.percentile(h[fl],[1,50,99])))
# per-theta rim (wall top) height and offset: max h among wall verts with off in (-0.3,1.0)
np.savez(SD+'seat.npz',Rmax=Rmax,ehmin=eh.min(),ehmax=eh.max())
# floor vs eye back distance
from scipy.spatial import cKDTree
kd=cKDTree(E); d,_=kd.query(V[fl]); print('inside-outline head verts dist to eye: p50 %.4f p90 %.4f max %.3f'%tuple(np.percentile(d,[50,90,100])))
# eye back plane fit
B=E[eh<np.percentile(eh,3)]; cB=B.mean(0); u,s,vt=np.linalg.svd(B-cB); nB=vt[2]; print('eye back plane normal',np.round(nB,4),'ax dot %.4f'%abs(nB@ax),'flatness sd %.4f'%np.std((B-cB)@nB))
