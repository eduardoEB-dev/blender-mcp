import bpy, bmesh, numpy as np
from mathutils import Matrix
D=bpy.data.objects
coll=D['V5_PlushDog'].users_collection[0]
def mk(name,me,hide=True):
    o=D.get(name)
    if o: 
        old=o.data; o.data=me; assert o.data==me
        if old.users==0: bpy.data.meshes.remove(old)
    else:
        o=bpy.data.objects.new(name,me); coll.objects.link(o)
    me.name=name; o.hide_set(hide); return o
def shifted(src,dz,name):
    me=src.data.copy(); me.transform(Matrix.Translation((0,0,dz))); return mk(name,me)
def boolean(a,b,op):
    m=a.modifiers.new('tmpbool','BOOLEAN'); m.operation=op; m.solver='MANIFOLD'; m.object=b
    try:
        dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(a.evaluated_get(dg))
    finally:
        a.modifiers.remove(m)
    return me
def stats(o):
    bm=bmesh.new(); bm.from_mesh(o.data)
    nm=sum(1 for e in bm.edges if not e.is_manifold); vol=bm.calc_volume()
    comps=0; seen=set()
    for v in bm.verts:
        if v in seen: continue
        comps+=1; st=[v]; seen.add(v)
        while st:
            x=st.pop()
            for e in x.link_edges:
                w=e.other_vert(x)
                if w not in seen: seen.add(w); st.append(w)
    n=len(bm.verts); bm.free()
    z=np.empty(n*3); o.data.vertices.foreach_get('co',z); z=z[2::3]
    return f"{o.name}: v {n} nonmanifold {nm} comps {comps} vol {vol:.0f} z {z.min():.3f}..{z.max():.3f}"
