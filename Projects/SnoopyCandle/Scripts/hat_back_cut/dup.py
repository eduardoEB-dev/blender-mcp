import sys,numpy as np
z=np.load("new/%s_full.npz"%sys.argv[1]); v,t=z["v"],z["t"]
C=np.array([454.31,2.69]); b=np.array([np.cos(np.radians(123.5)),np.sin(np.radians(123.5)),0]); N=(b+[0,0,-1])/2**.5; O=((C@b[:2]+53.013)-285.6)/2**.5+3
def planes(name,nn,off,tol=.05):
    p=v[t]; d=np.abs(p@nn-off); k=np.where((d<tol).all(1))[0]; q=p[k]; cr=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])/2; a=cr@nn; print(name,"tris",len(k),"signed area",round(a.sum(),2),"abs area",round(np.abs(a).sum(),2),"max dev",d[k].max().round(4))
    s=a<0 if a.sum()>0 else a>0
    for i in np.where(s)[0][np.argsort(-np.abs(a[s]))[:5]]: print("   wrong way",k[i],"area",round(abs(a[i]),3),q[i].round(3).tolist(),"dev",(q[i]@nn-off).round(4))
    # near-plane tris that touch the plane with one side leaning
    m=np.where((d.min(1)<tol)&(d.max(1)>=tol)&(d.max(1)<3))[0]; cr=np.cross(p[m][:,1]-p[m][:,0],p[m][:,2]-p[m][:,0]); L=np.linalg.norm(cr,axis=1)/2; c=np.abs(cr@nn)/2/np.maximum(L,1e-12)
    j=np.where((c>.98)&(L>.5))[0]; print("   leaning",[(int(m[i]),round(L[i],2),(p[m[i]]@nn-off).round(3).tolist(),p[m[i]].round(2).tolist()) for i in j[np.argsort(-L[j])][:6]])
planes("45deg",N,O+(.2 if sys.argv[1]=="Cuff" else 0)); 
nb=np.array([-.0249,-.0162,1]); l=np.linalg.norm(nb); planes("base",nb/l,(261.0133-.0249*454)/l)
