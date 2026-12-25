"""Step 13 (1/3): refine tail skin + ring round its seat, export. -- mid.blend"""
import bpy,bmesh,sys,numpy as np
from mathutils.bvhtree import BVHTree
D=bpy.data; t=D.objects["V5_PlushTail"]; TB=BVHTree.FromPolygons([t.matrix_world@v.co for v in t.data.vertices],[tuple(p.vertices) for p in t.data.polygons])
R=lambda p: p[:,1]-(65.5+.2*(p[:,2]-45)); C=np.array([462,-11,75.])
for n in("V5_PlushTail","V5_Body","V5_PlushFeet"):
    o=D.objects[n]; me=o.data; off=np.array(o.matrix_world.translation); b=bmesh.new(); b.from_mesh(me)
    def reg():
        p=np.array([v.co[:] for v in b.verts])+off
        if n=="V5_PlushTail": return p,R(p)>-.02
        k=np.zeros(len(p),bool); b.normal_update(); q=np.where((np.abs(p[:,0]-461)<22)&(p[:,1]>50)&(p[:,2]>36)&(p[:,2]<86)&(R(p)>-6.5+0*p[:,0]))[0]; b.verts.ensure_lookup_table()
        for i in q:
            h=TB.find_nearest(p[i],6.)
            if h[3] is None or h[3]>6: continue
            u=p[i]-C; u/=np.linalg.norm(u)
            if np.dot(b.verts[i].normal[:],u)>.5 and not(h[3]<.2 and R(p[i:i+1])[0]<-3): k[i]=True
        return p,k
    p,k=reg(); b.verts.index_update(); bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3 and any(k[v.index] for v in f.verts)])
    for it in range(12):
        p,k=reg(); b.verts.index_update(); m0=0
        for L,_,e in sorted([(e.calc_length(),i,e) for i,e in enumerate(b.edges) if k[e.verts[0].index] and k[e.verts[1].index] and e.calc_length()>.6],key=lambda x:-x[0]):
            fs=list(e.link_faces)
            if len(fs)!=2 or any(len(f.verts)!=3 for f in fs) or any(y.calc_length()>L+1e-7 for f in fs for y in f.edges): continue
            op=[next(v for v in f.verts if v not in e.verts) for f in fs]
            if op[0] is op[1]: continue
            m=bmesh.utils.edge_split(e,e.verts[0],.5)[1]; m0+=1
            for f,q in zip(fs,op): bmesh.utils.face_split(f,m,q)
        if not m0: break
    p,k=reg(); print("[",n,"faces",len(me.polygons),"->",len(b.faces),"region",k.sum(),"nm",sum(not e.is_manifold for e in b.edges)); b.to_mesh(me); b.free(); me.calc_loop_triangles()
    np.savez("t_"+n+".npz",p=np.array([v.co[:] for v in me.vertices])+off,k=k,t=np.array([x.vertices[:] for x in me.loop_triangles]))
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=False,copy=True)
