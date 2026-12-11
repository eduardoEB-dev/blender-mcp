import numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
exec(open('build2.py',encoding='utf-8').read().split("def half(side):")[0])
fig,ax=plt.subplots(figsize=(6,6.5)); x,y=poly.exterior.xy; ax.fill(x,y,color='#c9a27a'); 
for (bx,bz,a) in pins:
    q=np.array(slot_pts(bx,bz,a)+[slot_pts(bx,bz,a)[0]]); ax.fill(q[:,0],q[:,1],color='k')
ax.set_aspect('equal'); ax.set_title('Cut face (front half view), 3 biscuit slots'); plt.savefig('slots.png',dpi=70)
