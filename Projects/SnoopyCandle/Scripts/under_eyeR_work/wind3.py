import pickle; from lib2 import *
from wind import winding, tris_of
D,V0,PL=load_head(apply_move=False); c0,ax,b1,b2,R=frame()
Mv=np.load(SD+'rimmove.npz'); P=pickle.load(open(SD+'patch_f.pkl','rb'))
for k,nm in ((3,'join'),(4,'dome')):
    ev,ET=tris_of(D,k)
    w0=winding(V0[Mv['idx']],ev,ET); w1=winding(Mv['pos'],ev,ET); wn=winding(P['NP'],ev,ET)
    print('%s: moved rim/wall verts inside  before %d  after %d  (newly inside %d, newly outside %d) | new patch verts inside %d'%(nm,(w0>0.5).sum(),(w1>0.5).sum(),((w1>0.5)&(w0<=0.5)).sum(),((w0>0.5)&(w1<=0.5)).sum(),(wn>0.5).sum()))
    ni=np.nonzero((w1>0.5)&(w0<=0.5))[0]
    if len(ni):
        from scipy.spatial import cKDTree
        kd=cKDTree(ev); d,_=kd.query(Mv['pos'][ni]); th,rho,h,_=polar(Mv['pos'][ni],c0,ax,b1,b2,R)
        print('   newly inside: depth~(nearest eye vert) max %.3f'%d.max(), 'theta',np.round(th,0).astype(int).tolist()[:15])
