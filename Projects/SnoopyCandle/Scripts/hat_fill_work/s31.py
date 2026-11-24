exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
INF=globals().get('INF',0.03); out=[]
G=D['_TMP_WFill']; me=G.data.copy()
bm=bmesh.new(); bm.from_mesh(me); bm.normal_update()
for v in bm.verts: v.co+=v.normal*INF
bm.to_mesh(me); bm.free(); GI=mk('_TMP_WFillI',me); out.append(stats(GI))
HN2=mk('_TMP_HatNew2',boolean(D['_TMP_HatNew'],GI,'UNION'))
r=comps_info(HN2); drop=set(i for _,_,_,ids in r[1:] for i in ids); out.append(f"comps {len(r)} 2nd {r[1][0] if len(r)>1 else 0:.3f}")
bm=bmesh.new(); bm.from_mesh(HN2.data); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(HN2.data); bm.free(); HN2.data.update()
out.append("hat new2 "+stats(HN2))
for nm_ in ('V5_PlushDog_Rebuild','V5_PlushEarL','V5_PlushEarR','V5_Brim','V5_HatCuff'):
    mm=boolean(HN2,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(mm); out.append(f"hat2∩{nm_} {b2.calc_volume():.2f}"); b2.free(); bpy.data.meshes.remove(mm)
print("\n".join(out))
