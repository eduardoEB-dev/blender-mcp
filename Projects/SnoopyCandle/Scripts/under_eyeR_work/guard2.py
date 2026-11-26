# reverse guard: eye-join verts must not end up inside the head. Shrink nearby rim/wall moves until fixed.
import pickle; from lib2 import *
from wind import winding
from scipy.spatial import cKDTree
D,V0,PL=load_head(apply_move=False); c0,ax,b1,b2,R=frame()
Mv=dict(np.load(SD+'rimmove.npz')); idx,pos=Mv['idx'],Mv['pos'].copy(); disp=pos-V0[idx]
P=pickle.load(open(SD+'patch_f.pkl','rb')); Zs=set(P['Z'].tolist())
TK=[]
for i,f in enumerate(PL):
    if i in Zs: continue
    for j in range(1,len(f)-1): TK.append((f[0],f[j],f[j+1]))
TK=np.array(TK); nV=len(V0)
TB=[]
for f in PL:
    for j in range(1,len(f)-1): TB.append((f[0],f[j],f[j+1]))
TB=np.array(TB)
ev=D['v3']; kdP=cKDTree(P['NP']); d,_=kdP.query(ev); Q=ev[d<4]
wb=winding(Q,V0,TB,chunk=1500)>0.5
def check(scale):
    V=V0.copy(); V[idx]=V0[idx]+disp*scale[:,None]
    V2=np.vstack([V,P['EBV'].reshape(-1,3),P['NP']]); TR=np.vstack([TK,P['T']])
    return winding(Q,V2,TR,chunk=1500)>0.5
scale=np.ones(len(idx))
for it in range(6):
    wr=check(scale); bad=wr&~wb
    print('iter',it,'eye verts newly inside head',bad.sum())
    if not bad.any(): break
    th,rho,h,_=polar(Q[bad],c0,ax,b1,b2,R); print('   at theta',sorted(set(np.round(th).astype(int).tolist()))[:12])
    near=cKDTree(V0[idx]).query_ball_point(Q[bad],0.6)
    hit=set(j for l in near for j in l); scale[list(hit)]*=0.0
    print('   zeroed moves of',len(hit),'verts')
pos=V0[idx]+disp*scale[:,None]; np.savez(SD+'rimmove.npz',idx=idx,pos=pos)
print('kept moving',(scale>0).sum(),'of',len(idx))
