"""Can side-wall paint that differs from the colour seen from the front be seen once everything is glued? rays up to 65 deg off the front. + close-ups of the bow"""
import bpy, json, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
R="G:/Blender/blender-mcp/Projects/NPMixUp/"; W=R+"Work/"; J=json.load(open(W+"puzzle_2d.json"))["parts"]; ld=lambda f:np.load(W+f)
EX=["print_Cog","print_Ribbon_Red","print_Ribbon_Gold"]; D=[Vector((0,-1,0))]+[Vector((math.sin(math.radians(t))*math.cos(a),-math.cos(math.radians(t)),math.sin(math.radians(t))*math.sin(a))) for t in (25,45,65) for a in np.arange(0,2*math.pi,math.pi/6)]
for elf,back in (("ElfGirl","Backing_Girl"),("ElfBoy","Backing_Boy")):
    P=[f"puzzle_{p}_{n}" for p in (elf,"Machine") for n in J[p] if n!="Ledge"]; V=[];T=[];k=0
    for f in P+EX+[f"puzzle_{back}"]: q=ld(f+".npz"); V.append(q["V"]); T.append(q["T"]+k); k+=len(q["V"])
    bv=BVHTree.FromPolygons(np.vstack(V).tolist(),np.vstack(T).tolist())
    for p in ((elf,"Machine") if elf=="ElfGirl" else (elf,)):
        mp=ld(f"puzzle_map_{p}.npz"); C=mp["C"]; nm=[str(s) for s in mp["names"]]; near=ld(f"puzzle_near_{p}.npz"); px,x0,z0=[float(mp[c]) for c in ("px","x0","z0")]
        for n in J[p]:
            if n=="Ledge" or len(J[p][n]["colours"])<2: continue
            q=ld(f"puzzle_{p}_{n}.npz"); v,t,m=q["V"],q["T"],q["M"]; names=[str(s) for s in q["names"]]; a=v[t]; nr=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); ar=np.linalg.norm(nr,axis=1)/2; nr/=np.maximum(2*ar[:,None],1e-12); c=a.mean(1); N=near[n]; i=np.clip(np.rint((c[:,2]-.35*nr[:,2]-z0)/px).astype(int),0,N.shape[0]-1); j=np.clip(np.rint((c[:,0]-.35*nr[:,0]-x0)/px).astype(int),0,N.shape[1]-1)
            want=np.array([names.index(nm[k]) if nm[k] in names else -1 for k in range(len(nm))])[N[i,j]]; s=np.flatnonzero((np.abs(nr[:,1])<.5)&(want!=m)&(want>=0)&(ar>1e-4)); vis={0:0.,25:0.,45:0.,65:0.}; pts=[]
            for f in s.tolist():
                o=Vector(c[f]+nr[f]*.01); u=Vector(nr[f])
                for h,d in enumerate(D):
                    if u.dot(d)>.02 and bv.ray_cast(o,d)[2] is None: g=0 if h==0 else (25,45,65)[(h-1)//12]; vis[g]+=ar[f]; pts.append((c[f],g)); break
            pc=np.array([x for x,_ in pts]) if pts else np.zeros((0,3)); print(f"{p} {n:8s} walls in the other colour {ar[s].sum():6.1f} mm2 | first seen from: front {vis[0]:.1f}, 25deg {vis[25]:.1f}, 45deg {vis[45]:.1f}, 65deg {vis[65]:.1f}", "depth y",(pc[:,1].min().round(1),pc[:,1].max().round(1)) if len(pc) else "",flush=True)
bpy.ops.wm.open_mainfile(filepath=R+"Blender/NPMixUp_Puzzle.blend"); O=bpy.data.objects; S=bpy.context.scene; cd=bpy.data.cameras.new("c"); cd.type="ORTHO"; cd.clip_end=3000; cam=O.new("c",cd); S.collection.objects.link(cam); S.camera=cam; S.render.engine="BLENDER_WORKBENCH"; sh=S.display.shading; sh.light="STUDIO"; sh.color_type="MATERIAL"; sh.show_cavity=False; S.view_settings.view_transform="Standard"; S.render.resolution_x=S.render.resolution_y=900; S.world=S.world or bpy.data.worlds.new("w"); S.world.color=(.45,.45,.45)
for o in O:
    if o.type=="MESH": o.hide_render=not(o.name.startswith("ElfGirl") or o.name=="Backing_Girl"); o.hide_set(False)
for k,d in enumerate(((0,-1,0),(-.9,-.9,0),(.9,-.9,0),(0,-.7,-1),(0,-.7,1),(-1,-.5,-.3))):
    d=Vector(d).normalized(); cd.ortho_scale=48; cam.matrix_world=Matrix.Translation(Vector((48,-74,122))+d*300)@(-d).to_track_quat("-Z","Y").to_matrix().to_4x4(); S.render.filepath=R+f"Renders/2026-12-10_puzzle/_bow{k}.png"; bpy.ops.render.render(write_still=True)
