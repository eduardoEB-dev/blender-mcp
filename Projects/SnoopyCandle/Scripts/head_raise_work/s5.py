exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read()); exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib2.py").read())
o=D['_TMP_Head3']
r=comps_info(o); drop=set(i for _,_,_,ids in r[1:] for i in ids)
bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.faces[i] for i in drop],context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bad=[e for e in bm.edges if not e.is_manifold]
print("bad edges", len(bad), [tuple(round(c,2) for c in e.verts[0].co) for e in bad[:10]], [len(e.link_faces) for e in bad[:10]])
zf=[f.calc_area() for f in bm.faces if f.calc_area()<1e-8]; print("zero-area faces", len(zf))
bm.to_mesh(o.data); bm.free(); o.data.update(); print(stats(o))
