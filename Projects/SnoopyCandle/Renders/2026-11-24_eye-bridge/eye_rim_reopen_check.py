import bpy, json, numpy as np, bmesh, runpy, math
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
P=Path(r"G:/Blender/blender-mcp/Projects/SnoopyCandle")
O=P/"Renders/2026-11-24_eye-bridge"
F=P/"Blender/ChubbyBeagleCandle_EyeRimRepair.blend"
assert Path(bpy.data.filepath)==F
scene=bpy.context.scene
a=bpy.data.objects["_TMP_Head_V5SmoothEyes_UpperFace"]
b=bpy.data.objects["_TMP_ChubbyBeagle_ScreenLeft_Notch_Preview"]
assert b.visible_get() and not a.visible_get() and b.data!=a.data
eyes=["_TMP_V5_EyeL_SmoothJoin","V5_EyeL_dome","_TMP_V5_EyeR_SmoothJoin","V5_EyeR_dome"]
assert all(bpy.data.objects[n].visible_get() for n in eyes)
parts=eyes+["V5_PlushNose"]
frame=json.loads((O/"eye_rim_finish_geometry.json").read_text())
def world(o):
    return np.array([o.matrix_world@v.co for v in o.data.vertices])
A,B=world(a),world(b)
assert A.shape==B.shape
delta=np.linalg.norm(B-A,axis=1)
pts=json.loads((P/"Scripts/under_eye_reference_points.json").read_text())
kd=KDTree(len(A))
for i,p in enumerate(A):
    kd.insert(p,i)
kd.balance()
reference={i for p in pts for _,i,_ in kd.find_range(p,0.38)}
deltas={"max":float(delta.max()),"ref_max":float(delta[list(reference)].max())}
def diag(o):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.index_update()
    d={"verts":len(bm.verts),"edges":len(bm.edges),"faces":len(bm.faces),
       "open":sum(e.is_boundary for e in bm.edges),
       "nonmanifold":sum(not e.is_manifold for e in bm.edges),
       "winding":sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
       "tiny":sum(f.calc_area()<1.e-8 for f in bm.faces)}
    for name,ids in (("changed",set(np.flatnonzero(delta>.012))),("reference",reference)):
        angles=[math.degrees(e.calc_face_angle()) for e in bm.edges if e.is_manifold and all(v.index in ids for v in e.verts) and all(f.calc_area()>.0003 for f in e.link_faces)]
        d[name+"_dihedral"]=[len(angles),float(np.percentile(angles,95)),float(max(angles))] if angles else []
    bm.free()
    return d
def tree(o):
    return BVHTree.FromPolygons(world(o).tolist(),[tuple(p.vertices) for p in o.data.polygons])
eyes_t=[tree(bpy.data.objects[n]) for n in eyes]
change_ids=np.flatnonzero(delta>1.e-5)
clearance=[]
for i in change_ids:
    for eye,t in zip(eyes,eyes_t):
        p,n,_,gap=t.find_nearest(Vector(A[i]),4)
        pp,nn,_,g=t.find_nearest(Vector(B[i]),4)
        if p is None or pp is None: continue
        first=(Vector(A[i])-p).dot(n)
        after=(Vector(B[i])-pp).dot(nn)
        clearance.append([i,eye,first,after])
stats={"topology":[diag(a),diag(b)],"displacement":deltas,"ref_vertices":len(reference),
       "min_signed_clearance_changed":min((x[3] for x in clearance),default=None),
       "new_negative_clearance_samples":[[int(i),eye,h,v] for i,eye,h,v in clearance if h>=0 and v<0],
       "visible_head":b.name,"eyes":[{"name":n,"matrix":[list(v) for v in bpy.data.objects[n].matrix_world],"verts":len(bpy.data.objects[n].data.vertices)} for n in eyes]}
(O/"eye_rim_reopened_checks.json").write_text(json.dumps(stats,indent=2))
print("REOPENED",json.dumps(stats)[:1950],flush=True)
render=runpy.run_path(str(P/"Scripts/under_eyeR_work/blrend.py"))["render"]
views={"fitted":((460,-60,239),(0,-.985,.17),74),
       "bridge":((463,-62,241),(0,-.985,.17),23),
       "grazing":((463,-62,241),(.53,-.83,.17),30),
       "face":((458,-20,223),(0,-.94,.342),125)}
colors={a.name:(.73,.69,.62,1),b.name:(.73,.69,.62,1),
        "V5_PlushNose":(.27,.23,.20,1),**{n:(.30,.49,.61,1) for n in eyes}}
accessories=[n for n in ("V5_PlushEarL","V5_PlushEarR","_TMP_Hat_GreenCurve","V5_PlushTongue") if bpy.data.objects.get(n) and bpy.data.objects[n].visible_get()]
colors.update({n:(.50,.38,.28,1) for n in accessories})
for phase,obj in [("before",a),("after",b)]:
    for f in obj.data.polygons:
        f.use_smooth=False
    scene.display.shading.show_shadows=False
    for label,v in views.items():
        extras=accessories if label=="face" else []
        render({label:v},[obj.name,*parts,*extras],str(O),"final_"+phase+"_",colors,res=(1400,980))
    render({"mask":views["fitted"]},[obj.name,*parts],str(O),"_unused_"+phase+"_",colors,res=(1400,980))
    scene.display.shading.light="FLAT"
    for n in [obj.name,*parts]:
        bpy.data.objects[n].color=(0,0,0,1)
    for i,n in enumerate(eyes):
        bpy.data.objects[n].color=[(1,0,0,1),(0,1,0,1),(0,0,1,1),(1,1,0,1)][i]
    scene.render.filepath=str(O/("final_mask_"+phase+".png"))
    bpy.ops.render.render(write_still=True)


import sys
sys.path.insert(0,r"C:/Users/eduar/.agents/skills/blender-asset-qa/scripts")
import self_intersect as si
import qa_check
qa=qa_check.run(objects=[a.name,b.name],profile="print",max_tris=0,uv=False)
(O/"eye_rim_asset_qa.json").write_text(json.dumps(qa,indent=2))
def tris(o):
    o.data.calc_loop_triangles()
    return np.array([t.vertices[:] for t in o.data.loop_triangles],dtype=np.int32)
ta,tb=tris(a),tris(b)
known={tuple(sorted(t)) for t in ta.tolist()}
changed={i for i,t in enumerate(tb.tolist()) if tuple(sorted(t)) not in known or any(delta[v]>1.e-5 for v in t)}
bt=BVHTree.FromPolygons(B.tolist(),tb.tolist(),all_triangles=True)
tol=.00003
wa,wb=si._weld_ids(A,tol),si._weld_ids(B,tol)
external=[]
for n in eyes:
    ob=bpy.data.objects[n]
    V,E=world(ob),tris(ob)
    external.append((n,BVHTree.FromPolygons(V.tolist(),E.tolist(),all_triangles=True),V,E,np.arange(len(V))+len(A)))
added=[]
inherited={}
seen=set()
for j in changed:
    t=tb[j]; T=B[t]
    p=T.mean(axis=0)
    low=T.min(axis=0)-tol
    high=T.max(axis=0)+tol
    radius=np.max(np.linalg.norm(T-p,axis=1))+2*tol
    for n,tr,V,E,I in [("head",bt,B,tb,wb),*external]:
        for _,_,k,_ in tr.find_nearest_range(Vector(p),radius):
            if n=="head":
                if k==j:
                    continue
                key=(min(k,j),max(k,j))
                if key in seen:
                    continue
                seen.add(key)
            f=E[k]; U=V[f]
            if (U.max(axis=0)<low).any() or (U.min(axis=0)>high).any():
                continue
            c=si.classify(T,U,wb[t],I[f],tol)
            if c not in {"crossing","overlap"}:
                continue
            old=si.classify(A[t],A[f] if n=="head" else U,wa[t],wa[f] if n=="head" else I[f],tol)
            if old!=c or tuple(sorted(t.tolist())) not in known or (n=="head" and tuple(sorted(f.tolist())) not in known):
                added.append([n,c,t.tolist(),f.tolist(),p.tolist()])
            else:
                inherited[n]=inherited.get(n,0)+1
(O/"eye_rim_intersection_audit.json").write_text(json.dumps({"checked_changed_triangles":len(changed),"inherited":inherited,"new_or_retriangulated":added},indent=2))
print("audit",len(changed),"new or retriangulated",len(added),flush=True)

