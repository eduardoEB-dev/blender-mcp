"""V3 step 3: foot + tail sockets. blender -b s2.blend --python joint.py -- out.blend"""
import bpy,bmesh,sys,numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
out=sys.argv[-1]; D=bpy.data; col=D.objects['V5_Body'].users_collection[0]; body=D.objects['V5_Body']; F=32.92; CX=462.7
def bm(o): b=bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); return b
def st(o): b=bm(o); r=(round(b.calc_volume()/1000,2),sum(not e.is_manifold for e in b.edges)); b.free(); return r
def mk(n,V,fs):
    m=D.meshes.new(n); m.from_pydata(np.asarray(V).tolist(),[],fs); b=bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if b.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(b,faces=b.faces)
    b.to_mesh(m); b.free(); o=D.objects.new(n,m); col.objects.link(o); return o
def grid(P,nr,na): I=lambda i,j:i*na+j%na; return np.vstack([P,P[:na].mean(0),P[-na:].mean(0)]),[(I(i,j),I(i,j+1),I(i+1,j+1),I(i+1,j)) for i in range(nr-1) for j in range(na)]+[(nr*na,I(0,j+1),I(0,j)) for j in range(na)]+[(nr*na+1,I(nr-1,j),I(nr-1,j+1)) for j in range(na)]
def cut(o,c,op='DIFFERENCE'):
    m=o.modifiers.new('b','BOOLEAN'); m.operation=op; m.object=c; m.solver='MANIFOLD'; bpy.context.view_layer.update(); me=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; D.objects.remove(c)
def vol(a,b_):
    c=a.copy(); c.data=a.data.copy(); col.objects.link(c); d=b_.copy(); d.data=b_.data.copy(); col.objects.link(d); cut(c,d,'INTERSECT'); b=bm(c); v=b.calc_volume(); b.free(); D.objects.remove(c); return round(v,3)
b=bm(body); T=BVHTree.FromBMesh(b); b.free(); q=np.load('cut.npz'); skin=lambda p:(lambda h:(Vector(p)-h[0]).dot(h[1]))(T.find_nearest(Vector(p)))
for k in 'LR':
    w=np.load(f'V6_Foot{k}_raw.npz'); P,ax,O=w['P'],w['q'],w['O']; nt,nf=int(w['nt']),int(w['nf']); d=(P-O)@ax; vis=[i for i in range(0,len(P),5) if d[i]>-5 and P[i,2]>F-.2 and skin(P[i])>-1.2]; dp=max(d[i] for i in vis)+.8
    print('@ foot',k,'flat back at',round(float(dp),2),'mm behind foot centre, foot depth',round(float(dp-d.min()),1))
    o=D.objects['V6_Foot'+k]; m=o.data; n=len(m.vertices); c=np.empty(n*3); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); e=(c-O)@ax; c-=np.maximum(e-dp,0)[:,None]*ax; m.vertices.foreach_set('co',c.ravel()); m.update(); print('@',o.name,st(o),'glue face mm2',round(sum(p.area for p in m.polygons if abs(p.normal.dot(Vector(ax)))>.9999 and (np.array(p.center)-O)@ax>dp-.01)))
    C=q[k].copy(); e=(C-O)@ax; C-=np.maximum(e-dp-.3,0)[:,None]*ax; cut(body,mk('_c',*grid(C,nt,nf))); print('@ body after socket',k,st(body))
f=q['fin']; n=len(f); V=np.vstack([np.c_[np.full(n,CX-.95),f],np.c_[np.full(n,CX+.95),f]]); cut(body,mk('_f',V,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])); print('@ body after fin',st(body))
t=np.load('tail_cut.npz'); cut(body,mk('_t',*grid(t['P'],int(t['nr']),int(t['na'])))); print('@ body after tail socket',st(body))
b=bmesh.new(); b.from_mesh(body.data); seen=set(); G=[]
for v in b.verts:
    if v in seen: continue
    s=[v]; g=[v]; seen.add(v)
    while s:
        for e in s.pop().link_edges:
            for y in e.verts:
                if y not in seen: seen.add(y); s.append(y); g.append(y)
    G.append(g)
G.sort(key=len); print('@ body pieces',[(len(g),np.ptp(np.array([v.co for v in g]),0).round(2).tolist()) for g in G])
for g in G[:-1]: bmesh.ops.delete(b,geom=g,context='VERTS')
b.to_mesh(body.data); b.free(); print('@ body final',st(body))
P=[D.objects[n] for n in('V6_FootL','V6_FootR','V6_Tail','V5_PlushArmL','V5_PlushArmR','V5_Head')]
for o in P: print('@ overlap body /',o.name,vol(body,o),'mm3')
print('@ overlap FootL/FootR',vol(P[0],P[1]))
# straight push-in test: slide each part out along its axis, it must stay clear
def slide(o,ax):
    b=bm(body); B=BVHTree.FromBMesh(b); b.free(); r=[]
    for s in(0,1,3,6,10,15,22,30): c=bm(o); [setattr(v,'co',v.co-Vector(ax)*s) for v in c.verts]; r.append((s,len(BVHTree.FromBMesh(c).overlap(B)))); c.free()
    return r
print('@ slide L',slide(P[0],np.load('V6_FootL_raw.npz')['q'])); print('@ slide R',slide(P[1],np.load('V6_FootR_raw.npz')['q'])); print('@ slide tail',slide(P[2],t['axis']))
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False); print('@ WROTE',out)
