import bpy,sys
from mathutils import Vector
O=sys.argv[-1];sys.argv[-2:]=[O,"V5_Body,V5_PlushFeet,V5_Head,V5_PlushArmL,V5_PlushArmR,V5_PlushTail"]
exec(open("tl.py").read().split("for i,(d,c,z)")[0]);S.render.resolution_x=S.render.resolution_y=700
qL,qR=Vector((-.9185,-.0968,.3833)),Vector((.8168,-.2647,.5126));aL,aR=D.objects["V5_PlushArmL"],D.objects["V5_PlushArmR"]
def shot(i,d,c,z):
    d=Vector(d).normalized();cd.ortho_scale=z;cam.location=Vector(c)+d*600;cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler();S.render.filepath=f"{O}_{i}.png";bpy.ops.render.render(write_still=True)
aL.location+=qL*55;aR.location+=qR*55;shot(0,(0,-1,.1),(461,0,120),330)
aL.hide_render=aR.hide_render=True;shot(1,(1,-.45,.3),(520,-20,128),125);shot(2,(-1,-.3,.3),(402,-20,128),125)
for o in D.objects:o.hide_render=True
aL.hide_render=aR.hide_render=False;aL.location-=qL*55;aR.location-=qR*55
aL.hide_render=True;shot(3,-qR,(540,-24,128),110);aL.hide_render=False;aR.hide_render=True;shot(4,-qL,(382,-26,128),110)
for n in show:D.objects[n].hide_render=False
shot(5,(1,-.2,.9),(516,-10,168),45);shot(6,(-1,-.2,.9),(404,-10,168),45)
D.objects["V5_Head"].hide_render=True;shot(7,(0,-.2,1),(461,0,170),150)
