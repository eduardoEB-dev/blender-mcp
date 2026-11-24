import bpy, bmesh, numpy as np
o=bpy.data.objects['HatCuff']; me=o.data
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bad=set()
for f in bm.faces:
    if f.calc_area()<1e-12: bad.add(f); continue
    for e in f.edges:
        for g in e.link_faces:
            if g is not f and f.normal.dot(g.normal)<0.0: bad.add(f)
vs=set(v for f in bad for v in f.verts)
for k in range(2):
    vs|=set(n for v in list(vs) for e in v.link_edges for n in e.verts)
print('bad faces',len(bad),'verts to fix',len(vs))
vl=list(vs)
for it in range(20):
    bmesh.ops.smooth_vert(bm,verts=vl,factor=0.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.normal_update()
bad2=0
for f in bm.faces:
    for e in f.edges:
        for g in e.link_faces:
            if g is not f and f.normal.dot(g.normal)<0.0: bad2+=1
nm=sum(1 for e in bm.edges if not e.is_manifold)
bm.to_mesh(me); me.update(); print('after flips',bad2,'nonmanifold',nm)
