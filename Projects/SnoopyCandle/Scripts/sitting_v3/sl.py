import numpy as np
def cut(c,t,z):
    h=c[:,2][t]-z; k=(h.min(1)<0)&(h.max(1)>=0); T=t[k]; h=h[k]; S=[]
    for i,j in((0,1),(1,2),(2,0)):
        m=(h[:,i]<0)!=(h[:,j]<0); u=(h[:,i]/(h[:,i]-h[:,j]+1e-30))[:,None]; p=c[T[:,i]]*(1-u)+c[T[:,j]]*u; p[~m]=np.nan; S.append(p[:,:2])
    S=np.stack(S,1); o=np.argsort(np.isnan(S[:,:,0]),1,kind='stable')[:,:2]; return np.take_along_axis(S,o[:,:,None],1)
