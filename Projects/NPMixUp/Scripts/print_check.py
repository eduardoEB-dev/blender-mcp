"""Fit test of the print parts, headless on Blender/NPMixUp_Print.blend: parts lifted .02 off the pocket floor may not touch backing or each other; tightest side gap per part; renders -> Renders/2026-12-10_print-prep/"""
import bpy, numpy as np, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
R="G:/Blender/blender-mcp/Projects/NPMixUp/"; bpy.ops.wm.open_mainfile(filepath=R+"Blender/NPMixUp_Print.blend"); D=bpy.data.objects
def t(n,dy=0): m=D[n].data; V=np.empty(len(m.vertices)*3,"f4"); m.vertices.foreach_get("co",V); V=V.reshape(-1,3)+np.array((0,dy,0)); return V,BVHTree.FromPolygons(V.tolist(),[p.vertices[:] for p in m.polygons])
P={n:t(n,-.02) for n in ("ElfGirl","ElfBoy","Machine","Cog","Ribbon_Red","Ribbon_Cream","Ribbon_Gold")}
for b,elf in (("Backing_Girl","ElfGirl"),("Backing_Boy","ElfBoy")):
    V,T=t(b); S=[elf,"Machine","Cog","Ribbon_Red","Ribbon_Gold"]
    for n in S:
        v=P[n][0]; s=v[(v[:,1]>-70.9)&(v[:,1]<-69.3)]; s=s[np.random.default_rng(0).permutation(len(s))[:20000]]; d=np.array([T.find_nearest(q)[3] for q in s.tolist()]) if len(s) else np.array([9])
        print(b,n,"crossing faces",len(P[n][1].overlap(T)),"tightest gap in the pocket",round(float(d.min()),3))
    for i,a in enumerate(S):
        for c in S[i+1:]:
            if a.startswith("Ribbon") and c.startswith("Ribbon"): continue
            k=len(P[a][1].overlap(P[c][1]))
            if k: print("  !!",a,"x",c,k)
S=bpy.context.scene; cd=bpy.data.cameras.new("c"); cd.type="ORTHO"; cd.clip_end=3000; cam=D.new("c",cd); S.collection.objects.link(cam); S.camera=cam; S.render.engine="BLENDER_WORKBENCH"; sh=S.display.shading; sh.light="STUDIO"; sh.color_type="MATERIAL"; sh.show_cavity=True; S.view_settings.view_transform="Standard"; S.render.resolution_x=S.render.resolution_y=1100
def shot(name,show,c,size,d):
    for o in D:
        if o.type=="MESH": o.hide_render=o.name not in show
    d=Vector(d).normalized(); cd.ortho_scale=size; cam.matrix_world=Matrix.Translation(Vector(c)+d*600)@(-d).to_track_quat("-Z","Y").to_matrix().to_4x4(); S.render.filepath=R+"Renders/2026-12-10_print-prep/"+name+".png"; bpy.ops.render.render(write_still=True)
shot("back_girl",["ElfGirl","Machine","Cog","Ribbon_Red","Ribbon_Cream","Ribbon_Gold"],(122,-70,106),205,(0,1,0))
shot("pocket_girl",["Backing_Girl"],(122,-70,106),205,(-.35,-.9,.3))
shot("pocket_boy",["Backing_Boy"],(122,-70,106),205,(0,-1,0))
shot("assembled_girl",["Backing_Girl","ElfGirl","Machine","Cog","Ribbon_Red","Ribbon_Cream","Ribbon_Gold"],(122,-70,106),205,(.35,-.9,.2))
