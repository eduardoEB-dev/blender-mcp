"""Puzzle pieces, headless on Blender/NPMixUp_Puzzle.blend: pieces lifted .03 may not cross the backing, their host or each other; tightest gap; renders -> Renders/2026-12-10_puzzle/"""
import bpy, numpy as np, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
R="G:/Blender/blender-mcp/Projects/NPMixUp/"; W=R+"Work/"; OUT=R+"Renders/2026-12-10_puzzle/"; bpy.ops.wm.open_mainfile(filepath=R+"Blender/NPMixUp_Puzzle.blend"); D=bpy.data.objects; J=json.load(open(W+"puzzle_2d.json"))["parts"]
def tree(V,T): return V,BVHTree.FromPolygons(V.tolist(),T.tolist())
def ld(f,dy=0): q=np.load(W+f); return tree(q["V"]+np.array((0,dy,0),"f4"),q["T"])
depth=lambda p,n: 0 if J[p][n]["host"] is None else 1+depth(p,J[p][n]["host"])
P={f"{p}_{n}":ld(f"puzzle_{p}_{n}.npz",-.03*(1+depth(p,n))) for p in J for n in J[p] if n!="Ledge"}
for k in ("Cog","Ribbon_Red","Ribbon_Gold"): P[k]=ld(f"print_{k}.npz",-.03)
for b,elf in (("Backing_Girl","ElfGirl"),("Backing_Boy","ElfBoy")):
    V,T=ld(f"puzzle_{b}.npz"); S=[k for k in P if k.startswith(elf) or k.startswith("Machine") or k in ("Cog","Ribbon_Red","Ribbon_Gold")]; worst=[]
    for k in S:
        v,t=P[k]; c=len(t.overlap(T)); s=v[(v[:,1]>-71.6)&(v[:,1]<-69.3)]; s=s[np.random.default_rng(0).permutation(len(s))[:8000]]; g=min([T.find_nearest(q)[3] for q in s.tolist()] or [9]); worst.append((round(g,3),k)); c and print(b,"CROSSES",k,c)
    print(b,"tightest side gaps",sorted(worst)[:5]); bad=0; near=[]
    for i,a in enumerate(S):
        for c in S[i+1:]:
            if a.startswith("Ribbon") and c.startswith("Ribbon"): continue
            va,vc=P[a][0],P[c][0]
            if (va.min(0)>vc.max(0)+.5).any() or (vc.min(0)>va.max(0)+.5).any(): continue
            k=len(P[a][1].overlap(P[c][1])); bad+=k>0; k and print("  PIECES CROSS",a,c,k); s=va[np.random.default_rng(0).permutation(len(va))[:6000]]; g=min(P[c][1].find_nearest(q,3)[3] or 9 for q in s.tolist()) if len(s) else 9; near.append((round(g,3),a,c))
    print(b,"piece pairs crossing",bad,"tightest",sorted(near)[:6])
S=bpy.context.scene; cd=bpy.data.cameras.new("c"); cd.type="ORTHO"; cd.clip_end=3000; cam=D.new("c",cd); S.collection.objects.link(cam); S.camera=cam; S.render.engine="BLENDER_WORKBENCH"; sh=S.display.shading; sh.light="STUDIO"; sh.color_type="MATERIAL"; sh.show_cavity=True; S.view_settings.view_transform="Standard"; S.world=S.world or bpy.data.worlds.new("w"); S.world.color=(.45,.45,.45)
COLR={"Ribbon_Cream":(.95,.9,.78),"Ribbon_Gold":(.888,.456,.009),"Ribbon_Red":(.631,.007,.017),"Cog":(.888,.456,.009)}
for k,c in COLR.items():
    q=np.load(W+f"print_{k}.npz"); me=bpy.data.meshes.new(k); me.from_pydata(q["V"].tolist(),[],q["T"].tolist()); m=bpy.data.materials.new(k); m.diffuse_color=(*c,1); me.materials.append(m); S.collection.objects.link(D.new(k,me))
def shot(name,show,c,size,d,res=1500):
    for o in D:
        if o.type=="MESH": o.hide_render=o.name not in show; o.hide_set(False)
    S.render.resolution_x=S.render.resolution_y=res; d=Vector(d).normalized(); cd.ortho_scale=size; cam.matrix_world=Matrix.Translation(Vector(c)+d*600)@(-d).to_track_quat("-Z","Y").to_matrix().to_4x4(); S.render.filepath=OUT+name+".png"; bpy.ops.render.render(write_still=True)
G=[k for k in P if k.startswith("ElfGirl")]; B=[k for k in P if k.startswith("ElfBoy")]; M=[k for k in P if k.startswith("Machine")]; E=list(COLR)
shot("assembled_girl",["Backing_Girl"]+G+M+E,(122,-70,106),205,(.35,-.9,.2)); shot("front_girl",["Backing_Girl"]+G+M+E,(122,-70,106),205,(0,-1,0),2000); shot("front_boy",["Backing_Boy"]+B+M+E,(122,-70,106),205,(0,-1,0),2000); shot("backing_girl",["Backing_Girl"],(122,-70,106),205,(-.3,-.9,.3)); shot("backing_boy",["Backing_Boy"],(122,-70,106),205,(0,-1,0))
shot("back_pieces",G+M,(112,-70,139),125,(0,1,0))
# exploded: every piece pushed away from the middle of its part, inserts pulled to the front
for p,c in (("ElfGirl",(70,124)),("ElfBoy",(68,126)),("Machine",(141,140))):
    for n in J[p]:
        if n=="Ledge": continue
        o=D[f"{p}_{n}"]; v=P[f"{p}_{n}"][0]; m=(v.min(0)+v.max(0))/2; o.location=((m[0]-c[0])*.42,-26*depth(p,n),(m[2]-c[1])*.42)
shot("exploded_girl",G,(70,-75,124),135,(.45,-.85,.3)); shot("exploded_boy",B,(68,-75,126),135,(.45,-.85,.3)); shot("exploded_machine",M,(141,-75,140),175,(.45,-.85,.3)); print("DONE")
