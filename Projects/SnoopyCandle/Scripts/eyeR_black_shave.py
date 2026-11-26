import bpy, bmesh, numpy as np
from mathutils import Vector as V2
from mathutils.geometry import delaunay_2d_cdt
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
TOFF=0.15; CAP=15.0
eye=bpy.data.objects['EyeR']; col=eye.users_collection[0]
Minv=np.array(bpy.data.objects['PlushDog'].matrix_world.inverted())
f=np.load(P+r"\eye_split_R.npz"); O,e1,e2,n=f['O'],f['e1'],f['e2'],f['n']
# --- black shell copy (read-only from edit mesh)
src=bmesh.from_edit_mesh(eye.data) if eye.mode=='EDIT' else None
bm=src.copy() if src else bmesh.new()
if not src: bm.from_mesh(eye.data)
bm.verts.ensure_lookup_table()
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
cnt=np.bincount(isl); blk=int(np.argmax(cnt))   # black=16868 > white
bmesh.ops.delete(bm,geom=[v for v in bm.verts if isl[v.index]!=blk],context='VERTS')
for o in [o for o in bpy.data.objects if o.name in('EyeR_black','_capR')]:
    m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
me=bpy.data.meshes.new('EyeR_black'); bm.to_mesh(me); bm.free()
ob=bpy.data.objects.new('EyeR_black',me); col.objects.link(ob); ob.matrix_world=eye.matrix_world
# --- cap cutter: footprint = eye oval, bottom = dome+TOFF, top = CAP
b=np.load(S+r"\domebuild_R2.npz"); ring,inner=b['ring'],b['inner']; R=len(ring); hmap=np.r_[b['hr'],b['hi']]
pts=[V2((float(a),float(q))) for a,q in np.vstack([ring,inner])]
vo,eo,fo,ovo,oeo,ofo=delaunay_2d_cdt(pts,[(i,(i+1)%R) for i in range(R)],[list(range(R))],1,1e-6)
uv=np.array([tuple(p) for p in vo]); Nv=len(uv); sidx=[o[0] for o in ovo]; h=hmap[sidx]+TOFF
ridx=np.zeros(R,int)
for i,k in enumerate(sidx):
    if k<R: ridx[k]=i
P2=O+np.outer(uv[:,0],e1)+np.outer(uv[:,1],e2)
Vw=np.vstack([P2+h[:,None]*n,P2+CAP*n]); Vl=(Minv[:3,:3]@Vw.T).T+Minv[:3,3]
F=[list(t) for t in fo]+[[i+Nv for i in t[::-1]] for t in fo]+[[ridx[i],ridx[(i+1)%R],ridx[(i+1)%R]+Nv,ridx[i]+Nv] for i in range(R)]
cm=bpy.data.meshes.new('_capR'); cm.from_pydata(Vl.tolist(),[],F)
b2=bmesh.new(); b2.from_mesh(cm); bmesh.ops.recalc_face_normals(b2,faces=b2.faces); b2.to_mesh(cm); b2.free()
cap=bpy.data.objects.new('_capR',cm); col.objects.link(cap); cap.matrix_world=eye.matrix_world; cap.hide_set(True)
def stats(o):
    q=bmesh.new(); q.from_mesh(o.data); r=(len(q.verts),sum(1 for e in q.edges if not e.is_manifold),q.calc_volume(signed=True)*231.66612**3); q.free(); return r
print('black before',stats(ob),'cap',stats(cap))
md=ob.modifiers.new('b','BOOLEAN'); md.operation='INTERSECT'; md.object=cap; md.solver='MANIFOLD'
dg=bpy.context.evaluated_depsgraph_get(); new=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
old=ob.data; ob.modifiers.clear(); ob.data=new; assert ob.data==new; bpy.data.meshes.remove(old); new.name='EyeR_black'
# islands report + drop specks < 0.05 mm3
q=bmesh.new(); q.from_mesh(new); q.verts.ensure_lookup_table(); seen=set(); parts=[]
for v in q.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); cc=[v]
    while st:
        u=st.pop()
        for e in u.link_edges:
            w=e.other_vert(u)
            if w.index not in seen: seen.add(w.index); st.append(w); cc.append(w)
    fs={fc for vv in cc for fc in vv.link_faces}
    vol=abs(sum(fc.verts[0].co.dot(fc.verts[1].co.cross(fc.verts[2].co)) for fc in fs for _ in [0] if len(fc.verts)>=3))/6*231.66612**3
    parts.append((vol,cc))
parts.sort(key=lambda t:-t[0]); print('islands mm3',[round(p[0],2) for p in parts][:12], 'n',len(parts))
drop=[v for vol,cc in parts if vol<0.05 for v in cc]
bmesh.ops.delete(q,geom=drop,context='VERTS'); q.to_mesh(new); q.free()
bpy.data.objects.remove(cap); bpy.data.meshes.remove(cm)
ob.matrix_world=__import__('mathutils').Matrix.Translation((50,0,0))@eye.matrix_world
print('black after',stats(ob))
