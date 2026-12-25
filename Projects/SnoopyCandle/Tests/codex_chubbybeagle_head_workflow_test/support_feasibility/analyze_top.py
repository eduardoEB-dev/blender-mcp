"""Read-only plane and overhang measurements for the ChubbyBeagle print study."""
import bpy,json,math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

p=Path(__file__).parent
proxy=np.load(p/'head_proxy.npz')
tri=proxy['triangles']
cap=proxy['is_cap']
z=tri[:,:,2]
center=tri.mean(axis=1)
obj=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']
mesh=obj.data
verts=np.array([obj.matrix_world@v.co for v in mesh.vertices])-[462.9,-8.35,0]
mesh.calc_loop_triangles()
tree=BVHTree.FromPolygons(verts,[t.vertices[:] for t in mesh.loop_triangles],all_triangles=True)
step=.65
axis=np.arange(-89,90,step)
roof=[]
xy=[]
for x in axis:
    for y in axis:
        hit, normal, _, _=tree.ray_cast(Vector((x,y,269)),Vector((0,0,-1)),32)
        if hit is not None and normal.z>0:
            roof.append(hit.z)
            xy.append((x,y))
xy=np.array(xy)
roof=np.array(roof)
planes={}
for plane in (259.60,262.00,264.00):
    above=roof>=plane
    active=xy[above]
    planes[str(plane)]=dict(upper_envelope_removal_cm3=float(np.maximum(roof-plane,0).sum()*step**2/1000),
        maximum_depth=float(verts[:,2].max()-plane), projected_plane_cm2=float(above.sum()*step**2/100),
        footprint=np.ptp(active,axis=0).tolist(), maximum_low_seat_gap=round(264.981-plane,3),
        front_shallow_seat_area_cm2=float(np.sum(above & (roof>264.94))*step**2/100))
np.savez_compressed(p/'roof_samples.npz',xy=xy,roof=roof)
names=['V5_Brim','_TMP_Hat_GreenCurve','V5_PlushEarL','V5_PlushEarR','_TMP_V5_EyeL_SmoothJoin','_TMP_V5_EyeR_SmoothJoin']
fittings={}
for name in names:
    ob=bpy.data.objects[name]
    points=np.array([ob.matrix_world@v.co for v in ob.data.vertices])
    fitting=dict(z_range=np.round([points[:,2].min(),points[:,2].max()],3).tolist())
    for plane in (259.60,262.00,264.00):
        fitting[str(plane)]=int(np.sum(abs(points[:,2]-plane)<.1))
    fittings[name]=fitting

def angle_metrics(app, beta=0):
    tilt=np.radians(beta)
    n=np.array([0,math.sin(tilt),math.cos(tilt)*(1 if app=='A' else -1)])
    m=np.column_stack([[1,0,0],np.cross(n,[1,0,0]),n])
    plane=259.60
    # Evaluate an infinite trim plane analytically. Source geometry remains untouched.
    keep=np.ones(len(tri),bool) if app=='A' else (z<=plane+1e-5).any(axis=1)
    samples=tri[keep & ((z<=plane).all(axis=1) if app!='A' else True)].reshape(-1,3)
    if app!='A':
        samples=np.vstack([samples,np.column_stack([xy[roof>=plane],np.full(np.sum(roof>=plane),plane)])])
    xyz=samples@m
    bed=xyz[:,2].min()
    areas_raw=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    area=np.linalg.norm(areas_raw,axis=1)/2
    norm=areas_raw/np.maximum(2*area[:,None],1e-15)
    print_height=center@n-bed
    dot=norm@n
    inclination=np.degrees(np.arccos(np.clip(-dot,-1,1)))
    eligible=keep & ((center[:,2]<=plane) if app!='A' else True)
    firm=eligible & (print_height>.24) & (inclination<30)
    marginal=eligible & (print_height>.24) & (inclination>=30) & (inclination<45)
    moderate=eligible & (print_height>.24) & (inclination>=45) & (inclination<60)
    # Spatial bins use seated model coordinates and are shared across orientations.
    x,y,z0=center.T
    front=y<-29
    eye=front&(z0>=230)&(z0<=262)&(abs(x)<38)
    muzzle=front&(z0>=180)&(z0<222)&(abs(x)<46)
    ramp=front&(z0>=222)&(z0<230)&(abs(x)<40)
    forehead=front&(z0>250)&~eye
    cheeks=front&~(muzzle|ramp|eye|forehead)
    ear=(abs(x)>43)&(y>-29)&(y<23)&(z0>185)
    rear=~(front|ear)
    zones={'muzzle':muzzle,'snout_slope':ramp,'eyes':eye,'forehead':forehead,'cheeks':cheeks,'ear_seats':ear,'rear_crown_and_sides':rear,'seam_cap':cap}
    values={}
    for name,mask in zones.items():
        mask &= ~cap if name!='seam_cap' else True
        values[name]={'lt30_cm2':float(area[firm&mask].sum()/100),'30to45_cm2':float(area[marginal&mask].sum()/100),
                      '45to60_cm2':float(area[moderate&mask].sum()/100)}
    # Sum projected underside area times bed height. This ignores intervening solids
    # and overlapping projections and is a bounding column-volume proxy for flagged faces only.
    flagged=firm|marginal
    planar=tri@m
    bed_faces=eligible & (np.max(abs(planar[:,:,2]-bed),axis=1)<.06)
    bed_band=eligible & (print_height<.16) & (dot<0)
    first=float(area[bed_band].sum()/100)
    if app!='A':
        surface=np.column_stack([xy[roof>=plane],np.full(np.sum(roof>=plane),plane)])@m
        first+=float(np.sum(surface[:,2]-bed<.16)*step**2/100)
    result=dict(envelope=np.ptp(xyz,axis=0).tolist(),first_layer_candidate_cm2=first,
        exact_bed_face_cm2=float(area[bed_faces].sum()/100) if app=='A' else (planes[str(plane)]['projected_plane_cm2'] if beta==0 else 0),
        flagged_surface_cm2=float(area[flagged].sum()/100),
        flagged_hidden_cap_cm2=float(area[flagged&cap].sum()/100),
        flagged_visible_candidate_cm2=float(area[flagged&~cap].sum()/100),
        gross_vertical_column_cm3=float(np.sum(area[flagged]*(-dot[flagged])*print_height[flagged])/1000),
        regions=values,beta=beta)
    return result, m, bed, keep, inclination, flagged

cases=[('A',0),('B',0),('C',8),('C',-8),('C',15),('C',-15)]
d={}
maps={}
for app, beta in cases:
    key=app if beta==0 else f'{app}{beta:+}'
    r,m,bed,keep,inclination,flagged=angle_metrics(app,beta)
    d[key]=r
    for label,value in [('matrix',m),('bed',bed),('keep',keep),('angle',inclination),('flag',flagged)]:
        maps[key+'_'+label]=value
np.savez_compressed(p/'support_maps.npz',**maps)
(p/'support_metrics.json').write_text(json.dumps(dict(planes=planes,fittings=fittings,poses=d),indent=2))
