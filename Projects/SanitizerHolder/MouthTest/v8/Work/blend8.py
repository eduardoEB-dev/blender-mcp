import bpy,bmesh,json,sys,os
A=sys.argv[sys.argv.index("--")+1:]; src,cutf,outdir=A[:3]; CX=float(A[3]) if len(A)>3 else 93.0
C=json.load(open(cutf))
for lab,st in C.items():
  for jit in (0.0,0.003,-0.004):
    bpy.ops.wm.read_factory_settings(use_empty=True); scn=bpy.context.scene
    bpy.ops.wm.stl_import(filepath=src); cas=bpy.context.selected_objects[0]
    V=[];F=[];N=len(st[0][1])
    for y,r in st: V+=[(x+CX+jit,25.5-y,13-z+jit) for x,z in r]
    S=len(st)
    for s in range(S-1):
        a,b=s*N,(s+1)*N; F+=[[a+i,a+(i+1)%N,b+(i+1)%N,b+i] for i in range(N)]
    F+=[list(range(N)),[(S-1)*N+i for i in range(N)][::-1]]
    me=bpy.data.meshes.new("c"); me.from_pydata(V,[],F)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    cut=bpy.data.objects.new("c",me); scn.collection.objects.link(cut)
    m=cas.modifiers.new("d","BOOLEAN"); m.operation='DIFFERENCE'; m.solver='EXACT'; m.object=cut
    bpy.context.view_layer.objects.active=cas; bpy.ops.object.modifier_apply(modifier="d"); bpy.data.objects.remove(cut)
    bm=bmesh.new(); bm.from_mesh(cas.data); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-3); bmesh.ops.triangulate(bm,faces=bm.faces)
    nm=sum(1 for e in bm.edges if not e.is_manifold); vol=bm.calc_volume(); bm.to_mesh(cas.data); bm.free()
    print(f"@@ {lab} nm {nm} vol {vol:.1f}")
    if nm: continue
    cas.name=f"Casing Smooth {lab}"; cas.select_set(True)
    bpy.ops.wm.stl_export(filepath=os.path.join(outdir,f"Casing Smooth {lab}.stl"),export_selected_objects=True); break
