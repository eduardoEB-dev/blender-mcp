import numpy as np
def parity_inside(v,t,o,h,shape,jit=(1.37e-4,2.71e-4)):
    """inside mask on grid o + h*idx via z-column ray parity"""
    nx,ny,nz=shape
    gx=(v[:,0]-o[0])/h+jit[0]; gy=(v[:,1]-o[1])/h+jit[1]; gz=(v[:,2]-o[2])/h
    A=np.c_[gx,gy][t]; Z=gz[t]
    i0=np.ceil(A[:,:,0].min(1)).astype(int); i1=np.floor(A[:,:,0].max(1)).astype(int)
    j0=np.ceil(A[:,:,1].min(1)).astype(int); j1=np.floor(A[:,:,1].max(1)).astype(int)
    cnt=np.zeros(shape,np.int16)
    span_i=i1-i0; span_j=j1-j0
    ok=(span_i>=0)&(span_j>=0)
    for di in range(span_i[ok].max()+1 if ok.any() else 0):
        for dj in range(span_j[ok].max()+1):
            m=ok&(span_i>=di)&(span_j>=dj)
            if not m.any(): continue
            I=i0[m]+di; J=j0[m]+dj; a=A[m]; z=Z[m]
            px,py=I.astype(float),J.astype(float)
            x0,y0=a[:,0,0],a[:,0,1]; x1,y1=a[:,1,0],a[:,1,1]; x2,y2=a[:,2,0],a[:,2,1]
            den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            with np.errstate(divide='ignore',invalid='ignore'):
                l0=((y1-y2)*(px-x2)+(x2-x1)*(py-y2))/den
                l1=((y2-y0)*(px-x2)+(x0-x2)*(py-y2))/den
            l2=1-l0-l1
            hit=(l0>=0)&(l1>=0)&(l2>=0)&(den!=0)&(I>=0)&(I<nx)&(J>=0)&(J<ny)
            zz=l0*z[:,0]+l1*z[:,1]+l2*z[:,2]
            K=np.clip(np.ceil(zz[hit]).astype(int),0,nz)
            sel=K<nz
            np.add.at(cnt,(I[hit][sel],J[hit][sel],K[sel]),1)
    return (np.cumsum(cnt,axis=2)%2).astype(bool)
def surf_samples(v,t,spacing):
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    n=np.maximum(1,np.ceil(area/(spacing**2)*2)).astype(int)
    fi=np.repeat(np.arange(len(t)),n)
    r=np.random.default_rng(1).random((len(fi),2)); fl=r.sum(1)>1; r[fl]=1-r[fl]
    p=a[fi]+(b[fi]-a[fi])*r[:,:1]+(c[fi]-a[fi])*r[:,1:]
    return np.r_[p,v],np.r_[fi,-np.ones(len(v),int)]
