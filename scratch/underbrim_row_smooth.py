# Under-brim hat bottom edge row smooth (2026-11-16). Taubin smooth within R mm of user row, z>ZLOCK fixed.
import bpy, numpy as np, json, math
from mathutils import Vector
from mathutils.kdtree import KDTree
P=[[239.84010314941406,-59.88035583496094,262.7193603515625],[240.08627319335938,-59.83150100708008,262.72406005859375],[240.33660888671875,-59.808876037597656,262.7289123535156],[240.58668518066406,-59.7899055480957,262.7337341308594],[240.836669921875,-59.773590087890625,262.7386169433594],[241.08660888671875,-59.75926208496094,262.74346923828125],[241.3365020751953,-59.746280670166016,262.74835205078125],[241.5862579345703,-59.73432159423828,262.7532043457031],[241.83517456054688,-59.724029541015625,262.7580261230469],[241.83676147460938,-59.61766052246094,262.7578430175781],[242.0856475830078,-59.617431640625,262.7627258300781],[242.32754516601562,-59.60985565185547,262.7674255371094],[242.58197021484375,-59.536922454833984,262.77227783203125],[242.8340301513672,-59.50288009643555,262.7771301269531],[243.0849151611328,-59.48271179199219,262.781982421875],[243.3351593017578,-59.46829605102539,262.786865234375],[243.5848388671875,-59.456790924072266,262.7917175292969],[243.77609252929688,-59.44975662231445,262.7954406738281],[243.84913635253906,-59.372413635253906,262.7967224121094],[244.09820556640625,-59.36615753173828,262.8016052246094],[244.19154357910156,-59.161231994628906,262.8030090332031],[244.3087158203125,-59.0926513671875,262.8051452636719],[244.58702087402344,-59.10590362548828,262.8105773925781],[244.83621215820312,-59.10497283935547,262.8154602050781],[245.0853271484375,-59.10414123535156,262.8203430175781],[245.33331298828125,-59.10488510131836,262.8251953125],[245.58682250976562,-59.11860656738281,262.8301696777344]]
import sys
R=2.5; ZLOCK=265.0; CAP=0.3; IT=120
P=np.array(P)
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
obj=bpy.data.objects['_SC_Rest_Rebuild']
if obj.mode!='OBJECT':
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.mode_set(mode='OBJECT')
assert obj.mode=='OBJECT'
me=obj.data; n=len(me.vertices)
bk=bpy.data.objects.get('hat_BEFORE_UNDERBRIM_SMOOTH')
if bk:  # rerun-safe: start from backup
    assert len(bk.data.vertices)==n
    t=np.empty(n*3);bk.data.vertices.foreach_get('co',t);me.vertices.foreach_set('co',t);me.update()
a=np.empty(n*3);me.vertices.foreach_get('co',a);a=a.reshape(-1,3)
m=np.array(obj.matrix_world); W=a@m[:3,:3].T+m[:3,3]
k=KDTree(len(P)); [k.insert(Vector(p),i) for i,p in enumerate(P)]; k.balance()
box=np.where(np.all((W>=P.min(0)-R-.5)&(W<=P.max(0)+R+.5),axis=1))[0]
d=np.full(n,99.)
for i in box: d[i]=k.find(Vector(W[i]))[2]
assert d.min()<0.01,'row not found'
w=np.clip(1-d/R,0,1); w=w*w*(3-2*w); w[W[:,2]>ZLOCK]=0
ids=np.where(w>0)[0]
if bpy.data.objects.get('hat_BEFORE_UNDERBRIM_SMOOTH') is None:
    b=obj.copy(); b.data=me.copy(); b.name='hat_BEFORE_UNDERBRIM_SMOOTH'
    for c in obj.users_collection: c.objects.link(b)
    b.hide_set(True); b.hide_render=True
E=np.empty(len(me.edges)*2,dtype=np.int64); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
E=E[np.any(w[E]>0,axis=1)]; cnt=np.bincount(E.ravel(),minlength=n).astype(float)
def lap(X):
    s=np.zeros((n,3)); np.add.at(s,E[:,0],X[E[:,1]]); np.add.at(s,E[:,1],X[E[:,0]])
    return s[ids]/cnt[ids,None]-X[ids]
def rough(X): return float(np.linalg.norm(lap(X)[w[ids]>0.5],axis=1).mean())
O=W.copy(); r0=rough(W)
for _ in range(IT):
    for f in (0.6,-0.63):
        W[ids]+=f*w[ids,None]*lap(W)
    off=W[ids]-O[ids]; L=np.linalg.norm(off,axis=1)
    W[ids]=O[ids]+off*np.minimum(1,CAP/np.maximum(L,1e-12))[:,None]
mv=np.linalg.norm(W-O,axis=1)
inv=np.linalg.inv(m); a[ids]=W[ids]@inv[:3,:3].T+inv[:3,3]
me.vertices.foreach_set('co',a.ravel()); me.update()
# row radial wiggle about candle ctr
c=np.array([234.30,2.69]); rowi=[k2 for k2 in ids if d[k2]<0.01]
def wig(X):
    t=np.arctan2(X[rowi,1]-c[1],X[rowi,0]-c[0]); r=np.hypot(X[rowi,0]-c[0],X[rowi,1]-c[1]); return float(np.abs(r-np.polyval(np.polyfit(t,r,2),t)).max())
print(json.dumps({'affected':int(len(ids)),'moved>1e-6':int((mv>1e-6).sum()),'max_move':float(mv.max()),'max_z_moved':float(O[mv>1e-6,2].max()),'roughness_before':r0,'roughness_after':rough(W),'row_wiggle_before':wig(O),'row_wiggle_after':wig(W),'saved':False}))
