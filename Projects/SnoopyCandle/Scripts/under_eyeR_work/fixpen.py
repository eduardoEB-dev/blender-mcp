# lower patch fill locally where eye-join verts end up inside the head (vs checkpoint)
import pickle; from lib2 import *
from wind import winding
from scipy.spatial import cKDTree
D,V0,PL=load_head(apply_move=False); _,V,_=load_head(); c0,ax,b1,b2,R=frame()
P=pickle.load(open(SD+'patch_f.pkl','rb')); Zs=set(P['Z'].tolist()); nB=len(V)+len(P['EBV'])
TB=[];TK=[]
for i,f in enumerate(PL):
    for j in range(1,len(f)-1):
        t=(f[0],f[j],f[j+1]); TB.append(t)
        if i not in Zs: TK.append(t)
TB=np.array(TB); TR=np.vstack([np.array(TK),P['T']])
ev=D['v3']; d,_=cKDTree(P['NP']).query(ev); Q=ev[d<2.0]
w0=winding(Q,V0,TB,chunk=1500)>0.5
NP=P['NP'].copy(); kdN=cKDTree(NP)
for it in range(20):
    V2=np.vstack([V,P['EBV'].reshape(-1,3),NP]); bad=(winding(Q,V2,TR,chunk=1500)>0.5)&~w0
    print('iter',it,'eye verts newly inside head',bad.sum())
    if not bad.any(): break
    for e in Q[bad]:
        for k in kdN.query_ball_point(e,0.7):
            dist=np.linalg.norm(NP[k]-e); NP[k]-=ax*0.03*(1-dist/0.7)
dm=np.linalg.norm(NP-P['NP'],axis=1); print('patch verts lowered',(dm>1e-6).sum(),'max %.3f'%dm.max())
P['NP']=NP; pickle.dump(P,open(SD+'patch_f.pkl','wb'))
