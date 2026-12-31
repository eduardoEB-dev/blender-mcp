"""Smooth sole (no grooves), fuller top, 3 toes with 2 soft creases. foot_fill.npz -> j/foot_s.npz (mm/288)"""
import numpy as np
q=np.load('foot_fill.npz'); D0=q['D0']; sh=D0.shape; V=q['D'].reshape(-1,3); r=q['r'].ravel()
def basis(v,n=8): x,y,z=v.T; return np.stack([x**i*y**j*z**k for k in(0,1) for i in range(n+1) for j in range(n+1-k-i)],1)
rng=np.random.default_rng(0).permutation(len(r))[:40000]; w=np.sqrt(np.maximum(1-V[rng,1]**2,.02)); c=np.linalg.lstsq(basis(V[rng])*w[:,None],r[rng]*w,rcond=1e-9)[0]
U=D0.reshape(-1,3); R=np.concatenate([basis(U[i:i+50000])@c for i in range(0,len(U),50000)]); P=U*R[:,None]; print('smooth fit vs GLB foot, front half: p95',np.percentile(np.abs(basis(V[rng])@c-r[rng])[V[rng,1]<0],95).round(2))
a,b,cc=38.,36.,47.; n=np.abs(P/[a,b,cc]); t=np.clip((P[:,2]+30)/60,0,1); p=2.12+.75*t*t*(3-2*t); f=np.linalg.norm(n,axis=1)/(n**p[:,None]).sum(1)**(1/p); bk=np.clip((12-P[:,1])/24,0,1); P*=(1+(f-1)*bk*bk*(3-2*bk))[:,None]   # boxier towards the toes, unchanged at the back
W,DEP,XG,E=11.,5.6,12.8,.9
al=np.degrees(np.arctan2(-P[:,1],P[:,2])); ss=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1)); amp=ss((66-al)/26)*ss((al+100)/25); amp*=ss((P[:,2]+4)/14)
g=np.zeros(len(P))
for s in(-1,1): u=np.sqrt((P[:,0]-s*XG*(1-.12*ss((40-al)/40)))**2+E*E)-E; g=np.maximum(g,np.clip(1-u/W,0,1)**2)
rr=np.linalg.norm(P,axis=1); P*=((rr-DEP*amp*g)/rr)[:,None]; rr=np.linalg.norm(P,axis=1)
np.savez('j/foot_s.npz',S=(rr/288).reshape(sh[:2]),D=(P/rr[:,None]).reshape(sh)); print('foot mm',P.min(0).round(1),P.max(0).round(1))
