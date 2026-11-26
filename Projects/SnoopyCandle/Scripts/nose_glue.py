import bpy, bmesh, json, re, numpy as np
from mathutils import Vector, Matrix
t=open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Parts\Nose.md").read()
P=np.array(sum([json.loads(m.group(0)) for m in re.finditer(r"\[\[.*?\]\]",t,re.S)],[]))
c=P.mean(0);u,s,vt=np.linalg.svd(P-c);n=vt[2]
if n[1]>0: n=-n
e1=vt[0]; e1=e1-n*(e1@n); e1/=np.linalg.norm(e1); e2=np.cross(n,e1)
D0=float(((P-c)@n).min())-0.1
POCK, POCK_D, CLR, SPREAD = 4.0, 3.2, 0.15, 3.5
O=bpy.data.objects["PlushDog"]; po=bpy.data.objects["_SC_Piece"]; ro=bpy.data.objects["_SC_Rest"]
assert O.mode=='OBJECT' and po and ro
out=[]
# backup piece/rest data once (rerun-safe)
for ob in (po,ro):
    k="_SC_bak_"+ob.name
    if k in bpy.data.meshes: old=ob.data; ob.data=bpy.data.meshes[k].copy(); assert ob.data!=old; bpy.data.meshes.remove(old)
    else: b=ob.data.copy(); b.name=k; b.use_fake_user=True
mv=po.location.copy(); po.location=O.location.copy()
R=Matrix(((e1[0],e2[0],n[0]),(e1[1],e2[1],n[1]),(e1[2],e2[2],n[2]))).to_4x4()
def box(center, size, name="_tmpbox"):
    bpy.ops.mesh.primitive_cube_add(size=1); b=bpy.context.active_object; b.name=name
    b.matrix_world=Matrix.Translation(Vector(center))@R@Matrix.Diagonal((*size,1)); return b
def boolean(ob,cut,op):
    m=ob.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=cut; m.solver="MANIFOLD"
    bpy.context.view_layer.update()
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); nm=bpy.data.meshes.new_from_object(ev); old=ob.data
    ob.modifiers.clear(); ob.data=nm; assert ob.data==nm; nm.name=old.name; bpy.data.meshes.remove(old)
# 1 flat back: nose = piece ∩ halfspace d>=D0
H=box(c+n*(D0+20), (60,60,40)); boolean(po,H,'INTERSECT'); bpy.data.objects.remove(H)
# 2 rest = source − nose
ro.data=O.data.copy(); boolean(ro,po,'DIFFERENCE')
# flat face extent
M=np.array(po.matrix_world); V=np.array([v.co[:] for v in po.data.vertices])@M[:3,:3].T+M[:3,3]
d=(V-c)@n; f=np.abs(d-D0)<0.02; A=(V[f]-c)@e1; B=(V[f]-c)@e2
out.append(f"D0 {D0:.2f} flat face a {A.min():.1f}..{A.max():.1f} b {B.min():.1f}..{B.max():.1f} nose height {d.max()-D0:.1f}")
ca=(A.min()+A.max())/2; cb=(B.min()+B.max())/2
# 3 keys
kc=bpy.data.collections.get("Parts") or O.users_collection[0]
for i,tt in enumerate((-1,1)):
    p=c+n*D0+e1*(ca+tt*SPREAD)+e2*cb
    for ob in (po,ro):
        x=box(p,(POCK,POCK,2*POCK_D)); boolean(ob,x,'DIFFERENCE'); bpy.data.objects.remove(x)
    nm=f"GlueKey{12+i}"
    if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
    g=box(p,(POCK-2*CLR,POCK-2*CLR,2*POCK_D-0.2),nm); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    g.data.name=nm
    for col in list(g.users_collection): col.objects.unlink(g)
    kc.objects.link(g)
    # margin to flat-face edge
    q=np.c_[A-(ca+tt*SPREAD),B-cb]; out.append(f"{nm} at {np.round(p,2).tolist()} min edge margin ~{np.min(np.maximum(np.abs(q[:,0]),np.abs(q[:,1])))-POCK/2:.2f}")
po.location=mv
for ob in (po,ro):
    b=bmesh.new(); b.from_mesh(ob.data); seen=set(); comps=[]
    for v0 in b.verts:
        if v0 in seen: continue
        st=[v0]; seen.add(v0); cmp=[]
        while st:
            q=st.pop(); cmp.append(q)
            for e in q.link_edges:
                w=e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
        comps.append(cmp)
    comps.sort(key=len); kill=[v for cm in comps[:-1] for v in cm]
    out.append(f"{ob.name} loose removed {[len(cm) for cm in comps[:-1]]}")
    bmesh.ops.delete(b,geom=kill,context='VERTS'); b.to_mesh(ob.data); b.free()
for ob in (po,ro):
    b=bmesh.new(); b.from_mesh(ob.data)
    be=sum(1 for e in b.edges if len(e.link_faces)!=2); vol=b.calc_volume()*O.scale[0]**3
    isl=0; seen=set()
    for v0 in b.verts:
        if v0 in seen: continue
        isl+=1; st=[v0]; seen.add(v0)
        while st:
            q=st.pop()
            for e in q.link_edges:
                w=e.other_vert(q)
                if w not in seen: seen.add(w); st.append(w)
    b.free(); out.append(f"{ob.name} v{len(ob.data.vertices)} bad {be} islands {isl} vol {vol:.0f}")
out.append(f"src vol check done; n {np.round(n,3).tolist()}")
print("\n".join(out))
