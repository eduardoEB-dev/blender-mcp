import json,sys,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
R=json.load(open(sys.argv[1]));out=sys.argv[2]
extra=json.load(open(sys.argv[3])) if len(sys.argv)>3 else {}
cols={'TMP_UpperBody':'k','_Clean_Arm_R':'r','PREV_Shoulder_R2':'orange','_Original_DogKnight_Cape':'g'}
k=len(R['planes']);f,ax=plt.subplots(2,(k+1)//2,figsize=(6*((k+1)//2),11))
for a,(ang,pl) in zip(ax.flat,R['planes'].items()):
    for nm,s in pl.items():
        if s: a.add_collection(LineCollection([[q[:2] for q in seg] for seg in s],colors=cols.get(nm,'m'),lw=0.9))
    for nm,pts in extra.get(ang,{}).items(): a.plot(*np.array(pts).T,'o',ms=4,label=nm)
    a.set_xlim(-5,30);a.set_ylim(-8,22);a.set_aspect('equal');a.grid(alpha=.3);a.set_title(f'theta {ang}: x=r out from arm axis, y=d along axis')
    a.axhline(0,color='orange',lw=.5)
plt.tight_layout();plt.savefig(out,dpi=80)
