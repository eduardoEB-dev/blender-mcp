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
G=D['_TMP_G']; out.append(clean(G))
bx=np.array([v.co[:] for v in D['_TMP_Box'].data.vertices]); lo,hi=bx.min(0),bx.max(0)
me=G.data; n=len(me.polygons); C=np.empty(n*3); me.polygons.foreach_get('center',C); C=C.reshape(-1,3); A=np.empty(n); me.polygons.foreach_get('area',A)
for k,nm in ((0,'x0'),(1,'y0')):
    out.append(f"area on box {nm}: {A[np.abs(C[:,k]-lo[k])<0.01].sum():.1f}  {nm.replace('0','1')}: {A[np.abs(C[:,k]-hi[k])<0.01].sum():.1f}")
out.append(f"area on box z0 {A[np.abs(C[:,2]-lo[2])<0.01].sum():.1f} z1 {A[np.abs(C[:,2]-hi[2])<0.01].sum():.1f}")
E2=mk('_TMP_E2b',boolean(D['_TMP_E1'],D['_TMP_K'],'UNION'))
E3=mk('_TMP_EarNew',boolean(E2,G,'UNION')); out.append("ear new "+clean(E3))
for nm_ in ('V5_HatCuff','V5_HatRest','V5_PlushDog_Rebuild','V5_Brim'):
    m=boolean(E3,D[nm_],'INTERSECT'); b2=bmesh.new(); b2.from_mesh(m); out.append(f"new ear∩{nm_} {b2.calc_volume():.3f}"); b2.free(); bpy.data.meshes.remove(m)
print("\n".join(out))
