import numpy as np, json, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
exec(open('sec.py').read().split('B0=')[0])
A,B=np.load('grid.npy'); g=A[0]; d=np.load(sys.argv[1] if len(sys.argv)>1 else 'fields.npz'); R,T,Om=d['R'],d['T'],d['Om']
B0=[-21,-20,-19,-18,-17,-15,-13,-11,-10]
fig,ax=plt.subplots(3,3,figsize=(18,18))
for k,b0 in enumerate(B0):
    x=ax.flat[k]; i=int(round((b0-g[0])/0.25))
    x.add_collection(LineCollection(sect(VO,FO,b0),colors='k',linewidths=1.2))
    m=Om[i]; x.plot(g[m],T[i][m],'g-',lw=1.5); x.plot(g[m],R[i][m],'m-',lw=1.5)
    for P,col in [(fr,'r'),(bk,'c')]:
        mm=np.abs(P[:,1]-b0)<1.0; x.plot(P[mm,0],P[mm,2],'o',color=col,ms=5)
    x.set_xlim(-14,22); x.set_ylim(-16,16); x.set_aspect('equal'); x.grid(alpha=.3); x.set_title(f'b={b0} green=T top, magenta=R root')
plt.savefig(sys.argv[2] if len(sys.argv)>2 else 'secTR.png',dpi=55)
