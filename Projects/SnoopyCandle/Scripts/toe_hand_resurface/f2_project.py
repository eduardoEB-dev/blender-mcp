"""feet 2/4 (Blender): belly points > 7.5 mm from the fold -> nearest point on the approved smooth belly"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; C=bpy.context; ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
z=np.load("feet_f1.npz"); O=np.load("orig.npz"); X=z["X"].copy(); P=z["P"]; belly=z["belly"]; d=z["d"]; tail=z["tail"]
V=[];F=[];n=0
for k in("V5_Body","V5_PlushFeet"):
    q=np.load("cur_"+k+".npz"); c,t=q["c"],q["t"]; v=c[t]; f=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); keep=(v[:,:,2].min(1)<70)&~((abs(v[:,:,2]-45)<3e-3).all(1)); V.append(c); F.append(t[keep]+n); n+=len(c)
V=np.concatenate(V); F=np.concatenate(F); T=BVHTree.FromPolygons(V.tolist(),F.tolist())
I=np.where((belly|tail)&(P[:,2]<56)&((d>7.5)|tail|(P[:,2]>42.5)))[0]; H=X.copy()
for i in I: H[i]=np.array(T.find_nearest(Vector(X[i]))[0])
np.savez("feet_f2.npz",H=H,I=I); print("[ projected",len(I)); sys.exit()
