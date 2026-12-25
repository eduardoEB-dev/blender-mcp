import numpy as np
from scipy.spatial import cKDTree
for x in("brim","head","cuff"): print(x,"unchanged",np.array_equal(np.load(f"u10/{x}.npz")["c"],np.load(f"u13/{x}.npz")["c"]))
a,b=np.load("u10/hat.npz"),np.load("u13/hat.npz"); g=np.load("b6/f.npz"); c=b["c"]; d,_=cKDTree(a["c"]).query(c,workers=4)
t=np.degrees(np.arctan2(c[:,1],c[:,0]-460))%360; t=np.where(t<100,t+360,t); s=c[:,2]-np.interp(t,g["th"],g["zl"]); r=np.hypot(c[:,0]-460,c[:,1]); o=(d>.02)&~((t>236.4)&(t<378.6)&(s>-7.6)&(s<9.1)); print("hat verts moved outside the band strip",o.sum())
