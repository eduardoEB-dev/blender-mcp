"""fuzzy masks for the white skin + hat cuff (user 2026-12-26), on ok/*.npz in assembled position -> mask/<Part>.npy (True = fuzzy) + preview render. blender -b --python 3_fuzzy.py -- outdir"""
import bpy,sys,glob,os,json,numpy as np
from mathutils.bvhtree import BVHTree; from mathutils import Vector
OUT=sys.argv[-1]; FUZ=["Body","Head","ArmL","ArmR","FootL","FootR","Tail","Cuff"]; R=1.2; F=32.92
M={os.path.basename(f)[:-4]:(lambda z:(z["v"],z["t"]))(np.load(f)) for f in glob.glob("ok/*.npz")}
T={k:BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True) for k,(v,t) in M.items()}
i=np.arange(96)+.5; ph=np.arccos(1-2*i/96); th=np.pi*(1+5**.5)*i; DIR=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]
rep={}
for k in FUZ:
    v,t=M[k]; near=np.zeros(len(v),bool); by={}
    for o,(q,_) in M.items():
        if o==k: continue
        ix=np.where(((v>=q.min(0)-R)&(v<=q.max(0)+R)).all(1)&~near)[0]; h=[j for j in ix if T[o].find_nearest(v[j],R)[0] is not None]; near[h]=True
        if h: by[o]=len(h)
    p=v[t]; cr=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); ar=np.linalg.norm(cr,axis=1)/2; n=cr/np.maximum(2*ar,1e-15)[:,None]; c=p.mean(1)
    f=~near[t].any(1); floor=(v[:,2]<F+R); f&=~floor[t].any(1); cand=np.where(f)[0]; hid=np.zeros(len(t),bool)
    trees=list(T.values())
    for j in cand:
        o=Vector(c[j]+n[j]*.02); D=DIR[DIR@n[j]>.15]; ok=0
        for d in D:
            d=Vector(d)
            if all(tr.ray_cast(o,d,400)[0] is None for tr in trees): ok+=1; break
        hid[j]=not ok
    f&=~hid
    # connected patches (shared edge): drop fuzzy specks < 15 mm2 and fill smooth specks < 3 mm2 that are not joints
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); o=np.lexsort(e.T); a=np.tile(np.arange(len(t)),3)[o].reshape(-1,2)
    def comp(sel):
        par=np.arange(len(t))
        g=a[sel[a[:,0]]&sel[a[:,1]]]
        while True:
            m=np.minimum(par[g[:,0]],par[g[:,1]]); q=par.copy(); np.minimum.at(q,g[:,0],m); np.minimum.at(q,g[:,1],m); q=q[q]
            if (q==par).all(): return par
            par=q
    lab=comp(f); s=np.bincount(lab,ar*f,len(t)); f&=s[lab]>=15
    sm=~f&~near[t].any(1)&~floor[t].any(1); lab=comp(~f); s=np.bincount(lab,ar*~f,len(t)); f|=sm&(s[lab]<3)
    np.save("mask/"+k+".npy",f); rep[k]=dict(fuzzy_mm2=round(float(ar[f].sum())),smooth_mm2=round(float(ar[~f].sum())),hidden_mm2=round(float(ar[hid].sum())),near=by); print("[",k,rep[k],flush=True)
json.dump(rep,open("mask/report.json","w"),indent=1)
# preview: fuzzy = teal, smooth white parts = orange, rest grey
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mat(n,c): m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); return m
A,B,C=mat("fuzzy",(.05,.55,.55)),mat("smooth",(1,.45,.1)),mat("other",(.6,.6,.6)); O={}
for k,(v,t) in M.items():
    m=bpy.data.meshes.new(k); m.from_pydata(v.tolist(),[],t.tolist()); [m.materials.append(x) for x in((A,B) if k in FUZ else (C,))]
    if k in FUZ: m.polygons.foreach_set("material_index",(~np.load("mask/"+k+".npy")).astype(int))
    O[k]=bpy.data.objects.new(k,m); S.collection.objects.link(O[k])
cd=bpy.data.cameras.new("c"); cd.type='ORTHO'; cam=bpy.data.objects.new("c",cd); S.collection.objects.link(cam); S.camera=cam; S.render.engine='BLENDER_WORKBENCH'; S.display.shading.color_type='MATERIAL'; S.display.shading.light='STUDIO'; S.display.shading.show_cavity=True; S.render.resolution_x=1100; S.render.resolution_y=1100; S.world=bpy.data.worlds.new("w")
def shot(n,d,tgt=(462,0,175),sc=310):
    d=Vector(d).normalized(); cam.location=Vector(tgt)-d*700; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cd.ortho_scale=sc; cd.clip_end=2000; S.render.filepath=OUT+"/"+n; bpy.ops.render.render(write_still=True)
shot("fuzzy_front.png",(.35,1,-.2)); shot("fuzzy_back.png",(-.5,-1,-.15)); shot("fuzzy_under.png",(.3,.6,1))
for k,d in dict(ArmL=(-120,0,0),ArmR=(120,0,0),FootL=(-60,-110,0),FootR=(60,-110,0),Tail=(0,90,0),Head=(0,0,110),Hat=(0,0,220),Cuff=(0,0,220),Brim=(0,0,200),EarL=(-90,0,130),EarR=(90,0,130),Nose=(0,-60,110),Tongue=(0,-90,50)).items(): O[k].location=d
for k in("EyeL","EyeR","DomeL","DomeR","NeckPeg","GlueKey12","GlueKey13","BiscuitL1","BiscuitL2","BiscuitR1","BiscuitR2"): O[k].hide_render=True
shot("fuzzy_apart_front.png",(.35,1,-.25),(462,0,230),520); shot("fuzzy_apart_back.png",(-.4,-1,.35),(462,0,230),520)
print("[ DONE")
