import bpy,numpy as np
from mathutils.kdtree import KDTree
og=bpy.data.objects['Original_DogKnight'];fx=bpy.data.objects['TMP_HoodShell_Fixed']
print('colls',[c.name for c in og.users_collection],og.mode,'scales',og.scale[:],fx.scale[:],'loc',og.location[:],fx.location[:],'rot',og.rotation_euler[:],fx.rotation_euler[:])
def W(o):
    V=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',V);M=np.array(o.matrix_world);return V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
A=W(og)-[200,0,0];B=W(fx)-[400,0,0]
kd=KDTree(len(B))
for i,p in enumerate(B):kd.insert(p,i)
kd.balance()
dA=np.array([kd.find(p)[2] for p in A])
kd2=KDTree(len(A))
for i,p in enumerate(A):kd2.insert(p,i)
kd2.balance()
dB=np.array([kd2.find(p)[2] for p in B])
print('Original',len(A),'Fixed',len(B))
for nm,X,d in(('orig not in fixed',A,dA),('fixed not in orig',B,dB)):
    m=d>1e-3;print(nm,m.sum(),'bbox',X[m].min(0).round(1).tolist() if m.any() else '',X[m].max(0).round(1).tolist() if m.any() else '','zmin',np.percentile(X[m,2],[0,1,50]).round(1).tolist() if m.any() else '')
print('orig z range',A[:,2].min().round(1),A[:,2].max().round(1))
for nm,X in(('orig',A),('fixed',B)):
    m=X[:,2]>90;print(nm,'z>90 bbox',X[m].min(0).round(1).tolist(),X[m].max(0).round(1).tolist(),'y>32 count',(X[m][:,1]>32).sum())
