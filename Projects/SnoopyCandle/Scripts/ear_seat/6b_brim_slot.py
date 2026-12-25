"""Clean right-ear tab + matching blind slot in V5_Brim (0.15 mm). Run in the folder with ear/tab.npy: blender -b V2.blend --python 6b_brim_slot.py -- --save-as X"""
import bpy,bmesh,sys,numpy as np
from mathutils import Matrix
out=sys.argv[sys.argv.index("--save-as")+1]; CLR=.15; ZS,ZT=265.45,271.5
if bpy.context.object and bpy.context.object.mode!="OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
sc=bpy.context.scene.collection; tmp=[]; C=np.load("ear/tab.npy")
def prism(P,z0,z1):
    K=len(P); a=np.vstack([np.c_[P,np.full(K,z0)],np.c_[P,np.full(K,z1)]]); m=bpy.data.meshes.new("_t"); m.from_pydata(a.tolist(),[],[list(range(K))[::-1],list(range(K,2*K))]+[(i,(i+1)%K,(i+1)%K+K,i+K) for i in range(K)]); b=bmesh.new(); b.from_mesh(m); bmesh.ops.triangulate(b,faces=b.faces,ngon_method="EAR_CLIP")
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    b.to_mesh(m); b.free(); o=bpy.data.objects.new("_t",m); sc.objects.link(o); tmp.append(o); return o
def boo(o,x,op):
    m=o.modifiers.new("b","BOOLEAN"); m.operation=op; m.object=x; m.solver="MANIFOLD"; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); assert len(me.polygons),op; o.data=me
def st(o,t):
    b=bmesh.new(); b.from_mesh(o.data); seen=set(); sh=[]; kill=[]
    for v in b.verts:
        if v in seen: continue
        q=[v]; g=[v]; seen.add(v)
        while q:
            for e in q.pop().link_edges:
                for y in e.verts:
                    if y not in seen: seen.add(y); q.append(y); g.append(y)
        sh.append((len(g),np.ptp(np.array([x.co for x in g]),axis=0).round(2).tolist()))
        if t=="new" and len(g)<60: kill+=g
    if kill: bmesh.ops.delete(b,geom=kill,context="VERTS"); b.to_mesh(o.data)
    print("[",t,o.name,"faces",len(b.faces),"nonmanifold",sum(not e.is_manifold for e in b.edges),"shells",sorted(sh)[::-1][:5],"vol",round(b.calc_volume(),1)); b.free()
def bake(o): w=o.copy(); w.data=o.data.copy(); sc.objects.link(w); w.data.transform(o.matrix_world); w.matrix_world.identity(); tmp.append(w); return w
def back(w,o): n=o.data.name; me=w.data.copy(); me.transform(o.matrix_world.inverted()); o.data=me; me.name=n
def offset(P,d):   # mitred offset of a CCW polygon
    a=.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]); P=P if a>0 else P[::-1]; e=np.roll(P,-1,0)-P; e/=np.linalg.norm(e,axis=1)[:,None]; nn=np.stack([e[:,1],-e[:,0]],1); q=np.roll(nn,1,0)+nn; return P+d*2*q/np.sum(q*q,1)[:,None]
E,Br=bpy.data.objects["V5_PlushEarR"],bpy.data.objects["V5_Brim"]; w,b=bake(E),bake(Br); st(w,"old"); st(b,"old")
boo(w,prism(np.array([[490,-40],[545,-40],[545,40],[490,40]],float),ZS+.02,280),"DIFFERENCE"); boo(w,prism(C,ZS-1.,ZT),"UNION"); st(w,"new")
boo(b,prism(offset(C,CLR),250,ZT+CLR),"DIFFERENCE")
for dz in(.1,): c=bake(E); c.data=w.data.copy(); c.data.transform(Matrix.Translation((0,0,dz))); boo(b,c,"DIFFERENCE")
st(b,"new"); back(w,E); back(b,Br)
for o in tmp: bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False,copy=True); print("[ WROTE",out)
