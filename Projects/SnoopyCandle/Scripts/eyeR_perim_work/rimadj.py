# Lower the sealed lower lid so its height at the EyeR outline matches the original rim (rimmatch.npz); taper into cheek.
import sys
from sbuild import *
from scipy.ndimage import gaussian_filter1d
D=load_parts(); c0,ax,b1,b2,R=frame()
V,PL=load_state(SD+'f3.npz'); th,rho,h,_=polar(V,c0,ax,b1,b2,R)
M=np.load(SD+'rimmatch.npz'); tc=M['tc']; dl=M['dl'].copy()
arc=(tc>-178)&(tc<-35); dl=np.where(arc&(dl<0),np.maximum(dl,-1.6),0.); dl=gaussian_filter1d(dl,float(sys.argv[2]) if len(sys.argv)>2 else 8,mode='wrap')
RT=float(sys.argv[1]) if len(sys.argv)>1 else 3.2
near=np.linalg.norm(V-c0,axis=1)<30
f=np.clip((RT-rho)/(RT-0.25),0,1); f=f*f*(3-2*f)
Vm=V.copy(); Vm[:,0]=2*XM-Vm[:,0]; _,rhoL,_,_=polar(Vm,c0,ax,b1,b2,R)
g=np.clip((rhoL-0.6)/0.9,0,1)  # never touch EyeL wall-top
d=np.interp(th,tc,dl,period=360)*f*g; d[~near|(h<-9)]=0
V2=V+np.outer(d,ax); mv=np.abs(d)>1e-6
print('moved %d verts, max lower %.3f, all orig cheek verts beyond rho %.1f untouched: %s'%(mv.sum(),-d.min(),RT,not (mv&(rho>RT)).any()))
for k in (3,4):
    Vk,Tk=tri_mesh(D,k); print('part',k,'moved verts newly inside', ((winding(V2[mv],Vk,Tk,chunk=2000)>0.5)&~(winding(V[mv],Vk,Tk,chunk=2000)>0.5)).sum())
S=np.load(SD+'f3.npz'); np.savez_compressed(SD+'f4.npz',V=V2,ls=S['ls'],lt=S['lt'],lv=S['lv'],oid=S['oid'])
# cutter orientation (world signed volume)
for k in (3,4):
    Vk,Tk=tri_mesh(D,k); print('part',k,'signed volume %.1f'%(np.einsum('ij,ij->i',Vk[Tk[:,0]],np.cross(Vk[Tk[:,1]],Vk[Tk[:,2]])).sum()/6))
