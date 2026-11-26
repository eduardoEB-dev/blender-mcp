exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
out=[]
def clean(o):
    r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return f"crumbs {len(r)-1} (vol {sum(a for a,_,_,_ in r[1:]):.2f}) | "+stats(o)
EW=D['_TMP_EarW']; SL=D['_TMP_Slab']; FI=D['_TMP_Fill']; HD=D['V5_PlushDog_Rebuild']
K1=mk('_TMP_K1',boolean(EW,SL,'INTERSECT')); K=mk('_TMP_K',boolean(K1,HD,'INTERSECT')); out.append("kept guide in head "+stats(K))
E2=mk('_TMP_E2',boolean(D['_TMP_E1'],K,'UNION'))
E3=mk('_TMP_EarNew',boolean(E2,FI,'UNION')); out.append("ear new "+clean(E3)); out.append("ear old "+stats(EW))
for nm_ in ('V5_HatCuff','V5_HatRest','V5_PlushDog_Rebuild','V5_Brim'):
    m=boolean(E3,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(m); out.append(f"new ear∩{nm_} {b2.calc_volume():.3f}"); b2.free(); bpy.data.meshes.remove(m)
print("\n".join(out))
