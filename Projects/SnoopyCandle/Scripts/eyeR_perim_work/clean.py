# Fresh FIT = copy of approved RC, then local (<24mm) cleanup: dissolve degenerate, coplanar edge flips for slivers. NEVER saves.
import bpy, bmesh, math
from mathutils import Vector
RC='_TMP_Head_V5SmoothEyes_EyeRRecut'; FIT='_TMP_Head_V5SmoothEyes_EyeRFit'
C0=Vector((479.07,-53.40,245.14)); RAD=24.0
rc=bpy.data.objects[RC]; old=bpy.data.objects.get(FIT)
if old: m=old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m)
fit=rc.copy(); fit.data=rc.data.copy(); fit.name=FIT; fit.data.name=FIT
for c in rc.users_collection: c.objects.link(fit)
rc.hide_set(True); fit.hide_set(False)
M=fit.matrix_world
bm=bmesh.new(); bm.from_mesh(fit.data)
def loc(f): return (M@f.calc_center_median()-C0).length<RAD
def q(f):
    a=f.calc_area(); L=max(e.calc_length() for e in f.edges); return 4*a/(math.sqrt(3)*L*L) if L>0 else 0
def nsl(): return sum(1 for f in bm.faces if loc(f) and q(f)<0.02)
def folds(): return sum(1 for e in bm.edges if len(e.link_faces)==2 and (M@e.verts[0].co-C0).length<RAD and e.link_faces[0].normal.dot(e.link_faces[1].normal)<-0.5)
print('start: verts %d slivers %d folds %d'%(len(bm.verts),nsl(),folds()))
for it in range(3):
    E=[e for e in bm.edges if (M@e.verts[0].co-C0).length<RAD]
    bmesh.ops.dissolve_degenerate(bm,dist=0.003,edges=E)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3 and loc(f)])
    nf=0
    for e in [e for e in bm.edges if len(e.link_faces)==2 and (M@e.verts[0].co-C0).length<RAD]:
        if not e.is_valid or len(e.link_faces)!=2: continue
        f1,f2=e.link_faces
        if len(f1.verts)!=3 or len(f2.verts)!=3: continue
        if min(q(f1),q(f2))>=0.1: continue
        if f1.normal.dot(f2.normal)<0.995: continue
        a,b=e.verts; c=[v for v in f1.verts if v not in (a,b)][0]; d=[v for v in f2.verts if v not in (a,b)][0]
        if c==d or bm.edges.get((c,d)): continue
        # new tris (c,d,a),(d,c,b) quality
        def tq(p,r,s):
            ar=((r-p).cross(s-p)).length/2; L=max((r-p).length,(s-r).length,(p-s).length); return 4*ar/(math.sqrt(3)*L*L) if L>0 else 0
        if min(tq(c.co,d.co,a.co),tq(d.co,c.co,b.co))<=min(q(f1),q(f2))*1.2: continue
        # keep orientation consistent: new normals must agree
        n0=f1.normal.copy(); ne=bmesh.utils.edge_rotate(e,True)
        if ne is None: continue
        if any(f.normal_update() or f.normal.dot(n0)<0.99 for f in ne.link_faces):
            bmesh.utils.edge_rotate(ne,True); continue
        nf+=1
    bm.normal_update()
    print('iter %d: flips %d verts %d slivers %d folds %d'%(it,nf,len(bm.verts),nsl(),folds()))
nm=sum(1 for e in bm.edges if not e.is_manifold); wn=sum(1 for e in bm.edges if len(e.link_faces)==2 and not e.is_contiguous)
print('nonmanifold %d winding %d'%(nm,wn))
bm.to_mesh(fit.data); bm.free(); fit.data.update()
