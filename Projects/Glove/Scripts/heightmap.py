"""STL -> front/back height maps at 0.1 mm (front = -Y, X right, Z up), scaled to 101.6 tall."""
import numpy as np, struct, os
ROOT=r'G:/Blender/blender-mcp/Projects/Glove'
p=ROOT+'/STL/baseball glove 3d model.stl'
n=struct.unpack('<I',open(p,'rb').read(84)[80:84])[0]
a=np.memmap(p,dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]),mode='r',offset=84,shape=(n,))
T=np.array(a['v'],dtype=np.float64).reshape(-1,3,3)*101.6
G=0.1; X0,Z0=-47.0,-1.0; W,H=int(94/G),int(104/G)
front=np.full((H,W),np.inf); back=np.full((H,W),-np.inf)   # min y, max y ; row 0 = z0
px=(T[:,:,0]-X0)/G-.5; pz=(T[:,:,2]-Z0)/G-.5; py=T[:,:,1]
bw=(np.ceil(px.max(1))-np.floor(px.min(1))).astype(int)+1
bh=(np.ceil(pz.max(1))-np.floor(pz.min(1))).astype(int)+1
sz=np.maximum(bw,bh); print('bbox px pct',np.percentile(sz,[50,99,100]))
for s in np.unique(sz):
    idx=np.where(sz==s)[0]
    for c in range(0,len(idx),100000):
        i=idx[c:c+100000]; gx,gz=np.meshgrid(np.arange(s),np.arange(s))
        cx=np.floor(px[i].min(1)).astype(int)[:,None]+gx.ravel()[None]
        cz=np.floor(pz[i].min(1)).astype(int)[:,None]+gz.ravel()[None]
        x0,x1,x2=px[i,0,None],px[i,1,None],px[i,2,None]; z0,z1,z2=pz[i,0,None],pz[i,1,None],pz[i,2,None]
        d=(z1-z2)*(x0-x2)+(x2-x1)*(z0-z2); d=np.where(np.abs(d)<1e-12,1e-12,d)
        w0=((z1-z2)*(cx-x2)+(x2-x1)*(cz-z2))/d; w1=((z2-z0)*(cx-x2)+(x0-x2)*(cz-z2))/d; w2=1-w0-w1
        m=(w0>=-1e-9)&(w1>=-1e-9)&(w2>=-1e-9)&(cx>=0)&(cx<W)&(cz>=0)&(cz<H)
        y=w0*py[i,0,None]+w1*py[i,1,None]+w2*py[i,2,None]
        np.minimum.at(front,(cz[m],cx[m]),y[m]); np.maximum.at(back,(cz[m],cx[m]),y[m])
np.savez_compressed(ROOT+'/Scripts/hm.npz',front=front,back=back)
print('cover',np.isfinite(front).mean())
