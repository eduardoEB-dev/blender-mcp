import bpy, bmesh, numpy as np
from mathutils import Vector as V2, Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
TOFF=0.15; CAP=15.0; SWEEP=3.0; STEP=0.1
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
assert bpy.context.mode=='OBJECT'
eye=bpy.data.objects['EyeR']; bk=bpy.data.objects['EyeR_black']; col=eye.users_collection[0]
Minv=np.array(bpy.data.objects['PlushDog'].matrix_world.inverted())
f=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=f['O'],f['e1'],f['e2'],f['n']
nl=Minv[:3,:3]@n   # local-space vector for 1 mm along n
# black shell from EyeR
bm=bmesh.new(); bm.from_mesh(eye.data); bm.verts.ensure_lookup_table()
isl=[-1]*len(bm.verts); c=0
for v in bm.verts:
    if isl[v.index]>=0: continue
    st=[v]; isl[v.index]=c
    while st:
        u=st.pop()
        for e in u.link_edges:
            w=e.other_vert(u)
            if isl[w.index]<0: isl[w.index]=c; st.append(w)
    c+=1
blk=int(np.argmax(np.bincount(isl)))
bmesh.ops.delete(bm,geom=[v for v in bm.verts if isl[v.index]!=blk],context='VERTS')
base=bpy.data.meshes.new('_sw0'); bm.to_mesh(base); bm.free()
tc=bpy.data.collections.new('_sweep'); bpy.context.scene.collection.children.link(tc)
k=int(round(SWEEP/STEP)); objs=[]
for i in range(1,k+1):
    me=base.copy(); me.transform(Matrix.Translation(Vector(-nl*STEP*i)))
    o=bpy.data.objects.new('_sw%d'%i,me); tc.objects.link(o); o.matrix_world=bk.matrix_world; objs.append(o)
host=bpy.data.objects.new('_swh',base); col.objects.link(host); host.matrix_world=bk.matrix_world
md=host.modifiers.new('u','BOOLEAN'); md.operation='UNION'; md.operand_type='COLLECTION'; md.collection=tc; md.solver='MANIFOLD'
dg=bpy.context.evaluated_depsgraph_get(); swept=bpy.data.meshes.new_from_object(host.evaluated_get(dg))
host.modifiers.clear()
# cap cutter (oval prism above dome+TOFF)
b=np.load(S+r"\domebuild_R2.npz"); ring,inner=b['ring'],b['inner']; R=len(ring); hmap=np.r_[b['hr'],b['hi']]
pts=[V2((float(a),float(q))) for a,q in np.vstack([ring,inner])]
vo,eo,fo,ovo,oeo,ofo=delaunay_2d_cdt(pts,[(i,(i+1)%R) for i in range(R)],[list(range(R))],1,1e-6)
uv=np.array([tuple(p) for p in vo]); Nv=len(uv); sidx=[o[0] for o in ovo]; h=hmap[sidx]+TOFF
ridx=np.zeros(R,int)
for i,kk in enumerate(sidx):
    if kk<R: ridx[kk]=i
P2=O+np.outer(uv[:,0],e1)+np.outer(uv[:,1],e2)
Vw=np.vstack([P2+h[:,None]*n,P2+CAP*n]); Vl=(Minv[:3,:3]@Vw.T).T+Minv[:3,3]
F=[list(t) for t in fo]+[[i+Nv for i in t[::-1]] for t in fo]+[[ridx[i],ridx[(i+1)%R],ridx[(i+1)%R]+Nv,ridx[i]+Nv] for i in range(R)]
cm=bpy.data.meshes.new('_capR'); cm.from_pydata(Vl.tolist(),[],F)
b2=bmesh.new(); b2.from_mesh(cm); bmesh.ops.recalc_face_normals(b2,faces=b2.faces); b2.to_mesh(cm); b2.free()
cap=bpy.data.objects.new('_capR',cm); col.objects.link(cap); cap.matrix_world=bk.matrix_world
host.data=swept
md=host.modifiers.new('i','BOOLEAN'); md.operation='INTERSECT'; md.object=cap; md.solver='MANIFOLD'
dg=bpy.context.evaluated_depsgraph_get(); new=bpy.data.meshes.new_from_object(host.evaluated_get(dg))
# cleanup temps
bpy.data.objects.remove(host); bpy.data.objects.remove(cap); bpy.data.meshes.remove(cm); bpy.data.meshes.remove(swept)
for o in objs: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
bpy.data.collections.remove(tc); bpy.data.meshes.remove(base)
old=bk.data; bk.data=new; assert bk.data==new; bpy.data.meshes.remove(old); new.name='EyeR_black'
q=bmesh.new(); q.from_mesh(new); q.verts.ensure_lookup_table()
seen=set(); parts=[]
for v in q.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); cc=[v]
    while st:
        u=st.pop()
        for e in u.link_edges:
            w=e.other_vert(u)
            if w.index not in seen: seen.add(w.index); st.append(w); cc.append(w)
    parts.append(cc)
parts.sort(key=len,reverse=True)
drop=[v for cc in parts[1:] if len(cc)<50 for v in cc]
bmesh.ops.delete(q,geom=drop,context='VERTS')
bad=sum(1 for e in q.edges if not e.is_manifold); vol=q.calc_volume(signed=True)*231.66612**3
q.to_mesh(new); q.free()
print('islands',[len(p) for p in parts][:6],'dropped',len(drop),'verts',len(new.vertices),'bad',bad,'vol %.1f'%vol)
