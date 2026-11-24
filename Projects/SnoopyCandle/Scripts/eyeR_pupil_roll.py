import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import cKDTree
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
D=2.0
d=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=d['O'],d['e1'],d['e2'],d['n']
b=np.load(S+r"\domebuild_R2.npz"); ring=b['ring']; f=LinearNDInterpolator(np.vstack([ring,b['inner']]),np.r_[b['hr'],b['hi']])
W=np.load(S+r"\blkV.npy"); X=W-O; s=np.c_[X@e1,X@e2,X@n]
dome=f(s[:,:2]); dome=np.where(np.isnan(dome),np.interp(0,[0],[0]),dome)
nanm=np.isnan(f(s[:,:2])); 
# outside-hull verts: use nearest ring height
if nanm.any(): dome[nanm]=b['hr'][cKDTree(ring).query(s[nanm,:2])[1]]
h=s[:,2]-dome; dr=cKDTree(ring).query(s[:,:2])[0]
# ring top height near the pupil zone (verts within 0.7 of oval, outside pupil v-range)
zone=(s[:,0]<-5)&(s[:,1]>-6)&(s[:,1]<2.5)
ringtop=np.percentile(h[(dr<0.6)&(s[:,0]<-8)&((s[:,1]>2.5)|(s[:,1]<-6))&(s[:,1]<5)&(s[:,1]>-9)],95)
Htop=np.percentile(h[zone&(dr>1.5)&(dr<2.5)],95)
print('ring top h %.2f  pupil h near 2mm %.2f'%(ringtop,Htop))
t=np.clip(dr/D,0,1); prof=ringtop+(Htop-ringtop)*np.sqrt(1-(1-t)**2)
m=zone&(dr<D)&(h>prof)
hn=h.copy(); hn[m]=prof[m]
print('moved verts',m.sum(),'max drop %.2f'%(h-hn).max())
Wn=W-np.outer(h-hn,n)
np.save(S+r"\blkVn.npy",Wn)
# --- part 2 (local height) ---
import numpy as np
exec(open(r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad\roll.py").read().split("t=np.clip")[0])
C=np.where(zone&(dr>D-0.25)&(dr<D+0.25))[0]; tc=cKDTree(s[C,:2])
idx=np.where(zone&(dr<D))[0]
_,nn=tc.query(s[idx,:2])
nb=tc.query_ball_point(s[C[nn],:2],0.6)
Hl=np.array([h[C[j]].max() for j in nb])
t=np.clip(dr[idx]/D,0,1); prof=ringtop+(np.maximum(Hl,ringtop)-ringtop)*np.sqrt(1-(1-t)**2)
hn=h.copy(); mm=h[idx]>prof; hn[idx[mm]]=prof[mm]
print('moved',mm.sum(),'max drop %.2f'%(h-hn).max(),'Hl range %.2f-%.2f'%(Hl.min(),Hl.max()))
np.save(S+r"\blkVn.npy",W-np.outer(h-hn,n))
