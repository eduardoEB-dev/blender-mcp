import numpy as np, sys
Lw=float(sys.argv[1]); Lt=float(sys.argv[2]); L=max(Lw,Lt); R0=53.0237
W=np.load('hat_w.npy'); N=np.load('hat_n.npy'); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
c=np.array([234.296,2.686]); d=W[:,:2]-c; r=np.hypot(*d.T); a=np.arctan2(d[:,1],d[:,0])
nr=(N[:,0]*d[:,0]+N[:,1]*d[:,1])/np.maximum(r,1e-9)
# top surface height field z_top(ang, r): max z of up-facing verts
AB=720; RB=0.25
ai=((a+np.pi)/(2*np.pi)*AB).astype(int)%AB
top=(N[:,2]>0.3)&(W[:,2]>300)&(r>R0-0.05)&(r<R0+L+3)
ri=np.clip(((r-R0)/RB).astype(int),0,int((L+3)/RB))
Z=np.full((AB,ri.max()+1),np.nan)
for i,j,z in zip(ai[top],ri[top],W[top,2]):
    if not (z<=Z[i,j]): Z[i,j]=z
# fill nan along r by nearest
for i in range(AB):
    row=Z[i]; ok=~np.isnan(row)
    if ok.sum()<2: continue
    Z[i]=np.interp(np.arange(len(row)),np.where(ok)[0],row[ok])
for j in range(Z.shape[1]):
    col=Z[:,j]; ok=~np.isnan(col); x=np.arange(AB)
    Z[:,j]=np.interp(x,x[ok],col[ok],period=AB)
# smooth along angle a bit
from numpy import roll
Zs=sum(roll(Z,k,0) for k in range(-10,11))/21
def zt(ai_,rr): j=np.clip((rr-R0)/RB,0,Zs.shape[1]-1.001); j0=j.astype(int); f=j-j0; return Zs[ai_,j0]*(1-f)+Zs[ai_,j0+1]*f
H=zt(ai,np.full(len(W),R0+0.05))    # corner height per vertex angle
Htan=zt(ai,np.full(len(W),R0+Lt))     # top tangent point height
# wall verts: on cylinder, facing inward, within L below corner
wall=(W[:,2]>300)&(np.abs(r-R0)<0.08)&(nr<-0.7)&(W[:,2]>H-Lw-1e-6)&(W[:,2]<=H+0.3)
# top verts: up-facing, r in [R0,R0+L], near top field
tv=(W[:,2]>300)&(r>=R0-0.08)&(r<=R0+Lt)&(N[:,2]>0.3)&(W[:,2]>H-Lw)&~wall
print('wall',wall.sum(),'top',tv.sum())
# Bezier P1=(R0,H-L) C=(R0,H) P2=(R0+L,Htan); wall s=H-z -> t=(L-s)/(2L); top s=r-R0 -> t=.5+s/(2L)
t=np.zeros(len(W)); s_w=np.clip(H-W[:,2],0,Lw); t[wall]=((Lw-s_w)/(2*Lw))[wall]
t[tv]=(0.5+np.clip(r-R0,0,Lt)/(2*Lt))[tv]
m=wall|tv
P1r,P1z=R0,H-Lw; Cr,Cz=R0,H; P2r,P2z=R0+Lt,Htan
br=(1-t)**2*P1r+2*t*(1-t)*Cr+t**2*P2r
bz=(1-t)**2*P1z+2*t*(1-t)*Cz+t**2*P2z
# top verts keep own surface offset relative to smoothed field (preserves texture), fading out at tangent
off=W[:,2]-zt(ai,r); bz=bz+np.where(tv,off*np.clip(2*t-1,0,1)**2,0)
New=W.copy()
u=d/np.maximum(r,1e-9)[:,None]
New[m,0]=c[0]+u[m,0]*br[m]; New[m,1]=c[1]+u[m,1]*br[m]; New[m,2]=bz[m]
mv=np.linalg.norm(New-W,axis=1)
print('wall dz',np.percentile((H-W[:,2])[wall],[0,50,100]));print('moved',m.sum(),'max',mv.max(),'p99',np.percentile(mv[m],99))
idx=np.where(m)[0]; np.save('fillet_idx.npy',idx); np.save('fillet_new.npy',New[idx])

miss=(W[:,2]>300)&(r<R0+Lt-0.2)&(N[:,2]>0.3)&~m
print('missed top-zone',miss.sum())
# min distance moved verts to wall after: radial
print('new r min',np.hypot(*(New[m,:2]-c).T).min())
print(np.percentile((W[:,2]-zt(ai,r))[miss],[0,10,50,90,100]).round(2), np.percentile(r[miss]-R0,[0,50,100]).round(2))
