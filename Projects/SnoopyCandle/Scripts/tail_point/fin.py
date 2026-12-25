import bpy,bmesh,sys
from mathutils import Vector
O=sys.argv[-1];D=bpy.data;S=bpy.context.scene
col={"V5_NeckPeg":(.9,.45,.1),"V5_Head":(.75,.8,.9),"V5_Body":(.85,.85,.8)}
K=["V5_PlushTail","V5_Body","V5_PlushFeet","V5_Head","V5_NeckPeg"]
for o in D.objects:o.hide_render=o.name not in K
for n in K:o=D.objects[n];o.hide_viewport=False;o.hide_set(False);o.color=(*col.get(n,(.85,.85,.8)),1)
S.render.engine="BLENDER_WORKBENCH";s=S.display.shading;s.light="STUDIO";s.color_type="OBJECT";s.show_cavity=True;s.cavity_type="WORLD"
cd=D.cameras.new("q");cd.type="ORTHO";cd.clip_end=5000;cam=D.objects.new("q",cd);S.collection.objects.link(cam);S.camera=cam;S.render.resolution_x=S.render.resolution_y=800
def shot(i,d,c,z):
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
n=Vector((0,-.5373,.8434)).normalized()
D.objects["V5_Head"].location+=n*75;D.objects["V5_NeckPeg"].location+=n*32
shot(0,(1,-.55,.35),(461,5,175),270)
D.objects["V5_Head"].hide_render=True;D.objects["V5_NeckPeg"].hide_render=True;shot(1,n+Vector((.25,0,0)),(461,30,189),130)
D.objects["V5_Body"].hide_render=True;D.objects["V5_PlushTail"].hide_render=True;D.objects["V5_PlushFeet"].hide_render=True;D.objects["V5_Head"].hide_render=False;shot(2,-n+Vector((.25,0,0)),(461,31-40,189+63),130)
# section x=461
D.objects["V5_Head"].location-=n*75;D.objects["V5_NeckPeg"].location-=n*32
for k in("V5_Head","V5_Body","V5_NeckPeg"):
    o=D.objects[k];o.hide_render=False;b=bmesh.new();b.from_mesh(o.data);r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(461.01,0,0),plane_no=(1,0,0),clear_outer=True);bmesh.ops.triangle_fill(b,use_beauty=True,edges=[e for e in b.edges if e.is_boundary]);b.to_mesh(o.data);b.free()
s.light="FLAT";shot(3,(1,0,0),(461,28,192),75)
