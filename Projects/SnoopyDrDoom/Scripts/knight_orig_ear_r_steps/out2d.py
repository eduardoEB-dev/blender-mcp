import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fr=np.array(json.load(open('picks.json')))+[85,0,0]; bk=np.array(json.load(open('back.json')))+[85,0,0]
P=np.r_[fr,bk]; c=P.mean(0); u,s,vt=np.linalg.svd(P-c); n=vt[2]; n=n if n[0]>0 else -n
a=np.cross(n,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(n,a)
print('plane n',n.round(3),'c',c.round(2),'sv',s.round(1))
d=np.load('/'.join(['.','orig.npz'])); V=d['V']
m=np.linalg.norm(V-c,axis=1)<30; Q=V[m]-c
fig,ax=plt.subplots(figsize=(8,8)); sc=ax.scatter(Q@a,Q@b,c=Q@n,s=0.3,cmap='viridis'); plt.colorbar(sc,label='height along n')
for X,col,l in [(fr,'r','front picks'),(bk,'b','back guess')]:
    q=X-c; ax.plot(q@a,q@b,'.',color=col,label=l,ms=4)
ax.plot((fr[0]-c)@a,(fr[0]-c)@b,'r*',ms=12); ax.plot((bk[0]-c)@a,(bk[0]-c)@b,'b*',ms=12)
ax.set_aspect('equal'); ax.legend(); ax.set_title('Original near ear R, in ear plane (star=first pick)'); plt.savefig('out2d.png',dpi=90)
print('fr ends',fr[[0,-1]].round(1),'bk ends',bk[[0,-1]].round(1))
