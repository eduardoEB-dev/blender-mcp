import numpy as np,json,shapely
from pathlib import Path
W=Path('scratch/head_cluster_work/before_audit');s=np.load(W/'audit_source.npz');w=s['w'];tri=s['tri'];pairs=np.load(W/'head_nonadjacent_intersections.npy');P=w[tri];cross=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);area=np.linalg.norm(cross,axis=1)/2;normal=cross/np.maximum(2*area[:,None],1e-30);main=int(s['main']);component=s['component'];valid=(area[pairs[:,0]]>1e-5)&(area[pairs[:,1]]>1e-5)&(s['polygon'][pairs[:,0]]!=s['polygon'][pairs[:,1]]);pairs=pairs[valid];A=P[pairs[:,0]];B=P[pairs[:,1]];na=normal[pairs[:,0]];nb=normal[pairs[:,1]];db=np.einsum('ijk,ik->ij',B-A[:,0,None],na);da=np.einsum('ijk,ik->ij',A-B[:,0,None],nb);eps=1e-4;straddle=(da.min(1)<-eps)&(da.max(1)>eps)&(db.min(1)<-eps)&(db.max(1)>eps);ii=np.where(straddle)[0];AA=A[ii];BB=B[ii];DA=da[ii];DB=db[ii];direction=np.cross(na[ii],nb[ii]);direction/=np.linalg.norm(direction,axis=1)[:,None]
def intervals(T,D,L):
 z=[]
 for j,k in [(0,1),(1,2),(2,0)]:
  good=D[:,j]*D[:,k]<0;t=D[:,j]/np.where(abs(D[:,j]-D[:,k])>1e-30,D[:,j]-D[:,k],1);point=T[:,j]+t[:,None]*(T[:,k]-T[:,j]);v=np.einsum('ij,ij->i',point,L);z.append(np.where(good,v,np.nan))
 z=np.array(z).T;return np.nanmin(z,axis=1),np.nanmax(z,axis=1)
al,ah=intervals(AA,DA,direction);bl,bh=intervals(BB,DB,direction);length=np.minimum(ah,bh)-np.maximum(al,bl);hit=ii[length>eps];strict=pairs[hit]
# Coplanar area overlaps are reported separately from folds.
coplanar=(np.max(abs(da),axis=1)<eps)&(np.max(abs(db),axis=1)<eps)&(abs(np.einsum('ij,ij->i',na,nb))>.99999);cc=np.where(coplanar)[0];over=[]
for axis in [0,1,2]:
 ix=cc[np.argmax(abs(na[cc]),axis=1)==axis];axes=[i for i in range(3) if i!=axis]
 if not len(ix):continue
 pa=shapely.polygons(A[ix][:,:,axes]);pb=shapely.polygons(B[ix][:,:,axes]);areas=shapely.area(shapely.intersection(pa,pb));over.extend(ix[areas>1e-4].tolist())
copairs=pairs[over];np.savez(W/'confirmed_intersections.npz',crossings=strict,coplanar=copairs)
for label,pp in [('confirmed_crossings',strict),('coplanar_area_overlaps',copairs)]:
 print(label,len(pp),'both main',sum((component[tri[pp[:,0],0]]==main)&(component[tri[pp[:,1],0]]==main)) if len(pp) else 0)
 if len(pp):print('bounds',P[np.unique(pp)].reshape(-1,3).min(0).round(3),P[np.unique(pp)].reshape(-1,3).max(0).round(3))
