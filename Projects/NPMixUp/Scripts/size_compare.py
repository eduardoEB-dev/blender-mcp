"""full size vs 55 % on the same base, headless, changes nothing. -> Renders/2026-12-10_size-compare/"""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
R="G:/Blender/blender-mcp/Projects/NPMixUp/"; W=R+"Work/"; OUT=R+"Renders/2026-12-10_size-compare/"; SC=.55; LIFT=2.3
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
COL={"NP5_Green":(.004,.254,.034),"NP5_Red":(.631,.007,.017),"NP5_HairBrown":(.195,.044,.009),"NP5_Skin":(.888,.503,.262),"NP5_White":(.913,)*3,"NP5_Black":(.005,)*3,"NP5_Gold":(.888,.456,.009),"NP5_Rim":(.011,.023,.112),"NP7_Globe":(.07,.028,.479),"Cream":(.95,.9,.78),"Navy":(.011,.023,.112),"Floor":(.55,.55,.56),"Unused":(1,0,1),"PlateCream":(.93,.79,.73),"FrameGold":(.77,.51,.138)}
def mat(n):
    m=bpy.data.materials.get(n)
    if not m:
        m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*COL[n],1); b.inputs["Roughness"].default_value=.45; m.diffuse_color=(*COL[n],1)
    return m
def mesh(n,V,T,M,names):
    me=bpy.data.meshes.new(n); me.from_pydata(V.tolist(),[],T.tolist()); [me.materials.append(mat(k)) for k in names]; me.polygons.foreach_set("material_index",M.astype("i4")); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(35)); return me
P=[]
for f,names in (("print_ElfGirl",None),("print_Machine",None),("print_Cog",None),("print_Ribbon_Red",None),("print_Ribbon_Cream",None),("print_Ribbon_Gold",None),("print_src_NP7_Backing_Girl",["Navy"])):
    q=np.load(W+f+".npz"); nm=names or [str(s) for s in q["names"]]; P.append(mesh(f,q["V"],q["T"],q["M"]*(0 if names else 1),nm))
q=np.load(W+"print_src_NP_Base.npz"); base=mesh("base",q["V"],q["T"],q["M"]*0,["Navy"]); pl=[]
for f,c in (("NamePlate_Frame","FrameGold"),("NamePlate_Plate","PlateCream"),("NamePlate_Text_Olivia","Navy")):
    bpy.ops.wm.stl_import(filepath=R+f"STL/NamePlates/{f}.stl"); o=bpy.context.object; me=o.data; V=np.empty(len(me.vertices)*3,"f4"); me.vertices.foreach_get("co",V); V=V.reshape(-1,3); c0=(V.min(0)+V.max(0))/2; print(f,V.min(0),V.max(0)); me.transform(Matrix.Translation((-c0[0],-c0[1],0))); me.materials.clear(); me.materials.append(mat(c)); pl.append(me); bpy.data.objects.remove(o)
zt=22.61; X=112.75; put=lambda me,M:(lambda o:(S.collection.objects.link(o),setattr(o,"matrix_world",M)))(bpy.data.objects.new(me.name,me))
n=Vector((0,-.989,.149)).normalized(); x=Vector((1,0,0)); y=n.cross(x); o0=Vector((X,0,12.35)); o0.y=(89.17-n.z*o0.z)/n.y; PM=Matrix.Translation(o0)@Matrix((x,y,n)).transposed().to_4x4()
def trophy(dx,s,lift):
    T=Matrix.Translation((dx,0,4.19)); K=Matrix.Translation((X,-68,zt+lift))@Matrix.Scale(s,4)@Matrix.Translation((-X,68,-zt)); put(base,T)
    for me in pl: put(me,T@PM)
    for me in P: put(me,T@K)
trophy(-105-X,1,0); trophy(88-X,SC,LIFT)
b=[(x,y,z) for x in (62.8,162.7) for y in (-71,-65) for z in (12.6,22.6)]; me=bpy.data.meshes.new("tab"); me.from_pydata(b,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.materials.append(mat("Navy")); put(me,Matrix.Translation((88-X,0,4.19)))      # tab stays full size, fills the slot
fl=bpy.data.meshes.new("floor"); fl.from_pydata([(-3000,-3000,0),(3000,-3000,0),(3000,900,0),(-3000,900,0)],[],[(0,1,2,3)]); fl.materials.append(mat("Floor")); put(fl,Matrix())
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.75,.78,.82,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
def sun(rot,e,a): l=bpy.data.lights.new("s","SUN"); l.energy=e; l.angle=math.radians(a); o=bpy.data.objects.new("s",l); o.rotation_euler=[math.radians(r) for r in rot]; S.collection.objects.link(o)
sun((48,0,-28),2.6,12); sun((65,0,45),.8,30)
cd=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",cd); S.collection.objects.link(cam); S.camera=cam; cd.clip_end=9000; cd.clip_start=10
S.render.engine="CYCLES"; S.cycles.samples=96; S.cycles.use_denoising=True; S.view_settings.view_transform="Standard"
try:
    pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices(); [setattr(d,"use",True) for d in pr.devices]; S.cycles.device="GPU"
except Exception as e: print("cpu",e)
def shot(name,loc,tgt,lens,ortho=None,res=(2400,1500)):
    S.render.resolution_x,S.render.resolution_y=res; d=Vector(tgt)-Vector(loc); cam.matrix_world=Matrix.Translation(loc)@d.to_track_quat("-Z","Y").to_matrix().to_4x4(); cd.type="ORTHO" if ortho else "PERSP"; cd.lens=lens; cd.ortho_scale=ortho or 1; S.render.filepath=OUT+name+".png"; bpy.ops.render.render(write_still=True)
shot("_front",(-15,-1500,100),(-15,0,100),50,ortho=480,res=(2400,1400)); shot("angle",(260,-900,330),(-18,-60,88),68); print("DONE")
