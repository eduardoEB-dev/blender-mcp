import numpy as np, json, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fr=np.array(json.load(open('picks.json')))+[85,0,0]; bk=np.array(json.load(open('back.json')))+[85,0,0]
c=np.array([214.83,25.44,119.95]); n=np.array([0.947,0.224,0.23]); n/=np.linalg.norm(n)
a=np.cross(n,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(a,n)  # b up
np.savez('frame.npz',c=c,n=n,a=a,b=b)
def hmap(V,F,name):
    m=trimesh.Trimesh(V,F,process=False)
    g=np.arange(-22,22.01,0.25); A,B=np.meshgrid(g,g)
    org=c+A.ravel()[:,None]*a+B.ravel()[:,None]*b+40*n
    loc,ri,ti=m.ray.intersects_location(org,np.repeat(-n[None],len(org),0),multiple_hits=False)
    H=np.full(len(org),np.nan); H[ri]=(loc-c)@n; np.save(name,H.reshape(A.shape)); return A,B,H.reshape(A.shape)
d=np.load('orig.npz'); A,B,HO=hmap(d['V'],d['F'],'HO.npy')
h=np.load(r'C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/bd399c9f-b7c9-476d-bcbe-3a604f518042/scratchpad/TMP_Head.npz'); _,_,HH=hmap(h['v'],h['t'],'HH.npy')
fig,ax=plt.subplots(1,3,figsize=(21,7))
for k,(M,t) in enumerate([(HO,'Original outer h'),(HH,'TMP_Head outer h'),(HO-HH,'Original - Head (hood cover)')]):
    im=ax[k].pcolormesh(A,B,M,shading='auto',cmap='viridis' if k<2 else 'magma',vmin=None if k<2 else 0,vmax=None if k<2 else 6); plt.colorbar(im,ax=ax[k])
    for X,col in [(fr,'r'),(bk,'c')]: q=X-c; ax[k].plot(q@a,q@b,'.',color=col,ms=3)
    ax[k].set_aspect('equal'); ax[k].set_title(t)
plt.savefig('hmap.png',dpi=70)
