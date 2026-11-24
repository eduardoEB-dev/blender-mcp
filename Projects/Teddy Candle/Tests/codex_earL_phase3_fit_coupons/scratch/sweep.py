from shapely import box as boxes
from shapely.strtree import STRtree
import numpy as np

def events(x,f,y,g,travel):
    a,b=x[f],y[g]
    low,high=a.min(1),a.max(1)
    lo,hi=b.min(1),b.max(1)
    p=boxes(low[:,0]-1e-8,low[:,1]-1e-8,high[:,0]+1e-8,high[:,1]+1e-8)
    q=boxes(lo[:,0],lo[:,1],hi[:,0],hi[:,1])
    i,k=STRtree(q).query(p)
    use=(low[i,2]-travel<=hi[k,2]+1e-8)&(high[i,2]>=lo[k,2]-1e-8)
    i,k=i[use],k[use]
    found=[]
    for start in range(0,len(i),10000):
        rows=i[start:start+10000]; cols=k[start:start+10000]
        aa,bb=a[rows],b[cols]
        ae=np.roll(aa,-1,axis=1)-aa
        be=np.roll(bb,-1,axis=1)-bb
        an=np.cross(ae[:,0],ae[:,1]); bn=np.cross(be[:,0],be[:,1])
        normals=np.concatenate((an[:,None],bn[:,None],
            np.cross(ae[:,:,None],be[:,None]).reshape(-1,9,3),
            np.cross(an[:,None],ae),np.cross(bn[:,None],be)),axis=1)
        m=np.linalg.norm(normals,axis=2)
        normals/=np.where(m>1e-15,m,1)[:,:,None]
        pa=np.einsum('ijk,ilk->ijl',normals,aa)
        pb=np.einsum('ijk,ilk->ijl',normals,bb)
        lower=pb.min(2)-pa.max(2)
        upper=pb.max(2)-pa.min(2)
        dz=-normals[:,:,2]
        moving=abs(dz)>1e-12
        speed=np.where(moving,dz,1)
        t1=lower/speed; t2=upper/speed
        enter=np.maximum(0,np.where(moving,np.minimum(t1,t2),-np.inf).max(1))
        leave=np.minimum(travel,np.where(moving,np.maximum(t1,t2),np.inf).min(1))
        invalid=np.any(~moving&((lower>1e-8)|(upper<-1e-8)),axis=1)
        for use in np.flatnonzero(~invalid & (enter<=leave+1e-8)):
            found.append((int(rows[use]),int(cols[use]),float(enter[use]),float(leave[use])))
    return found


