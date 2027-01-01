import json,sys,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
R=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'sec.json')); out=sys.argv[2] if len(sys.argv)>2 else 'sec.png'
cols={'TMP_UpperBody':'k','_Clean_Arm_R':'r','_Original_DogKnight_Cape':'g','_Original_DogKnight_Hood':'b'}
f,ax=plt.subplots(2,3,figsize=(18,12))
for a,(ang,pl) in zip(ax.flat,R['planes'].items()):
    for k,s in pl.items():
        if s: a.add_collection(LineCollection(s,colors=cols.get(k,'m'),lw=0.8))
    a.set_xlim(-30,30);a.set_ylim(-20,25);a.set_aspect('equal');a.grid(alpha=.3);a.set_title(f'plane ang {ang} (x=along dir, y=along arm axis n)')
    a.axhline(0,color='orange',lw=.5)
plt.tight_layout();plt.savefig(out,dpi=90)
