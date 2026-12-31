"""trim the ears' flat tops at a slant so they stand upright on the bed (user 2026-12-28, right ear fell twice). Hat not changed: the cut is hidden in the hat pocket.
blender -b <V3 before the trim>.blend --python 1_trim.py -- <out.blend>     refuses ears that are already trimmed"""
import bpy,bmesh,sys,os,numpy as np
from mathutils import Vector
OUT=sys.argv[-1]; assert OUT.endswith(".blend") and os.path.abspath(OUT)!=os.path.abspath(bpy.data.filepath)
for n,th in(("_TMP_PREVIEW_EarL_Seated",15),("V5_PlushEarR",20)):
    o=bpy.data.objects[n]; M=o.matrix_world.copy(); bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(M); bm.normal_update()
    v=np.array([x.co[:] for x in bm.verts]); top=v[:,2].max(); fl=[f for f in bm.faces if min(x.co.z for x in f.verts)>top-.05]; assert sum(f.calc_area() for f in fl)>300,(n,"no flat top: already trimmed?")
    P=np.array([x.co[:] for f in fl for x in f.verts]); V0=bm.calc_volume(); W=sum((np.zeros(3),),np.zeros(3))
    t=bm.calc_loop_triangles(); T=np.array([[l.vert.co[:] for l in q] for q in t]); w=np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])); c=(w[:,None]*T.sum(1)/4).sum(0)/w.sum()
    d=c[:2]-(P.min(0)+P.max(0))[:2]/2; d/=np.linalg.norm(d); a=np.radians(th); u=Vector((*(d*np.sin(a)),-np.cos(a))); p0=Vector((*(d*(P[:,:2]@d).max()),top-.02))
    r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-4,plane_co=p0,plane_no=u,clear_inner=True)
    ed=[x for x in r["geom_cut"] if isinstance(x,bmesh.types.BMEdge)]; f=bmesh.ops.holes_fill(bm,edges=ed,sides=0)["faces"]
    for x in f: x.smooth=False; x.material_index=0
    for x in ed: x.smooth=False
    bmesh.ops.recalc_face_normals(bm,faces=f)
    for x in f:
        if x.normal.dot(u)>0: x.normal_flip()
    bad=sum(not e.is_manifold for e in bm.edges); con=sum(not e.is_contiguous for e in bm.edges); short=min(e.calc_length() for e in bm.edges)
    print("TRIM",n,th,"deg, faces",len(f),"areas",[round(x.calc_area(),4) for x in f],[tuple(round(y,2) for y in x.calc_center_median()) for x in f],"volume",round(V0/1000,2),"->",round(bm.calc_volume()/1000,2),"bad edges",bad,con,"shortest",round(short,5),"BED NORMAL",tuple(round(-x,6) for x in u)); assert bad==0 and con==0 and sum(x.calc_area()>1 for x in f)==1
    bm.transform(M.inverted()); bm.to_mesh(o.data); bm.free(); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT,copy=True); print("SAVED",OUT)
