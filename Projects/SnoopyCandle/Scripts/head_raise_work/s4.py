exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read()); exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib2.py").read())
def keep_largest(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update(); return len(r)-1
out=[]
for n in ('_TMP_HatNew','_TMP_Lip','V5_PlushDog_Rebuild'):
    k=keep_largest(D[n]); out.append(f"dropped {k} crumbs | "+stats(D[n]))
h1=mk('_TMP_Head1',boolean(D['V5_PlushDog_Rebuild'],D['_TMP_Lip'],'UNION')); out.append(stats(h1))
h2=mk('_TMP_Head2',boolean(h1,D['V5_Brim'],'DIFFERENCE')); out.append(stats(h2))
h3=mk('_TMP_Head3',boolean(h2,D['_TMP_HatNew'],'DIFFERENCE')); out.append(stats(h3))
print("\n".join(out))
