import pickle; from lib2 import *
from wind import winding, tris_of
from scipy.spatial import cKDTree
D,V0,PL=load_head(apply_move=False); _,V,_=load_head(); c0,ax,b1,b2,R=frame(); P=pickle.load(open(SD+'patch_f.pkl','rb'))
Zs=set(P['Z'].tolist())
TB=[]; TK=[]
for i,f in enumerate(PL):
    for j in range(1,len(f)-1):
        t=(f[0],f[j],f[j+1]); TB.append(t)
        if i not in Zs: TK.append(t)
TB=np.array(TB); V2=np.vstack([V,P['EBV'],P['NP']]); TR=np.vstack([np.array(TK),P['T']])
kd=cKDTree(P['NP'])
for k,nm in ((3,'join'),(4,'dome')):
    ev=D['v%d'%k]; d,_=kd.query(ev); Q=ev[d<4]
    wb=winding(Q,V0,TB,chunk=1500); wr=winding(Q,V2,TR,chunk=1500)
    print(nm,'eye verts within 4mm of patch',len(Q),'inside head: checkpoint',(wb>0.5).sum(),'repair',(wr>0.5).sum(),'| winding ranges',wb.min().round(3),wb.max().round(3),wr.min().round(3),wr.max().round(3))
