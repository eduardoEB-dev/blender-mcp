# Blender helper for smooth_step.py: cut R2 smooth step into casing STL (canonical print frame: center x 93, y 0..51, z 0..26)
import bpy,bmesh,json,sys
src,cutf,dst=sys.argv[sys.argv.index("--")+1:]
st=json.load(open(cutf))
for jit in (0.0,0.003,-0.004,0.007):
    bpy.ops.wm.read_factory_settings(use_empty=True); scn=bpy.context.scene
    bpy.ops.wm.stl_import(filepath=src); cas=bpy.context.selected_objects[0]
    bm=bmesh.new(); bm.from_mesh(cas.data); v0=bm.calc_volume(); bm.free()
    V=[];F=[];N=len(st[0][1])
    for y,r in st: V+=[(x+93+jit,25.5-y,13-z+jit) for x,z in r]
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
    nm=sum(1 for e in bm.edges if not e.is_manifold); v1=bm.calc_volume(); bm.to_mesh(cas.data); bm.free()
    if nm: continue
    cas.select_set(True); bpy.ops.wm.stl_export(filepath=dst,export_selected_objects=True)
    print(f"@@RESULT {v0:.2f} {v1:.2f}"); break
else: print("@@RESULT FAIL nonmanifold")
