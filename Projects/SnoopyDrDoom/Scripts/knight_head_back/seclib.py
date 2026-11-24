import numpy as np
def section(v,t,n,d):
    s=v@n-d; st=s[t]; tri=v[t]
    segs=[]
    for a,b,c in ((0,1,2),(1,2,0),(2,0,1)):
        pass
    sgn=st>0
    m=(sgn.any(1))&(~sgn.all(1))
    tri=tri[m]; st=st[m]
    out=[]
    for i in range(3):
        j=(i+1)%3
        cr=(st[:,i]>0)!=(st[:,j]>0)
        w=st[:,i]/(st[:,i]-st[:,j]+1e-30)
        p=tri[:,i]+(tri[:,j]-tri[:,i])*w[:,None]
        out.append((cr,p))
    segs=[]
    P=np.full((len(tri),2,3),np.nan); k=np.zeros(len(tri),int)
    for cr,p in out:
        idx=np.where(cr)[0]
        P[idx,k[idx]]=p[idx]; k[idx]+=1
    return P[k==2]
