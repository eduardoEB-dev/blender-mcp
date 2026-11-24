import bpy, numpy as np, sys, bmesh
a=sys.argv[sys.argv.index('--')+1:]; S=a[0]; VOX=float(a[1]); T=float(a[2]); OUT=a[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load(S+'/earl_remesh.npz'); V,F=d['V'],d['F']
K=np.load(S+'/keys.npy')+np.array([40,0,0])
def mk(nm,V,F):
    me=bpy.data.meshes.new(nm); me.from_pydata(np.asarray(V).tolist(),[],np.asarray(F).tolist()); me.update()
    o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); return o
ob=mk('E',V,F); bpy.context.view_layer.objects.active=ob
m=ob.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=VOX; bpy.ops.object.modifier_apply(modifier='r')
bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
me=ob.data; n=len(me.vertices); P=np.empty(n*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)
ev=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',ev); ev=ev.reshape(-1,2)
deg=np.bincount(ev.ravel(),minlength=n).astype(float)
def L(X):
    acc=np.zeros_like(X); np.add.at(acc,ev[:,0],X[ev[:,1]]); np.add.at(acc,ev[:,1],X[ev[:,0]]); return deg[:,None]*X-acc
A=lambda Y: Y+T*L(Y)
X=P.copy(); r=P-A(X); p=r.copy(); rs=(r*r).sum(0)
for k in range(5000):
    Ap=A(p); al=rs/((p*Ap).sum(0)); X+=al*p; r-=al*Ap; rn=(r*r).sum(0)
    if np.sqrt(rn.max())<1e-6: break
    p=r+(rn/rs)*p; rs=rn
me.vertices.foreach_set('co',X.ravel()); me.update()
bm=bmesh.new(); bm.from_mesh(me); v0=bm.calc_volume(signed=True); bm.normal_update(); N=np.array([v.normal for v in bm.verts]); bm.free()
me.calc_loop_triangles(); area=sum(t.area for t in me.loop_triangles)
# source volume without pockets ~ src + 2 pocket volumes
srcv=6854.9+2*6*6*3.2; off=(srcv-v0)/area; X=X+N*off
me.vertices.foreach_set('co',X.ravel()); me.update()
print("cg",k,"off",round(off,3),"dev p95/max",np.percentile(np.linalg.norm(X-P,axis=1),95).round(3),np.linalg.norm(X-P,axis=1).max().round(3))
# pocket cutters: key boxes resized 5.7->6.0, 6.2->6.4
bf=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
for j,k8 in enumerate(K):
    c=k8.mean(0); ax=[k8[1]-k8[0],k8[2]-k8[0],k8[4]-k8[0]]
    lens=[np.linalg.norm(x) for x in ax]
    Vn=[]
    for v in k8:
        lv=v-c; out=c.copy()
        for x,l in zip(ax,lens):
            u=x/l; t=lv@u; tgt=6.4 if l>6 else 6.0; out=out+u*t*tgt/l
        Vn.append(out)
    if j==0: print("key lens",np.round(lens,2))
    cu=mk('K%d'%j,Vn,bf)
    bm=bmesh.new(); bm.from_mesh(cu.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(cu.data); bm.free()
    b=ob.modifiers.new('b','BOOLEAN'); b.operation='DIFFERENCE'; b.object=cu; b.solver='EXACT'
    bpy.ops.object.modifier_apply(modifier='b')
me=ob.data; bm=bmesh.new(); bm.from_mesh(me)
bad=sum(1 for e in bm.edges if not e.is_manifold); vol=bm.calc_volume(signed=True); bm.free()
me.calc_loop_triangles(); mt=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',mt)
Vo=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',Vo)
print("verts",len(me.vertices),"tris",len(mt)//3,"bad",bad,"vol",round(vol,1))
np.savez(S+'/'+OUT,V=Vo.reshape(-1,3),F=mt.reshape(-1,3))
