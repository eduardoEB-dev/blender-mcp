import numpy as np, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.spatial import cKDTree
P=np.array(json.load(open(r'D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Parts/hoodieHorizontal.md')))
def sec(V,F,axis,val):
    s=V[:,axis]-val; sf=s[F]; m=(sf.min(1)<0)&(sf.max(1)>0); out=[]
    for f in F[m]:
        pts=[]
        for a,b in((0,1),(1,2),(2,0)):
            sa,sb=s[f[a]],s[f[b]]
            if (sa<0)!=(sb<0): t=sa/(sa-sb); pts.append(V[f[a]]+t*(V[f[b]]-V[f[a]]))
        if len(pts)==2: out.append(pts)
    return np.array(out)
A=np.load('orig.npz'); B=np.load('tmp.npz')
fig,ax=plt.subplots(2,5,figsize=(30,12))
for i,x in enumerate([168,180,195,210,225]):
    a=ax[0,i]
    for S,c,lw in ((sec(A['V'],A['F'],0,x),'0.75',2.5),(sec(B['V'],B['F'],0,x),'b',.7)):
        for s in S: a.plot(s[:,1],s[:,2],'-',color=c,lw=lw)
    a.set_title(f'x={x}'); a.set_aspect('equal'); a.set_ylim(82,162); a.set_xlim(-30,55); a.grid(lw=.3)
for i,z in enumerate([97,105,120,135,150]):
    a=ax[1,i]
    for S,c,lw in ((sec(A['V'],A['F'],2,z),'0.75',2.5),(sec(B['V'],B['F'],2,z),'b',.7)):
        for s in S: a.plot(s[:,0],s[:,1],'-',color=c,lw=lw)
    a.set_title(f'z={z}'); a.set_aspect('equal'); a.set_xlim(150,250); a.set_ylim(-30,55); a.grid(lw=.3)
plt.tight_layout(); plt.savefig('sec2.png',dpi=60)
# thickness check: new inner verts distance to outer skin
V=B['V']; F=B['F']
O=np.load('orig.npz')['V']; on=cKDTree(O).query(V)[0]>0.01
new=V[on]
outerf=np.load('outerf7.npy'); To=A['V'][A['F'][outerf]]; S=np.concatenate([To.mean(1),To.reshape(-1,3)])
dd=cKDTree(S).query(new)[0]
print('new verts',len(new),'dist to outer pcts',np.percentile(dd,[1,5,25,50,75,95,99]).round(2))
