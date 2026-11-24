import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sections import loops
fig,ax=plt.subplots(figsize=(11,10))
for z,c in [(245,'#999'),(250,'#555'),(255,'k'),(259,'b'),(262,'g'),(265,'r'),(267,'m')]:
    for L in loops(z):
        if len(L)>20: ax.plot(*np.vstack([L,L[:1]])[:,:2].T,c=c,lw=0.8,label=f'z{z}')
r=np.load('cap.npz')['rings']; ax.plot(*np.vstack([r[12],r[12][:1]])[:,:2].T,'c--',lw=1,label='smooth')
h,l=ax.get_legend_handles_labels(); u=dict(zip(l,h)); ax.legend(u.values(),u.keys())
ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_xlabel('x'); ax.set_ylabel('y (front = -y)')
plt.savefig('../../Renders/2026-11-16_head-top/00_sections_top.png',dpi=110)
