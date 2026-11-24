exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read()); exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib2.py").read())
out=[]
def clean(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"crumbs {len(r)-1} (vol {sum(a for a,_,_,_ in r[1:]):.2f}) | "+stats(o)
BW=mk('_TMP_BrimW',boolean(D['V5_Brim'],D['_TMP_Fill'],'UNION')); out.append(clean(BW))
for nm_,x,y in (('head∩brimW',D['_TMP_HB'],BW),('hat∩brimW',D['V5_HatRest'],BW),('head∩hat',D['_TMP_HB'],D['V5_HatRest'])):
    m=boolean(x,y,'INTERSECT'); b2=bmesh.new(); b2.from_mesh(m); out.append(f"{nm_} {b2.calc_volume():.3f} mm3"); b2.free(); bpy.data.meshes.remove(m)
print("\n".join(out))
