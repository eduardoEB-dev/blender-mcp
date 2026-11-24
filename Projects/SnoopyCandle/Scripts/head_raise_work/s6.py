exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read()); exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib2.py").read())
def clean(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    za=sum(1 for f in bm.faces if f.calc_area()<1e-8)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"crumbs {len(r)-1} (vol {sum(a for a,_,_,_ in r[1:]):.2f}) zeroarea {za} | "+stats(o)
out=[]
for n in ('_TMP_Head1','_TMP_Head2','_TMP_Head3','_TMP_Lip'):
    o=D.get(n)
    if o: me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
lx=mk('_TMP_LipX',boolean(D['V5_HatRest'],D['_TMP_SweepUp005'],'INTERSECT')); out.append(clean(lx))
a=mk('_TMP_HeadA',boolean(D['V5_PlushDog_Rebuild'],D['V5_HatRest'],'DIFFERENCE')); out.append(clean(a))
b=mk('_TMP_HeadB',boolean(a,D['V5_Brim'],'DIFFERENCE')); out.append(clean(b))
c=mk('_TMP_HeadC',boolean(b,lx,'UNION')); out.append(clean(c))
print("\n".join(out))
