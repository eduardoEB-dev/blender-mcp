exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib.py").read())
exec(open(r"D:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/head_raise_work/lib2.py").read())
out=[]
G=D['_TMP_WFill']
for nm_ in [o.name for o in D if o.name.startswith('V5_Eye') or o.name=='V5_PlushNose']:
    G=mk('_TMP_WFill',boolean(G,D[nm_],'DIFFERENCE'))
r=comps_info(G); keep=[x for x in r if x[0]>=1.0 and x[2][0]<500 and x[2][1]>-45]
out.append("all "+str([(round(a,1),c) for a,_,c,_ in r if a>=1]))
out.append("keep "+str([(round(a,1),c) for a,_,c,_ in keep]))
ks=set(i for _,_,_,ids in keep for i in ids)
bm=bmesh.new(); bm.from_mesh(G.data); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index not in ks],context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(G.data); bm.free(); G.data.update()
out.append(stats(G))
HN2=mk('_TMP_HatNew2',boolean(D['_TMP_HatNew'],G,'UNION')); out.append("hat new2 "+stats(HN2))
for nm_ in ('V5_PlushDog_Rebuild','V5_PlushEarL','V5_PlushEarR','V5_Brim','V5_HatCuff'):
    mm=boolean(HN2,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(mm); out.append(f"hat2∩{nm_} {b2.calc_volume():.2f}"); b2.free(); bpy.data.meshes.remove(mm)
print("\n".join(out))
