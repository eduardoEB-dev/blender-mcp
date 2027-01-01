import numpy as np,collections,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
d=np.load('h5_reg.npz');V=d['V'];T=d['T'];P=np.array(eval(open('h5_picks.txt').read()))
E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);u,cn=np.unique(E,axis=0,return_counts=True)
c=np.array([409.5,3.0,94.0]);m=np.linalg.norm(V[u[:,0]]-c,axis=1)<9
fig,ax=plt.subplots(1,3,figsize=(21,8))
for a,(i,j) in zip(ax,[(0,1),(1,2),(0,2)]):
    k=np.linalg.norm(V[T].mean(1)-c,axis=1)<9
    for t in T[k]:a.fill(V[t][:,i],V[t][:,j],fc='0.85',ec='0.65',lw=0.2,alpha=0.5)
    for col,mm in (('r',cn==1),('b',cn>2)):
        for p,q in u[mm&m]:a.plot(V[[p,q]][:,i],V[[p,q]][:,j],col+'-',lw=1.5)
    a.plot(P[:,i],P[:,j],'g.',ms=8);a.set_aspect('equal');a.set_title('xyz'[i]+'xyz'[j])
plt.tight_layout();plt.savefig('h5_p1.png',dpi=80)
