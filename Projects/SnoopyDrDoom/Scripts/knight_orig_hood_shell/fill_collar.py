import bpy,bmesh,numpy as np,json
from mathutils.kdtree import KDTree
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend')
P=np.load(r'C:/Users/eduar/AppData/Local/Temp/hood/collarpicks.npy')
P2=np.array(json.load(open(r'C:/Users/eduar/AppData/Local/Temp/hood/collarpicks2.json')));P2[:,0]-=200
O=bpy.data.objects['Original_DogKnight'];Fo=bpy.data.objects['TMP_HoodShell_Fixed']
me=O.data;n=len(me.vertices);co=np.empty(n*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
M=np.array(O.matrix_world);W=co@M[:3,:3].T+M[:3,3]
fm=Fo.data;fn=len(fm.vertices);fc=np.empty(fn*3);fm.vertices.foreach_get('co',fc);fc=fc.reshape(-1,3)
FM=np.array(Fo.matrix_world);FW=fc@FM[:3,:3].T+FM[:3,3];FW[:,0]-=200
kf=KDTree(fn)
for i,v in enumerate(FW):kf.insert(v,i)
kf.balance()
ko=KDTree(n)
for i,v in enumerate(W):ko.insert(v,i)
ko.balance()
print('new picks->Original d',[round(ko.find(p)[2],4) for p in P2],'->Fixed',[round(kf.find(p)[2],3) for p in P2])
A=np.vstack([P,P2])
ka=KDTree(len(A))
for i,v in enumerate(A):ka.insert(v,i)
ka.balance()
R=RAD
inreg=np.array([ka.find(w)[2]<R for w in W])
present=np.array([kf.find(w)[2]<1e-4 for w in W])
pv=np.empty(len(me.loops),dtype=np.int64);me.loops.foreach_get('vertex_index',pv)
ls=np.empty(len(me.polygons),dtype=np.int64);me.polygons.foreach_get('loop_start',ls)
lt=np.empty(len(me.polygons),dtype=np.int64);me.polygons.foreach_get('loop_total',lt)
new=[]
for s,t in zip(ls,lt):
    f=pv[s:s+t]
    if inreg[f].all() and not present[f].all(): new.append(list(f))
print('R',R,'faces to add',len(new))
if DO:
    inv=np.linalg.inv(FM)
    bm=bmesh.new();bm.from_mesh(fm);BV=list(bm.verts);vmap={}
    def getv(i):
        if i in vmap:return vmap[i]
        _,j,d=kf.find(W[i])
        if d<1e-4:v=BV[j]
        else:
            w=W[i].copy();w[0]+=200;v=bm.verts.new(inv[:3,:3]@w+inv[:3,3])
        vmap[i]=v;return v
    a=0;dup=0
    for f in new:
        try:bm.faces.new([getv(i) for i in f]);a+=1
        except ValueError:dup+=1
    bm.normal_update();bm.to_mesh(fm);bm.free();fm.update()
    print('added',a,'dup',dup,'verts',len(fm.vertices))
