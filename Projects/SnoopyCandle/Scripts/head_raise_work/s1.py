import bpy, bmesh, numpy as np, os
from mathutils import Matrix, Vector
D=bpy.data.objects
out=[]
bk=os.path.join(os.path.dirname(bpy.data.filepath),'SnoopyCandle_V5_pre_headraise.blend')
pass
out.append("blender "+bpy.app.version_string)
SH=Matrix.Translation((220,0,0))
coll=D['V5_PlushDog'].users_collection[0]
def baked(src,M,name):
    assert name not in D, name
    me=src.data.copy(); me.transform(M); me.name=name
    o=bpy.data.objects.new(name,me); coll.objects.link(o); return o
ref=D['_SC_Rest_Rebuild_BEFORE_BOTTOM_SEAL']; brim=D['_SC_Piece']
H=baked(D['_SC_Rest_Rebuild'], SH@ref.matrix_world, 'V5_HatRest')
B=baked(brim, SH@brim.matrix_world, 'V5_Brim')
P=baked(D['V5_PlushDog'], D['V5_PlushDog'].matrix_world, 'V5_PlushDog_Rebuild')
# sweep: brim down-facing sheet extruded to z 250
bm=bmesh.new(); bm.from_mesh(B.data); bm.faces.ensure_lookup_table()
down=set(f for f in bm.faces if f.normal.z<0)
area=sum(f.calc_area() for f in down)
out.append(f"brim faces {len(bm.faces)}, down-facing {len(down)}, area {area:.0f}")
# footprint overlap check: raster projected faces
vs={}
nb=bmesh.new(); top={}; bot={}
for f in down:
    for v in f.verts:
        if v.index not in top:
            top[v.index]=nb.verts.new(v.co); bot[v.index]=nb.verts.new((v.co.x,v.co.y,250.0))
for f in down:
    ids=[v.index for v in f.verts]
    nb.faces.new([top[i] for i in reversed(ids)])
    nb.faces.new([bot[i] for i in ids])
be=0
for e in bm.edges:
    lf=[f for f in e.link_faces if f in down]
    if len(lf)==1:
        f=lf[0]; vs_=[v.index for v in f.verts]; a,b=e.verts[0].index,e.verts[1].index
        i=vs_.index(a)
        if vs_[(i+1)%len(vs_)]!=b: a,b=b,a
        # f winding a->b (normal down). top face reversed has b->a. wall must have a->b on top edge
        nb.faces.new([top[a],top[b],bot[b],bot[a]]); be+=1
out.append(f"boundary edges {be}")
nm=sum(1 for e in nb.edges if not e.is_manifold)
out.append(f"sweep verts {len(nb.verts)} faces {len(nb.faces)} nonmanifold {nm}")
me=bpy.data.meshes.new('_TMP_BrimSweep'); nb.to_mesh(me); nb.free(); bm.free()
o=bpy.data.objects.new('_TMP_BrimSweep',me); coll.objects.link(o); o.hide_set(True)
# XY self-overlap: projected area of down faces vs rasterized union area
v=np.array([vv.co[:] for vv in me.vertices])
print("\n".join(out))
