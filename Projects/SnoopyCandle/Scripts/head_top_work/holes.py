import numpy as np
d=np.load('dog2.npz'); v=d['v']; f=d['f']
# face normals -> vertex normals
t=v[f]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); vn=np.zeros_like(v)
for i in range(3): np.add.at(vn,f[:,i],fn)
vn/=np.linalg.norm(vn,axis=1)[:,None]+1e-12
# sharp edges
e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1); fi=np.tile(np.arange(len(f)),3)
o=np.lexsort((e[:,1],e[:,0])); e=e[o]; fi=fi[o]
same=np.all(e[1:]==e[:-1],1); idx=np.where(same)[0]
fnn=fn/np.linalg.norm(fn,axis=1)[:,None]
ang=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',fnn[fi[idx]],fnn[fi[idx+1]]),-1,1)))
sh=e[idx][ang>45]; sv=np.unique(sh)
for name,(cx,cz) in {'eyeL':(225.4,245.9),'eyeR':(260.3,245.9),'nose':(242.9,223)}.items():
    p=v[sv]; r=np.hypot(p[:,0]-cx,p[:,2]-cz); m=(r<22)&(p[:,1]<-30)&(p[:,2]<254.9)
    p=p[m]; r=r[m]
    print(name,len(p),'r pct',np.percentile(r,[5,25,50,75,95]).round(1),'y pct',np.percentile(p[:,1],[5,50,95]).round(1))
    # fit circle xz to sharp verts at the front-most y (rim)
