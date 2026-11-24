import numpy as np, scipy.sparse as sp, pyamg, time
f=np.load('field_0.3.npz'); ins=f['inside']; dA=f['dA']; dB=f['dB']; lo=f['lo']; h=float(f['h']); sh=ins.shape
bval=(dA<dB).astype(np.float64)          # outside: 1 near head skin, 0 near hood
# box faces inside solid -> 0 (rest of body)
U=np.where(ins,np.nan,bval)
for ax in range(3):
    for side in (0,-1):
        sl=[slice(None)]*3; sl[ax]=side; sl=tuple(sl)
        m=ins[sl]; tmp=U[sl]; tmp[m]=0.0; U[sl]=tmp
unk=ins.copy()
for ax in range(3):
    for side in (0,-1):
        sl=[slice(None)]*3; sl[ax]=side; unk[tuple(sl)]=False
idx=-np.ones(sh,np.int64); n=unk.sum(); idx[unk]=np.arange(n); print('unknowns',n)
rows=[];cols=[];b=np.zeros(n); diag=np.zeros(n)
I=np.argwhere(unk); me=idx[unk]
for ax in range(3):
    for d in (-1,1):
        J=I.copy(); J[:,ax]+=d
        nb=idx[J[:,0],J[:,1],J[:,2]]; isu=nb>=0
        diag+=1
        rows.append(me[isu]); cols.append(nb[isu])
        bv=U[J[~isu,0],J[~isu,1],J[~isu,2]]; np.add.at(b,me[~isu],bv)
r=np.concatenate(rows); c=np.concatenate(cols)
A=sp.csr_matrix((np.r_[diag,-np.ones(len(r))],(np.r_[np.arange(n),r],np.r_[np.arange(n),c])),shape=(n,n))
t=time.time(); ml=pyamg.smoothed_aggregation_solver(A,symmetry='symmetric'); res=[]
x=ml.solve(b,tol=1e-8,residuals=res,accel='cg'); print('solve',round(time.time()-t,1),'s iters',len(res),'res',res[-1])
U[unk]=x
np.save('U.npy',U.astype(np.float32)); print('u range',np.nanmin(U),np.nanmax(U))
