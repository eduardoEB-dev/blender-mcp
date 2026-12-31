"""Elf pieces put together, one row per skin colour. blender -b --factory-startup -P s55_skin_compare.py -- out.png HEX HEX"""
import bpy,sys,numpy as np,math,os
W="G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; out,*SK=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
H={"NP5_Green":"0D8A34","NP5_Red":"CF1422","NP5_HairBrown":"7B3B18","NP5_White":"F5F5F5","NP5_Black":"101010","NP5_Gold":"F1B518"}
lin=lambda h:[(lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(0,2,4)]+[1]
def mat(n,h):
    m=bpy.data.materials.get(n+h)
    if not m: m=bpy.data.materials.new(n+h); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=lin(h); b.inputs["Roughness"].default_value=.55
    return m
P={"Girl":["SpGirlHair","SpGirlBangs","SpGirlTuft","SmGirlHat","SmGirlBody","SmGirlFace","SmGirlFaceWh","SmGirlFaceBk"],"Boy":["SpBoyHair","SmBoyHat","SmBoyBody","SmBoyFace","SmBoyFaceWh","SmBoyFaceBk"]}
dx,dz=52,52
for c,h in enumerate(SK):
    for r,e in enumerate(P):
        for p in P[e]:
            q=np.load(W+f"s55_{p}.npz"); V=q["V"].copy(); cx=45
            V+=[c*2*dx+r*dx-cx,-.02 if p.endswith("Wh") else -.05 if p.endswith("Bk") else 0,-72]
            me=bpy.data.meshes.new(p); me.from_pydata(V.tolist(),[],q["T"].tolist())
            for n in q["names"]: n=str(n); me.materials.append(mat(n,h if n=="NP5_Skin" else H.get(n,"FF00FF")))
            me.polygons.foreach_set("material_index",q["M"].astype("i4")); sc.collection.objects.link(bpy.data.objects.new(p,me))
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.8,.8,.8,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
l=bpy.data.lights.new("s","SUN"); l.energy=2.2; l.angle=.3; o=bpy.data.objects.new("s",l); o.rotation_euler=(math.radians(50),math.radians(-25),0); sc.collection.objects.link(o)
c=bpy.data.cameras.new("c"); c.type="ORTHO"; c.ortho_scale=dx*2*len(SK)+4; o=bpy.data.objects.new("c",c); o.location=(dx*(2*len(SK)-1)/2,-300,0); o.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(o); sc.camera=o
sc.render.engine="CYCLES"; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.view_settings.view_transform="Standard"; sc.render.resolution_x=2000; sc.render.resolution_y=640; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
