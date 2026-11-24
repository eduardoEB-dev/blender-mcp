"""maps.npz -> watertight GloveFront/GloveBack STL (assembled position; cut plane y=0, front = -y)."""
import numpy as np, sys
from scipy import ndimage as ni, sparse as sp
d=np.load('maps.npz'); G0=float(d['G']);X0=float(d['X0']);Z0=float(d['Z0']); ST=2; G=G0*ST
def solid(H,M,Bot,sign,out,keep_all=False,mn=.6):
    H=ni.gaussian_filter(np.where(M,H,0),.8)*.5+H*.5 if False else H
    H=H[::ST,::ST]; M=M[::ST,::ST]; Bot=Bot[::ST,::ST]
    cell=M[:-1,:-1]&M[1:,:-1]&M[:-1,1:]&M[1:,1:]
    cell=ni.binary_opening(cell,iterations=1)
    lab,n=ni.label(cell)
    if not keep_all: cell=lab==(1+np.argmax(ni.sum(cell,lab,range(1,n+1))))
    else: print(out,'pieces',n)
    for _ in range(50):
        a,b=cell[:-1,:-1],cell[1:,1:]; c,e=cell[1:,:-1],cell[:-1,1:]
        p1=a&b&~c&~e; p2=c&e&~a&~b
        if not(p1.any() or p2.any()):break
        cell[:-1,:-1]&=~p1; cell[:-1,1:]&=~p2
    h,w=H.shape; nid=lambda r,c:r*w+c
    r,c=np.where(cell)
    v=np.stack([nid(r,c),nid(r,c+1),nid(r+1,c+1),nid(r+1,c)],1)
    used,inv=np.unique(v,return_inverse=True); v=inv.reshape(-1,4); N=len(used)
    R,C=np.divmod(used,w); px=(C+.5)*G0*ST-G0*.5*(ST-1)+X0 if False else C*G+X0+G0/2; pz=R*G+Z0+G0/2
    ht=np.maximum(H[R,C],Bot[R,C]+mn); bt=Bot[R,C]
    # boundary edges
    e=np.vstack([v[:,[0,1]],v[:,[1,2]],v[:,[2,3]],v[:,[3,0]]])
    k=np.minimum(e[:,0],e[:,1])*N+np.maximum(e[:,0],e[:,1]); u,ix,cn=np.unique(k,return_index=True,return_counts=True)
    be=e[ix[cn==1]]; print(out,'boundary edges',len(be))
    # silhouette smoothing
    A=sp.coo_matrix((np.ones(2*len(be)),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),shape=(N,N)).tocsr()
    deg=np.asarray(A.sum(1)).ravel(); isb=deg>0
    for _ in range(8):
        for arr in (px,pz):
            arr[isb]=.5*arr[isb]+.5*(A@arr)[isb]/deg[isb]
    top=np.c_[px,sign*ht,pz]; bot=np.c_[px,sign*bt,pz]
    V=np.r_[top,bot]
    F=[v[:,[0,1,2]],v[:,[0,2,3]], v[:,[0,2,1]]+N, v[:,[0,3,2]]+N,
       np.c_[be[:,1],be[:,0],be[:,0]+N], np.c_[be[:,1],be[:,0]+N,be[:,1]+N]]
    F=np.vstack(F); T=V[F]
    vol=np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()/6
    if vol<0: F=F[:,[0,2,1]]; T=V[F]; vol=-vol
    nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); 
    print(out,'verts',len(V),'tris',len(F),'vol cm3',round(vol/1000,1),'g solid',round(vol/1000*1.24,1),'bbox',V.min(0).round(2),V.max(0).round(2))
    a=np.zeros(len(F),dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')])); a['n']=nrm/(np.linalg.norm(nrm,axis=1,keepdims=True)+1e-12); a['v']=T.reshape(-1,9)
    with open(out,'wb') as f: f.write(b'\0'*80); f.write(np.uint32(len(F)).tobytes()); a.tofile(f)
if __name__=='__main__':
    Bot=d['Bot']
    L=np.load('laces.npz')
    def half(H,M,lace,dep,sign,name):
        lace=ni.binary_opening(lace,iterations=4)&M
        soft=lace
        Ht=np.where(soft,np.maximum(H-dep,.4),H)
        capb=np.maximum(Ht-.05,0).astype('f4')
        print(name,'sockets under lace',(lace&(Bot>0)).sum()/ (Bot>0).sum())
        solid(Ht,M,Bot,sign,f'../STL/{name}_Tan_raw.stl')
        solid(H+.01,lace,capb,sign,f'../STL/{name}_Black_raw.stl',keep_all=True,mn=.15)
    half(d['Hf'],d['Mf'],L['lf'],1.2,-1,'GloveFront')
    half(d['Hb'],d['Mb'],L['lb'],.8,1,'GloveBack')
