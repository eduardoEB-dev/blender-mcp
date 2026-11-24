# independent check: original TeddyFull tris -> repaired -> parts. Exact float32 tri matching.
import sys, struct, json, numpy as np
def load(p):
    f=open(p,'rb'); f.read(80); m=struct.unpack('<I',f.read(4))[0]
    return np.fromfile(f,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),count=m)['v']
def keys(X):  # orientation-preserving canonical key: rotate so smallest vertex first
    b=X.view(np.dtype((np.void,12))).reshape(len(X),3)
    raw=X.reshape(len(X),3,3)
    i=np.lexsort(raw.transpose(2,0,1)[::-1].reshape(3,-1)).reshape(-1)  # unused
    # simple: rotate by argmin of bytes ordering
    order=np.argsort(b,axis=1)[:,0]
    idx=(order[:,None]+np.arange(3))%3
    R=np.take_along_axis(raw,idx[:,:,None],1)
    return set(R.reshape(len(X),9).view(np.dtype((np.void,36))).reshape(-1).tolist())
O=load('in/teddy_full.stl'); Rp=load('repaired/teddy_R.stl'); A=load('cuts/HB_R_pos.stl'); B=load('cuts/HB_R_neg.stl')
kO,kR=keys(O),keys(Rp)
p0=np.array([0.0011,0.0354,0.5956]); n=np.array([0.002,-0.046,0.999]); n/=np.linalg.norm(n)
s=(Rp.astype(float)-p0)@n; tol=3.0e-5
pos=(s>tol).all(1); neg=(s<-tol).all(1)
def kk(X): return keys(X)
kA,kB=keys(A),keys(B)
kpos=keys(Rp[pos]); kneg=keys(Rp[neg])
r={'orig_tris':len(O),'repaired_tris':len(Rp),'repaired_subset_of_orig':kR<=kO,'orig_minus_repaired':len(kO-kR),
 'tris_fully_above_plane':int(pos.sum()),'tris_fully_below':int(neg.sum()),'tris_touching_plane_band':int(len(Rp)-pos.sum()-neg.sum()),
 'above_present_verbatim_in_head':kpos<=kA,'below_present_verbatim_in_body':kneg<=kB,
 'missing_above':len(kpos-kA),'missing_below':len(kneg-kB)}
print(json.dumps(r,indent=1)); json.dump(r,open('cuts/HB_R_preserve.json','w'),indent=1)
