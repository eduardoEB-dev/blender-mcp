import bpy, bmesh, numpy as np, json
from mathutils import Vector
W="C:/Users/eduar/AppData/Local/Temp/claude/s/389060127552/scratchpad/"
OUT="G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Renders/2026-12-14_review/"
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
cols=[(0.55,0.28,0.10),(0.03,0.02,0.02),(0.80,0.05,0.04),(0.95,0.92,0.84)]; mats=[]
for i,c in enumerate(cols):
    m=bpy.data.materials.new(f"m{i}"); m.diffuse_color=(*c,1); mats.append(m)
d=np.load(W+"t/Work/gb_mesh.npz"); P=json.load(open(W+"pieces.json")); WG=np.load(W+"girl_w.npy"); DM=np.load(W+"dress_mask.npy"); SEAT=-4.0
def body(name,girl,dress=False):
    me=bpy.data.meshes.new(name); me.from_pydata(d["v"].tolist(),[],d["f"].tolist()); me.materials.append(mats[0])
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    if girl:
        vg=o.vertex_groups.new(name="w")
        for i in np.nonzero(WG)[0]: vg.add([int(i)],float(WG[i]),"REPLACE")
        md=o.modifiers.new("s","SMOOTH"); md.factor=1.0; md.iterations=10000; md.vertex_group="w"
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier="s")
    if dress:
        for i in np.nonzero(DM)[0]:
            co=o.data.vertices[int(i)].co
            if co.y<SEAT: co.y=SEAT
    return o
def hit(o,x,z):
    ok,loc,n,i=o.ray_cast(Vector((x,-60,z)),Vector((0,1,0)))
    return loc.y if ok else None
def piece(o,p,conform):
    if p.get("mode")=="panel":
        return slab(p,SEAT,SEAT-p["th"],bev=0.9)
    if p.get("mode")=="trim":
        return slab(p,SEAT-3.0+0.3,SEAT-3.0-p["th"],bev=0.25)
    xz=p["xz"][:-1] if np.allclose(p["xz"][0],p["xz"][-1]) else p["xz"]
    hs=[hit(o,x,z) for x,z in xz]; hs=[h if h is not None else max(x for x in hs if x is not None) for h in hs]
    if conform: B=[h+0.3 for h in hs]; F=[h-1.0 for h in hs]
    else:
        c=np.mean(xz,0); samp=[hit(o,c[0]+dx,c[1]+dz) for dx in (-1.5,0,1.5) for dz in (-1.5,0,1.5)]
        top=min([s for s in samp if s is not None]+hs); yb=np.mean(hs)+0.3; yf=min(top-0.5,yb-p["th"])
        B=[yb]*len(xz); F=[yf]*len(xz)
    bm=bmesh.new()
    vb=[bm.verts.new((x,y,z)) for (x,z),y in zip(xz,B)]; vf=[bm.verts.new((x,y,z)) for (x,z),y in zip(xz,F)]
    bm.faces.new(vb); bm.faces.new(vf[::-1]); n=len(vb)
    for i in range(n): bm.faces.new((vb[i],vb[(i+1)%n],vf[(i+1)%n],vf[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bmesh.ops.triangulate(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(p["k"]); bm.to_mesh(me); me.materials.append(mats[p["col"]])
    ob=bpy.data.objects.new(p["k"],me); sc.collection.objects.link(ob); return ob
def slab(p,yb,yf,bev=0):
    xz=p["xz"]; bm=bmesh.new()
    vb=[bm.verts.new((x,yb,z)) for x,z in xz]; vf=[bm.verts.new((x,yf,z)) for x,z in xz]
    bm.faces.new(vb); bm.faces.new(vf[::-1]); n=len(vb)
    for i in range(n): bm.faces.new((vb[i],vb[(i+1)%n],vf[(i+1)%n],vf[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(p["k"]); bm.to_mesh(me); me.materials.append(mats[p["col"]])
    ob=bpy.data.objects.new(p["k"],me); sc.collection.objects.link(ob)
    if bev:
        m=ob.modifiers.new("b","BEVEL"); m.width=bev; m.segments=3; m.limit_method="ANGLE"
    tri=ob.modifiers.new("t","TRIANGULATE")
    return ob
for tag,dx in (("boy",-80),("girl",0),("dress",80)):
    o=body(tag,tag!="boy",tag=="dress"); obs=[o]+[piece(o,p,p["k"]=="ice") for p in P[tag]]
    for ob in obs: ob.location=(dx,0,45.3)
sc.render.engine="BLENDER_WORKBENCH"; sc.render.resolution_x,sc.render.resolution_y=2300,1100
sh=sc.display.shading; sh.light="STUDIO"; sh.color_type="MATERIAL"; sh.show_cavity=True
sc.world=bpy.data.worlds.new("w"); sc.world.color=(0.8,0.8,0.8)
cam=bpy.data.objects.new("Cam",bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type="ORTHO"; cam.data.ortho_scale=255
for name,loc in [("front",(0,-300,45)),("oblique",(-170,-250,120))]:
    cam.location=loc; cam.rotation_euler=(Vector((0,0,45))-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    sc.render.filepath=OUT+f"mock_boy_girl_dress_{name}.png"; bpy.ops.render.render(write_still=True)
