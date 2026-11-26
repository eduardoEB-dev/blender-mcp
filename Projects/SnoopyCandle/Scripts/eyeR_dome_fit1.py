import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
c=np.load(S+r"\eyeR_cur.npz"); d=np.load(P+r"\eye_split_R.npz"); r=np.load(P+r"\eye_split_R_r.npz")
O,e1,e2,n=d['O'],d['e1'],d['e2'],d['n']
X=c['V']-O; U=np.c_[X@e1,X@e2,X@n]; isl=c['isl']; T=c['tri']
cnt=np.bincount(isl); wi=int(np.argmin(cnt)) if cnt[0]!=cnt[1] else 0
# white = island with most verts at w~0
wi=max(range(2),key=lambda k:np.sum((isl==k)&(np.abs(U[:,2])<0.05)))
print('counts',cnt,'white island',wi)
ti=isl[T[:,0]]
A=U[T]; N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
cw=A.mean(1)
front=(ti==wi)&(N[:,2]>0.3)&(cw[:,2]>0.3)
blk=(ti!=wi)
np.savez(S+r"\fitdata.npz",U=U,T=T,front=front,blk=blk,wi=wi)
fig,ax=plt.subplots(figsize=(12,10))
ax.triplot(U[:,0],U[:,1],T[front],lw=0.1,color='g')
ax.triplot(U[:,0],U[:,1],T[blk&(N[:,2]>0.3)],lw=0.1,color='k')
for k,col in [('white_ring','b'),('white_g_ring','c'),('black_ring','r')]:
    R=r[k]; ax.plot(np.r_[R[:,0],R[:1,0]],np.r_[R[:,1],R[:1,1]],col,lw=1,label=k)
L=d['loop_uv']; ax.plot(L[:,0],L[:,1],'m--',lw=1,label='loop')
ax.set_aspect('equal'); ax.legend(); plt.savefig(S+r"\fp.png",dpi=80)
print('U w range white', U[isl==wi,2].min(), U[isl==wi,2].max())
