import numpy as np,collections,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
d=np.load('h4_reg.npz');V=d['V'];T=d['T']
E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);u,cn=np.unique(E,axis=0,return_counts=True)
c=np.array([423.5,20.5,96.6]);b=u[cn==1];b=b[np.linalg.norm(V[b[:,0]]-c,axis=1)<8]
P=np.array([[419.2587,23.6919,96.0024],[422.4674,22.0966,96.4836],[421.7359,23.5838,96.5345],[426.6898,17.8878,96.8299],[427.2294,20.4622,97.2724]])
# local normal via PCA of nearby verts
nv=np.unique(T[np.linalg.norm(V[T].mean(1)-c,axis=1)<10]);X=V[nv]-V[nv].mean(0);_,_,vt=np.linalg.svd(X,full_matrices=False);n=vt[2];e1=vt[0];e2=vt[1]
print('normal',n.round(3))
fig,ax=plt.subplots(1,2,figsize=(16,8))
k=np.linalg.norm(V[T].mean(1)-c,axis=1)<9
for t in T[k]:
    q=V[t]-c;ax[0].fill(q@e1,q@e2,fc='0.85',ec='0.6',lw=0.2)
for a,bb in b:
    q=V[[a,bb]]-c;ax[0].plot(q@e1,q@e2,'r-',lw=1.5)
q=P-c;ax[0].plot(q@e1,q@e2,'bo')
ax[0].set_aspect('equal')
# height off plane along boundary
bv=np.unique(b);q=V[bv]-c;sc=ax[1].scatter(q@e1,q@e2,c=q@n,cmap='jet');plt.colorbar(sc);ax[1].set_aspect('equal')
plt.savefig('h4_p1.png',dpi=90)
