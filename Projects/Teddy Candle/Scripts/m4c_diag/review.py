# Build M4c_Review scene: exploded linked copies + highlight overlays. Never edits source meshes.
import bpy, numpy as np, dlib, caps
from mathutils import Vector
NS = dlib.NS
BAND_U = 20.0   # 2 mm transition band either side of rim (exterior side)

OFFS = {  # exploded offsets (U)
 'Head':(0,0,260),'Body':(0,0,0),'Arm.L':(260,0,40),'Arm.R':(-260,0,40),'Leg.L':(220,-260,-40),
 'Leg.R':(-220,-260,-40),'Ear.L':(180,0,420),'Ear.R':(-180,0,420),'Tail':(0,320,0),
 'Eyes':(0,-260,300),'Nose':(0,-420,260),'SideNub.L':(440,-120,0)}
COL = {'cap':(0.85,0.12,0.1,1),'band':(1.0,0.55,0.0,1),'rim':(1,0.95,0.1,1),'cross':(0.9,0.0,0.9,1),
       'part':(0.72,0.72,0.72,1),'nub':(0.2,0.6,1.0,1)}

def coll(scene, name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    par = parent or scene.collection
    if c.name not in par.children: par.children.link(c)
    return c

def mesh_from_faces(name, V, F, faces, col, off, push=0.3):
    sel = F[faces]; u, inv = np.unique(sel.ravel(), return_inverse=True)
    VN = dlib.vert_normals(V, F)[u]
    P = V[u] + VN*push + np.array(off)
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], inv.reshape(-1,3).tolist())
    o = bpy.data.objects.new(name, me); o.color = col; col_obj = o
    return o

def curve_from_loops(name, loops, col, off, r=1.5):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=1
    for L in loops:
        s = cu.splines.new('POLY'); s.points.add(len(L)-1)
        for k,p in enumerate(L): s.points[k].co = (*(p+np.array(off)), 1)
        s.use_cyclic_u = True
    o = bpy.data.objects.new(name, cu); o.color = col; return o

def build():
    src = bpy.data.scenes['Scene']
    sc = bpy.data.scenes.get('M4c_Review') or bpy.data.scenes.new('M4c_Review')
    sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length = src.unit_settings.scale_length
    asm = coll(sc, 'R_Assembled');
    if 'Teddy_TripoSegments' not in asm.children: asm.children.link(bpy.data.collections['Teddy_TripoSegments'])
    asmH = coll(sc, 'R_Assembled_Highlights')
    exp = coll(sc, 'R_Exploded'); expH = coll(sc, 'R_Exploded_Highlights')
    for c in (asmH, exp, expH):
        for o in list(c.objects): bpy.data.objects.remove(o)
    for p in dlib.PARTS:
        src_o = bpy.data.objects[p]; off = OFFS[p]
        inst = bpy.data.objects.new('X_'+p, src_o.data)   # linked mesh data, no copy
        inst.matrix_world = src_o.matrix_world; inst.location = Vector(off) + src_o.matrix_world.translation
        inst.color = COL['nub'] if p=='SideNub.L' else COL['part']; exp.objects.link(inst)
        V, F = dlib.arrays(p); d = NS['fd'][p]
        cap0 = d < -0.5
        if p == 'SideNub.L': continue
        a0, b0, _ = dlib.face_adjacency(F)
        lab = dlib.components(len(F), a0, b0, cap0)
        cen0, _, ar0 = dlib.tri_geo(V, F)
        sums = {}
        for l, ar in zip(lab[cap0].tolist(), ar0[cap0].tolist()): sums[l] = sums.get(l, 0) + ar
        keep = {l for l, s in sums.items() if s > 500}   # > 5 mm^2
        cap = cap0 & np.isin(lab, list(keep))
        NS.setdefault('maincap', {})[p] = cap
        # rim verts + band (exterior faces within BAND_U of any rim vert)
        a, b, E = dlib.face_adjacency(F)
        mb = (cap[a] & ~cap[b]) | (cap[b] & ~cap[a])
        rimv = np.unique(E[mb].ravel())
        from mathutils.kdtree import KDTree
        kd = KDTree(len(rimv))
        for i, v in enumerate(rimv): kd.insert(Vector(V[v]), i)
        kd.balance()
        cen, nn, area = dlib.tri_geo(V, F)
        lo, hi = V[rimv].min(0)-BAND_U, V[rimv].max(0)+BAND_U
        cand = np.where(~cap & np.all((cen>lo)&(cen<hi),1))[0]
        near = np.array([kd.find(Vector(cen[i]))[2] < BAND_U for i in cand], bool) if len(cand) else np.zeros(0,bool)
        band = cand[near]
        NS.setdefault('band', {})[p] = band
        big = [c for c in NS['caps'][p]['caps'] if c['area_mm2'] > 5]
        # main-cap-only mask for overlays
        capF = np.where(cap)[0]
        oc = mesh_from_faces('XC_'+p, V, F, capF, COL['cap'], off); expH.objects.link(oc)
        ob = mesh_from_faces('XB_'+p, V, F, band, COL['band'], off); expH.objects.link(ob)
        loops = [V[np.array(l)] for l in caps.order_loops(E[mb]) if len(l) > 30]
        expH.objects.link(curve_from_loops('XR_'+p, loops, COL['rim'], off))
        asmH.objects.link(curve_from_loops('AR_'+p, loops, COL['rim'], (0,0,0), r=1.2))
    # crossings (assembled)
    for (A,B) in [k for k in NS['iface']]:
        ta, tb = dlib.bvh(A), dlib.bvh(B); pr = ta.overlap(tb)
        if not pr: continue
        pr = np.array(pr); VA, FA = dlib.arrays(A); VB, FB = dlib.arrays(B)
        ca, na, _ = dlib.tri_geo(VA, FA); cb, nb, _ = dlib.tri_geo(VB, FB)
        i, j = pr[:,0], pr[:,1]
        cross = ~(((na[i]*nb[j]).sum(1) < -0.95) & (np.abs(((ca[i]-cb[j])*nb[j]).sum(1)) < 0.5))
        fi = np.unique(i[cross])
        if len(fi): asmH.objects.link(mesh_from_faces(f'AX_{A}_{B}', VA, FA, fi, COL['cross'], (0,0,0), push=0.8))
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True
    sh.cavity_type='WORLD'; sh.show_shadows=False
    sc.render.resolution_x, sc.render.resolution_y = 1400, 1050
    sc.render.film_transparent = False
    return sc
