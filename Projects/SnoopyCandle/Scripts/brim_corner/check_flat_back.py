import numpy as np,sys,os
d=os.path.dirname(os.path.abspath(sys.argv[0]))
n=np.array([-.5547,.832,0]); n/=np.linalg.norm(n)
for f in sys.argv[1:]:
    z=np.load(f"{d}/{f}.npz"); c,t=z["c"].copy(),z["t"]
    if c[:,0].max()>580: c-=np.array([36.5329,-37.209-.4311,2.7465])
    p=c[t]; cr=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); A=np.linalg.norm(cr,axis=1)/2; N=cr/(2*A[:,None]+1e-15); g=p.mean(1)
    m=(N@n>.99)&(abs(g@n+265.6)<.6); w=A[m]; q=g[m]
    for _ in range(8):
        mu=(q*w[:,None]).sum(0)/w.sum(); C=((q-mu)*w[:,None]).T@(q-mu); nn=np.linalg.eigh(C)[1][:,0]; nn*=np.sign(nn@n); r=(q-mu)@nn; w=A[m]/(1+(r/.02)**2)
    d0=mu@nn; r=g@nn-d0; print("==",f,"n",nn.round(5),"d",d0.round(4))
    k=(N@nn>.95)&(abs(r)<1.5); H,e=np.histogram(r[k],[-1.5,-.5,-.2,-.1,-.05,-.02,.02,.05,.1,.2,.5,1.5],weights=A[k]); print("  area by offset",list(zip(e[:-1].round(2).tolist(),H.round(1).tolist())))
    s=c@nn-d0; T=np.array([-nn[1],nn[0],0]); T/=np.linalg.norm(T); x=c@T
    for h in(.03,.1,.3): b=s>h; print("  verts behind >",h,b.sum(),"max",s.max().round(3), (x[b].min().round(1),x[b].max().round(1),c[b,2].min().round(1),c[b,2].max().round(1)) if b.any() else "")
