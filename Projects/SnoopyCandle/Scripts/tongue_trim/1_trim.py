"""cut 2 mm off the hidden back of the tongue, flat, so it prints standing on the cut without supports (user 2026-12-28, came loose on the A1 mini). Head + body not changed.
blender -b <V3 before the trim>.blend --python 1_trim.py -- <out.blend>     refuses a tongue that is already trimmed"""
import bpy,bmesh,sys,os
from mathutils import Vector
OUT=sys.argv[-1]; assert OUT.endswith(".blend") and os.path.abspath(OUT)!=os.path.abspath(bpy.data.filepath)
B=Vector((0,.8,.6)).normalized(); TRIM=2   # first try 6 mm at (0,.85,.53) printed fine, user: cut too much
o=bpy.data.objects["V5_PlushTongue"]; assert not o.modifiers and not o.data.shape_keys; M=o.matrix_world.copy(); bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(M); bm.normal_update()
h=max(v.co.dot(B) for v in bm.verts); lo=min(v.co.dot(B) for v in bm.verts); assert h-lo>25,"already trimmed?"; V0=bm.calc_volume(); bad0=sum(not e.is_manifold for e in bm.edges); fl=[f.smooth for f in bm.faces]; print("TRIM smooth faces",sum(fl),"of",len(fl),"bad edges before",bad0)
r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-4,plane_co=B*(h-TRIM),plane_no=B,clear_outer=True)
ed=[x for x in r["geom_cut"] if isinstance(x,bmesh.types.BMEdge)]; f=bmesh.ops.holes_fill(bm,edges=ed,sides=0)["faces"]
for x in f: x.smooth=False; x.material_index=0
for x in ed: x.smooth=False
bm.normal_update()
for x in f:
    if x.normal.dot(B)<0: x.normal_flip()
bad=sum(not e.is_manifold for e in bm.edges); con=sum(not e.is_contiguous for e in bm.edges)
print("TRIM cut faces",[round(x.calc_area(),2) for x in f],"height",round(h-lo,1),"->",round(h-TRIM-lo,1),"volume",round(V0),"->",round(bm.calc_volume()),"bad edges",bad,con); assert bad==0 and con==0 and sum(x.calc_area()>1 for x in f)==1
bm.transform(M.inverted()); bm.to_mesh(o.data); bm.free(); o.data.update(); bpy.ops.wm.save_as_mainfile(filepath=OUT,copy=True); print("SAVED",OUT)
