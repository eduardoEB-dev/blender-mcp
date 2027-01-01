import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=np.load('frame.npz'); c,a,b,n=f['c'],f['a'],f['b'],f['n']; A,B=np.load('grid.npy'); g=A[0]
H=np.load('Hmulti.npy'); Z=np.load('Zvis.npy'); fd=np.load('fields.npz'); P=fd['pocket']; gapR=fd['gapR']
def W(aa,bb,hh): return c+aa*a+bb*b+hh*n
front=[]; junc=[]
for i in range(len(g)):
    bb=g[i]
    js=np.where(gapR[i])[0]
    if len(js) and -19.5<=bb<=7.5:
        j=js.min() if bb<-9.6 else js[(g[js]>6)].min() if (g[js]>6).any() else None
        if j is not None: front.append((g[j],bb,H[i,j,1]))
    jp=np.where(P[i])[0]
    if len(jp) and -19.5<=bb<=16:
        j=jp.min(); junc.append((g[j],bb,H[i,j,2]))
front=np.array(front); junc=np.array(junc)
fr=np.array(json.load(open('picks.json')))+[85,0,0]; q=fr-c; red=np.c_[q@a,q@b,q@n]; redtop=red[red[:,1]>7.5]; redtop=redtop[np.argsort(redtop[:,1])]
# smooth outliers in a along b
def clean(Pt,win=7,tol=1.2):
    keep=np.ones(len(Pt),bool)
    for k in range(len(Pt)):
        nb=Pt[max(0,k-win):k+win+1,0]; keep[k]=abs(Pt[k,0]-np.median(nb))<tol
    return Pt[keep]
front=clean(front); junc=clean(junc)
np.savez('waypts.npz',front=front,junc=junc,redtop=redtop)
fig,ax=plt.subplots(figsize=(9,9)); ax.pcolormesh(A,B,Z*1+P*2,shading='auto',cmap='Pastel1')
ax.plot(front[:,0],front[:,1],'r.-',ms=3); ax.plot(junc[:,0],junc[:,1],'b.-',ms=3); ax.plot(redtop[:,0],redtop[:,1],'m.-')
ax.set_aspect('equal'); ax.set_xlim(-10,20); ax.set_ylim(-22,20); plt.savefig('way.png',dpi=60)
print(len(front),len(junc),'front b',front[:,1].min(),front[:,1].max(),'junc b',junc[:,1].min(),junc[:,1].max())
