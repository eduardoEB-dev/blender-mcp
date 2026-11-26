# Pass 2 on _EyesMirrorClean: remaining zero-area faces -> weld coincident verts (remove_doubles 1e-5 on that face only), else collapse/rotate; report reject reasons. NEVER saves.
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=462.872; C0=Vector((479.07,-53.40,245.14)); C0L=Vector((2*P-C0.x,C0.y,C0.z))
a=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyesMirror']; o=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyesMirrorClean']
TA=BVHTree.FromPolygons([v.co.copy() for v in a.data.vertices],[tuple(p.vertices) for p in a.data.polygons])
bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
def near(p): return min((p-C0L).length,(p-C0).length)<45
def degs(b): return [f for f in b.faces if f.calc_area()<1e-7 and near(f.calc_center_median())]
def ncross(b,c):
    b.verts.index_update(); LF=[f for f in b.faces if (f.calc_center_median()-c).length<3]; fl=[[v.index for v in f.verts] for f in LF]
    T=BVHTree.FromPolygons([v.co for v in b.verts],fl); return sum(1 for i,j in T.overlap(T) if i<j and not set(fl[i])&set(fl[j]))
print('start zero-area',len(degs(bm)))
failed=[]; done=0
for k in range(30):
    Dl=[f for f in degs(bm) if not any((f.calc_center_median()-q).length<1e-4 for q in failed)]
    if not Dl: break
    f=Dl[0]; cen=f.calc_center_median().copy(); c0=ncross(bm,cen)
    bm.verts.index_update(); bm.edges.index_update()
    vi=[v.index for v in f.verts]; es=sorted(f.edges,key=lambda e:e.calc_length()); si,li=es[0].index,es[-1].index
    def folds(b):
        L=[g for g in b.faces if (g.calc_center_median()-cen).length<0.6 and g.calc_area()>1e-7]
        return sum(1 for g in L if any(h.calc_area()>1e-7 and g.normal.dot(h.normal)<-0.9 for e in g.edges for h in e.link_faces if h!=g))
    fold0=folds(bm); tried=[]
    for mode in ('weld','collapse','rotate'):
        bk=bm.copy(); bk.verts.ensure_lookup_table(); bk.edges.ensure_lookup_table()
        if mode=='weld':
            if es[0].calc_length()>1e-5: bk.free(); continue
            bmesh.ops.remove_doubles(bk,verts=[bk.verts[i] for i in vi],dist=1e-5)
        elif mode=='collapse': bmesh.ops.collapse(bk,edges=[bk.edges[si]],uvs=False)
        else:
            if bmesh.utils.edge_rotate(bk.edges[li],True) is None: bk.free(); tried.append('rotate:impossible'); continue
        bk.normal_update()
        man=all(e.is_manifold for e in bk.edges if (e.verts[0].co-cen).length<0.6)
        loc=[g for g in bk.faces if (g.calc_center_median()-cen).length<0.6 and g.calc_area()>1e-7]
        flip=sum(1 for g in loc if any(h.calc_area()>1e-7 and g.normal.dot(h.normal)<-0.9 for e in g.edges for h in e.link_faces if h!=g))
        dev=max((TA.find_nearest(v.co,1)[3] for g in loc for v in g.verts),default=0); cr=ncross(bk,cen)
        newdeg=sum(1 for g in bk.faces if g.calc_area()<1e-7 and (g.calc_center_median()-cen).length<0.6)
        okk=man and flip<=fold0 and dev<1e-3 and cr<=c0
        tried.append('%s:%s(man %s fold %d/%d dev %.1e cross %d->%d deg_left %d)'%(mode,'OK' if okk else 'no',man,flip,fold0,dev,c0,cr,newdeg))
        if okk: bm.free(); bm=bk; done+=1; break
        bk.free()
    else:
        failed.append(cen)
    print(' rL %.2f rR %.2f:'%((cen-C0L).length,(cen-C0).length),'; '.join(tried))
bm.normal_update()
print('fixed %d | remaining zero-area near eyes %d | nonmanifold %d open %d winding %d'%(done,len(degs(bm)),sum(not e.is_manifold for e in bm.edges),sum(e.is_boundary for e in bm.edges),sum(1 for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous)))
for f in degs(bm): c=f.calc_center_median(); print('  left at rL %.2f rR %.2f'%((c-C0L).length,(c-C0).length))
bm.to_mesh(o.data); bm.free(); o.data.update()
