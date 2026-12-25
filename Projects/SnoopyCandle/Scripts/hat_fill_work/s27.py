# hat bottom follows head: fill = (hat bottom footprint prism down to ZB) ∩ original − head − ears − brim − cuff; union into hat
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
from mathutils import Vector, Matrix
PL=264.98076; ZB=globals().get('ZB',240.0); out=[]
def clean(o,minv=1.0):
    r=comps_info(o); drop=set(i for a,_,_,ids in r if a<minv for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    kept=[(round(a,1),c) for a,_,c,_ in r if a>=minv]
    return f"comps kept {kept[:8]} dropped {len(r)-len(kept)} | "+stats(o)
def largest(bm,S):
    best=set(); rest=set(S)
    while rest:
        seed=next(iter(rest)); seen={seed}; st=[seed]
        while st:
            g=st.pop()
            for e in g.edges:
                for h in e.link_faces:
                    if h in S and h not in seen: seen.add(h); st.append(h)
        rest-=seen
        if len(seen)>len(best): best=seen
    return best
def fix_bow(bm,R):
    for it in range(50):
        bow=[v for v in bm.verts if sum(1 for e in v.link_edges if sum(1 for f in e.link_faces if f in R)==1)>2]
        if not bow: return it
        for v in bow:
            for f in v.link_faces: R.add(f)
    return -1
H=D['V5_HatRest']; assert H.matrix_world==Matrix.Identity(4)
bm=bmesh.new(); bm.from_mesh(H.data)
R=set(f for f in bm.faces if f.normal.z<-0.999 and all(abs(v.co.z-PL)<0.01 for v in f.verts))
nR=len(R); R=largest(bm,R); it=fix_bow(bm,R)
bl=[e for e in bm.edges if sum(1 for f in e.link_faces if f in R)==1]
nb=bmesh.new(); top={}; bot={}
for f in R:
    for v in f.verts:
        if v.index not in top: top[v.index]=nb.verts.new((v.co.x,v.co.y,PL+0.3)); bot[v.index]=nb.verts.new((v.co.x,v.co.y,ZB))
for f in R:
    ids=[v.index for v in f.verts]; nb.faces.new([top[i] for i in ids][::-1]); nb.faces.new([bot[i] for i in ids])
for e in bl:
    f=[f for f in e.link_faces if f in R][0]; vs_=[v.index for v in f.verts]; a,b=e.verts[0].index,e.verts[1].index
    if vs_[(vs_.index(a)+1)%len(vs_)]!=b: a,b=b,a
    nb.faces.new([top[a],top[b],bot[b],bot[a]])
nm=sum(1 for e in nb.edges if not e.is_manifold); me=bpy.data.meshes.new('_TMP_HPrism'); nb.to_mesh(me); nb.free(); bm.free()
PR=mk('_TMP_HPrism',me); out.append(f"bottom faces {nR} -> {len(R)} bow {it} prism nm {nm} | "+stats(PR))
if stats(PR).find(' vol -')>=0:
    PR.data.flip_normals(); out.append("flipped "+stats(PR))
F=D['ChubbyBeagle_FULL_ORIGINAL_Scaled']; off=Vector((220+240.71409606933594-F.location.x,-F.location.y,0))
me=F.data.copy(); me.transform(Matrix.Translation(off)@F.matrix_world); OW=mk('_TMP_OrigW',me)
m=PR.modifiers.new('tb','BOOLEAN'); m.operation='INTERSECT'; m.solver='EXACT'; m.object=OW
try:
    dg=bpy.context.evaluated_depsgraph_get(); gm=bpy.data.meshes.new_from_object(PR.evaluated_get(dg))
finally: PR.modifiers.remove(m)
G=mk('_TMP_HFill',gm); out.append("prism∩orig "+stats(G))
for nm_ in ('V5_PlushDog_Rebuild','V5_PlushEarL','V5_PlushEarR','V5_Brim','V5_HatCuff'):
    G=mk('_TMP_HFill',boolean(G,D[nm_],'DIFFERENCE')); out.append(f"-{nm_}: "+stats(G))
out.append("fill "+clean(G))
HN=mk('_TMP_HatNew',boolean(H,G,'UNION')); out.append("hat new "+clean(HN,5.0)); out.append("hat old "+stats(H))
for nm_ in ('V5_PlushDog_Rebuild','V5_PlushEarL','V5_PlushEarR','V5_Brim','V5_HatCuff'):
    for tag,o in (('old',H),('new',HN)):
        mm=boolean(o,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(mm); out.append(f"{tag} hat∩{nm_} {b2.calc_volume():.2f}"); b2.free(); bpy.data.meshes.remove(mm)
print("\n".join(out))
