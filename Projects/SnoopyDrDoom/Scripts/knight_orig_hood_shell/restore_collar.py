import bpy,bmesh,numpy as np
from mathutils.kdtree import KDTree
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend')
P=np.load(r'C:/Users/eduar/AppData/Local/Temp/hood/collarpicks.npy')
O=bpy.data.objects['Original_DogKnight'];Fo=bpy.data.objects['TMP_HoodShell_Fixed']
assert Fo.mode=='OBJECT'
me=O.data;n=len(me.vertices);co=np.empty(n*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
M=np.array(O.matrix_world);W=co@M[:3,:3].T+M[:3,3]
kd=KDTree(n)
for i,v in enumerate(W):kd.insert(v,i)
kd.balance()
pid=set()
for p in P:
    _,i,d=kd.find(p)
    if d<1e-3:pid.add(i)
# fixed shell verts in world-minus-200
fm=Fo.data;fn=len(fm.vertices);fc=np.empty(fn*3);fm.vertices.foreach_get('co',fc);fc=fc.reshape(-1,3)
FM=np.array(Fo.matrix_world);FW=fc@FM[:3,:3].T+FM[:3,3];FW[:,0]-=200
kf=KDTree(fn)
for i,v in enumerate(FW):kf.insert(v,i)
kf.balance()
present={i for i in pid if kf.find(W[i])[2]<1e-3}
faces=[list(p.vertices) for p in me.polygons if all(v in pid for v in p.vertices)]
new=[f for f in faces if not all(v in present for v in f)]
print('picked verts',len(pid),'present',len(present),'faces all-picked',len(faces),'to add',len(new))
# build into Fixed via bmesh (local coords of Fixed)
inv=np.linalg.inv(FM)
bm=bmesh.new();bm.from_mesh(fm);bm.verts.ensure_lookup_table();BV=list(bm.verts)
vmap={}
def getv(i):
    if i in vmap:return vmap[i]
    _,j,d=kf.find(W[i])
    if d<1e-4: v=BV[j]
    else:
        w=W[i].copy();w[0]+=200;l=inv[:3,:3]@w+inv[:3,3];v=bm.verts.new(l)
    vmap[i]=v;return v
added=0;dup=0
for f in new:
    vs=[getv(i) for i in f]
    try: bm.faces.new(vs);added+=1
    except ValueError: dup+=1
bm.normal_update();bm.to_mesh(fm);bm.free();fm.update()
print('added faces',added,'already existed',dup,'verts now',len(fm.vertices))
