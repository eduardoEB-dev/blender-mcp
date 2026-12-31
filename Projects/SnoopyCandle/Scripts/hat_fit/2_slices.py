from sl import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
P=["Head","EarL","EarR","Hat","Brim","Cuff"]; M={k:load(k) for k in P}
G={k:np.array([ras(*M[k],z) for z in ZS]) for k in P}
np.savez_compressed("G.npz",**G)
print("static overlap mm3 (grid)"); 
for a in P[:3]:
    for b in P[3:]:
        o=G[a]&G[b]; s=o.sum()*R*R*.25
        if s>0: 
            i=np.argwhere(o); print(a,b,round(s,2),"z",ZS[i[:,0].min()],ZS[i[:,0].max()],"x",X0+i[:,2].min()*R,X0+i[:,2].max()*R,"y",Y0+i[:,1].min()*R,Y0+i[:,1].max()*R)
# area by z
for j,z in enumerate(ZS):
    if j%2==0: print(z,{k:int(G[k][j].sum()*R*R) for k in P})
C=dict(Head=(.55,.75,1),EarL=(0,0,0),EarR=(0,0,0),Hat=(.6,.35,.1),Brim=(.2,.7,.2),Cuff=(1,.7,.4))
f,a=plt.subplots(2,3,figsize=(27,17))
for x,z in zip(a.flat,(260.1,261.6,263.1,264.4,265.4,266.6)):
    j=np.abs(ZS-z).argmin(); im=np.ones((NY,NX,3))
    for k in P: im[G[k][j]]=C[k]
    x.imshow(im[::2,::2],origin="lower",extent=(X0,X1,Y0,Y1)); x.set_title(f"z={ZS[j]}")
plt.tight_layout(); plt.savefig("a1.png",dpi=60)
