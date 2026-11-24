# hat bottom = flat plane at ZL: hat ∪ prism(old flat footprint, ZL..PL+0.3) − head − ears − brim
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
import shutil
PL=264.98076; ZL=globals().get('ZL',259.62); out=[]
tmp=r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/56c2bdbe-f897-44ad-8ae3-1bf827835726/scratchpad/pre_hat.blend"
shutil.copy(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle_V5_pre_earLtop.blend",tmp)
with bpy.data.libraries.load(tmp) as (a,b): b.objects=['V5_HatRest']
ob=b.objects[0]; me0=ob.data; bpy.data.objects.remove(ob)
bm=bmesh.new(); bm.from_mesh(me0)
R=set(f for f in bm.faces if f.normal.z<-0.999 and all(abs(v.co.z-PL)<0.01 for v in f.verts))
# largest region
def largest(S):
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
R=largest(R)
bl=[e for e in bm.edges if sum(1 for f in e.link_faces if f in R)==1]
nb=bmesh.new(); top={}; bot={}
for f in R:
    for v in f.verts:
        if v.index not in top: top[v.index]=nb.verts.new((v.co.x,v.co.y,PL+0.3)); bot[v.index]=nb.verts.new((v.co.x,v.co.y,ZL))
for f in R:
    ids=[v.index for v in f.verts]; nb.faces.new([top[i] for i in ids][::-1]); nb.faces.new([bot[i] for i in ids])
for e in bl:
    f=[f for f in e.link_faces if f in R][0]; vs_=[v.index for v in f.verts]; a_,b_=e.verts[0].index,e.verts[1].index
    if vs_[(vs_.index(a_)+1)%len(vs_)]!=b_: a_,b_=b_,a_
    nb.faces.new([top[a_],top[b_],bot[b_],bot[a_]])
me=bpy.data.meshes.new('_TMP_Slab'); nb.to_mesh(me); nb.free(); bm.free(); bpy.data.meshes.remove(me0)
SL=mk('_TMP_Slab',me); out.append(f"footprint faces {len(R)} | "+stats(SL))
H2=mk('_TMP_HatFlat',boolean(D['V5_HatRest'],SL,'UNION')); out.append("union "+stats(H2))
for nm_ in ('V5_PlushDog_Rebuild','V5_PlushEarL','V5_PlushEarR','V5_Brim'):
    H2=mk('_TMP_HatFlat',boolean(H2,D[nm_],'DIFFERENCE')); out.append(f"-{nm_}: "+stats(H2))
r=comps_info(H2); out.append(f"comps {[(round(a,2),c) for a,_,c,_ in r[:4]]}")
drop=set(i for _,_,_,ids in r[1:] for i in ids)
bm=bmesh.new(); bm.from_mesh(H2.data); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(H2.data); bm.free(); H2.data.update()
out.append("hat flat "+stats(H2))
for nm_ in ('V5_PlushDog_Rebuild','V5_PlushEarL','V5_PlushEarR','V5_Brim','V5_HatCuff'):
    mm=boolean(H2,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(mm); out.append(f"hat∩{nm_} {b2.calc_volume():.2f}"); b2.free(); bpy.data.meshes.remove(mm)
print("\n".join(out))
