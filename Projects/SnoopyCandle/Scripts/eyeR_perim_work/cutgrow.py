# Tapered grow of EyeR cutters: offset ALLOW along smoothed normals, 0 near uncut head surface (f4) -> visible outline unchanged. New hidden objects _CUT_EyeR_JoinG/_CUT_EyeR_DomeG. NEVER saves.
import bpy, bmesh, numpy as np, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ALLOW=float(os.environ.get('ALLOW','0.04')); T0=float(os.environ.get('T0','0.05')); T1=float(os.environ.get('T1','0.5'))
SD='G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/eyeR_perim_work/'
S=np.load(SD+'f4.npz'); V=S['V']; F=[S['lv'][s:s+t].tolist() for s,t in zip(S['ls'],S['lt'])]
src=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']; Ms=src.matrix_world
TH=BVHTree.FromPolygons([Ms@Vector(p) for p in V],F)
for name in ('_CUT_EyeR_Join','_CUT_EyeR_Dome'):
    o=bpy.data.objects[name]; M=o.matrix_world; R3=M.to_3x3(); R3i=R3.inverted()
    gname=name+'G'; g=bpy.data.objects.get(gname)
    if g: m=g.data; bpy.data.objects.remove(g); bpy.data.meshes.remove(m)
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bm.normal_update()
    N=[(R3@v.normal).normalized() for v in bm.verts]
    for _ in range(3):
        N=[(N[v.index]+sum((N[e.other_vert(v).index] for e in v.link_edges),Vector())).normalized() for v in bm.verts]
    offs=[]
    for v in bm.verts:
        p=M@v.co; h=TH.find_nearest(p,T1+0.1); d=h[3] if h[0] is not None else 1e9
        s=min(1,max(0,(d-T0)/(T1-T0))); s=s*s*(3-2*s); offs.append(ALLOW*s)
    for v in bm.verts: v.co=v.co+R3i@(N[v.index]*offs[v.index])
    me=bpy.data.meshes.new(gname); bm.to_mesh(me); bm.free()
    g=bpy.data.objects.new(gname,me); g.matrix_world=M.copy()
    for c in o.users_collection: c.objects.link(g)
    g.hide_set(True)
    vs=[M@x.co for x in me.vertices]; fl=[tuple(p.vertices) for p in me.polygons]; T=BVHTree.FromPolygons(vs,fl)
    si=sum(1 for i,j in T.overlap(T) if i<j and not set(fl[i])&set(fl[j]))
    b2=bmesh.new(); b2.from_mesh(me); vol=b2.calc_volume(signed=True)*M.to_scale()[0]**3; b2.free()
    b3=bmesh.new(); b3.from_mesh(o.data); vol0=b3.calc_volume(signed=True)*M.to_scale()[0]**3; b3.free()
    offs=np.array(offs); print('%s: verts %d, full-offset %d, tapered %d, zero %d | self-int %d | vol %.2f -> %.2f'%(gname,len(offs),(offs>ALLOW*0.999).sum(),((offs>0)&(offs<ALLOW*0.999)).sum(),(offs==0).sum(),si,vol0,vol))
