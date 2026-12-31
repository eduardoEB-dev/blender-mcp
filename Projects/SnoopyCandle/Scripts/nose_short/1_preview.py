"""blender -b V3.blend --python 1_preview.py -- <render dir> [out.blend]   V3 only read"""
import bpy,bmesh,sys,os,numpy as np
from mathutils import Vector,Matrix
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from shape import *
a=sys.argv[sys.argv.index("--")+1:]; RD=a[0]
o=bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"]; M=np.array(o.matrix_world); n=len(o.data.vertices); co=np.empty(n*3); o.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); w=co@M[:3,:3].T+M[:3,3]
out=-np.array((.01192,.91359,-.40647)); out/=np.linalg.norm(out); X=np.cross([0,0,1],out); X/=np.linalg.norm(X); Y=np.cross(out,X); c=(w.min(0)+w.max(0))/2
h=(w-c)@out; z0=h.min(); P=np.c_[(w-c)@X,(w-c)@Y,h-z0]; o.data.calc_loop_triangles(); T=np.array([t.vertices[:] for t in o.data.loop_triangles])
N,mv,info=reshape(P,T); w2=w+(N-P)@np.array([X,Y,out]); new=(w2-M[:3,3])@np.linalg.inv(M[:3,:3]).T
print("[",info,"height",P[:,2].max(),"->",N[:,2].max(),"size",np.ptp(P,0).round(2),"->",np.ptp(N,0).round(2),"moved",mv.sum(),"of",len(P),"lowest moved h",P[mv,2].min(),"moved below A",(np.abs(N-P).max(1)[P[:,2]<=A]>0).sum())
sc=bpy.context.scene; sc.render.engine="BLENDER_WORKBENCH"; sh=sc.display.shading; sh.light="STUDIO"; sh.color_type="OBJECT"; sh.show_cavity=True; sc.render.resolution_x=900; sc.render.resolution_y=800; sc.render.resolution_percentage=100; sc.view_settings.view_transform="Standard"
for q in bpy.data.objects:
    k=q.name; q.color=(.9,.9,.9,1)
    if q.type=="MESH":
        if any(s in k for s in("Nose","Ear","Eye")) and "dome" not in k.lower(): q.color=(.05,.05,.05,1)
        if "Hat" in k or "Brim" in k: q.color=(.35,.22,.12,1)
        if "Tongue" in k: q.color=(.9,.3,.4,1)
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type="ORTHO"; cam.data.ortho_scale=150; cam.data.clip_end=5000; cam.data.clip_start=1
t=Vector(c)+Vector((0,30,5)); V={"side":(1,0,0),"front":(0,-1,.05),"angle":(.75,-.8,.35)}
def shots(tag):
    for k,d in V.items():
        d=Vector(d).normalized(); cam.location=t+d*600; cam.rotation_euler=d.to_track_quat("Z","Y").to_euler(); sc.render.filepath=os.path.join(RD,f"_{tag}_{k}.png"); bpy.ops.render.render(write_still=True)
shots("before"); o.data.vertices.foreach_set("co",new.ravel()); o.data.update(); shots("after")
from mathutils.bvhtree import BVHTree
b=bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); bt=BVHTree.FromBMesh(b)
def inside(p): return bt.ray_cast(Vector(p),Vector((.123,.456,.881)))
f=np.cross(N[T[:,1]]-N[T[:,0]],N[T[:,2]]-N[T[:,0]]); f0=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); dm=mv[T].all(1); s0=np.sign((f0[dm]*(P[T[dm]].mean(1)-[0,1.6,5])).sum(1).mean()); print("[ dome triangles facing inward",int((s0*(f[dm]*(N[T[dm]].mean(1)-[0,1.6,2.5])).sum(1)<0).sum()),"of",dm.sum(),"min area",(np.linalg.norm(f[dm],axis=1)/2).min())
hd=bmesh.new(); q=bpy.data.objects["V5_Head"]; hd.from_mesh(q.data); hd.transform(q.matrix_world); print("[ face pairs nose/head touching",len(bt.overlap(BVHTree.FromBMesh(hd))))
pk=[i for i in np.where(pocket(*P.T)&(P[:,2]>4))[0]]; sk=N[mv]; print("[ pocket roof points",len(pk),"thinnest wall above",min(np.linalg.norm(sk-N[i],axis=1).min() for i in pk).round(2))
print("[ open/bad edges",sum(not e.is_manifold for e in b.edges),"volume",b.calc_volume())
if len(a)>1: 
    bpy.data.objects.remove(cam); bpy.ops.wm.save_as_mainfile(filepath=a[1],copy=True,compress=False); print("[ saved",a[1])
