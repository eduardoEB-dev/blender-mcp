"""Measure proposed height fields against unedited source triangles in headless Blender."""
import json
import math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

folder = Path(__file__).parent
source = np.load(folder / "source_triangles.npz")
tri = source["core"]
obj = bpy.data.objects["_TMP_Head_V5SmoothEyes_UpperFace"]
mesh = obj.data
coords = np.empty(len(mesh.vertices)*3, dtype=np.float32)
mesh.vertices.foreach_get("co", coords)
matrix = np.array(obj.matrix_world)
coords = coords.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3] - [462.9,-8.35,0]
mesh.calc_loop_triangles()
tree = BVHTree.FromPolygons(coords, [t.vertices[:] for t in mesh.loop_triangles], all_triangles=True)
profiles = next(iter(json.loads((folder.parent / "neck_profiles.json").read_text()).values()))["profiles"]
angles = np.arange(180)*2
radial = np.array([[row[1] for row in p] for _,p in profiles], dtype=float)
zs = np.arange(145,206)
# Select the point immediately below the outward jump, with a front window
# to follow the chin instead of the lower tongue/arm junction.
front = np.abs((angles-270+180)%360-180)
front_lift = 14*np.exp(-(front/12)**2)
expected = 172+front_lift
search = abs(zs[:-2]-expected[:,None]) <= 7
jumps = (radial[:,2:] - radial[:,:-2])/2
rank = jumps - 0.19 * abs(zs[:-2]-expected[:,None])
picks = zs[:-2][np.argmax(np.where(search,rank,-1e9),axis=1)] + 0.5
# Suppress single-angle jumps from the outer-outline ray switching surfaces.
picks = np.median([np.roll(picks,k) for k in (-2,-1,0,1,2)],axis=0)
picks = (np.roll(picks,-1)+2*picks+np.roll(picks,1))/4

def natural(x, y):
    angle = np.degrees(np.arctan2(y,x))%360
    return np.interp(angle, angles, picks, period=360)

def interface(x,y,plane=None):
    nc = natural(x,y)
    radius = np.hypot(x,y)
    weight = np.clip((radius-24)/15,0,1)
    a = 174 + weight*weight*(3-2*weight)*(nc-174)
    if plane is None:
        return a
    slope, anchor = plane
    p = 174+slope*(y-anchor)
    # C1 rounded maximum, exact plane and exact natural surface outside the transition.
    d = a-p
    return np.maximum(a,p) + np.maximum(4-abs(d),0)**2/16

def contains(x,y,z):
    hit, normal, _, _ = tree.ray_cast(Vector((x,y,z)),Vector((0,0,1)),200)
    return hit is not None and normal.z > 0

step = 0.75
axis = np.arange(-95,96,step)
gx,gy = np.meshgrid(axis,axis)
x = gx.ravel()
y = gy.ravel()
grid = np.column_stack([x,y])
local_tri_area = np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
area = np.linalg.norm(local_tri_area,axis=1)/2
centers = tri.mean(axis=1)
weights = area > 1e-10
directions = np.divide(local_tri_area,2*area[:,None],out=np.zeros_like(local_tri_area),where=weights[:,None])
# Integrate occupied vertical intervals at 1.5 mm for a uniform-density
# centroid proxy. Drop odd-crossing columns rather than guessing a pairing.
intervals = []
flat_body_samples = []
odd = 0
for u,v in grid.reshape(gx.shape+(2,))[::2,::2].reshape(-1,2):
    hits = []
    z = 44.0
    for _ in range(32):
        hit, _, _, _ = tree.ray_cast(Vector((u,v,z)),Vector((0,0,1)),240)
        if hit is None:
            break
        hits.append(float(hit.z))
        z = hit.z+.01
    if hits and abs(hits[0]-45.0)<.025:
        flat_body_samples.append((u,v))
    if len(hits)%2:
        odd += 1
    else:
        intervals.extend((u,v,a,b) for a,b in zip(hits[::2],hits[1::2]))
columns = np.asarray(intervals)
def centroid(bounds, head):
    u,v,lo,hi = columns.T
    lo = np.maximum(lo,bounds) if head else lo
    hi = hi if head else np.minimum(hi,bounds)
    depth = np.maximum(hi-lo,0)
    center = np.array([u@depth,v@depth,((hi+lo)/2)@depth])/depth.sum()
    return center, float(depth.sum()*2.25)

def hull(points):
    def cross(o,a,b):
        return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    points = sorted(set(map(tuple,points)))
    sides = []
    for order in (points,points[::-1]):
        chain = []
        for p in order:
            while len(chain)>1 and cross(chain[-2],chain[-1],p)<=0:
                chain.pop()
            chain.append(p)
        sides.extend(chain[:-1])
    return np.array(sides)

def margin(points, center):
    boundary = hull(points)
    side = np.roll(boundary,-1,axis=0)-boundary
    inward = np.column_stack([-side[:,1],side[:,0]]) / np.linalg.norm(side,axis=1)[:,None]
    return float(np.einsum('ij,ij->i',inward,center-boundary).min())

results = {}
plotdata = {}
for label, plane in [('A',None),('B45_48',(1,48)),('B45_42',(1,42)),('B45_34',(1,34)),
                     ('B30_42',(math.tan(math.radians(30)),42)),('B55_42',(math.tan(math.radians(55)),42))]:
    h = interface(x,y,plane)
    # Fine grid over the candidate interface, using upward exit orientation.
    mask = np.array([contains(*p) for p in zip(x,y,h)])
    valid = np.column_stack([x[mask],y[mask],h[mask]])
    gx_der = (interface(x+.05,y,plane)-interface(x-.05,y,plane))/.1
    gy_der = (interface(x,y+.05,plane)-interface(x,y-.05,plane))/.1
    elem = step**2*np.sqrt(1+gx_der**2+gy_der**2)
    ground = 45.0 if plane is None else 174-plane[0]*plane[1]
    n = np.array([0,0,1] if plane is None else [0,-plane[0],1],dtype=float)
    n /= np.linalg.norm(n)
    bx = np.array([1,0,0])
    by = np.cross(n,bx)
    transform = np.column_stack([bx,by,n])
    base = valid[:,2].min() if plane is None else ground*n[2]
    exact = mask & (np.abs(h - (174+plane[0]*(y-plane[1]) if plane else base)) < 1e-6)
    contact = np.column_stack([x[exact],y[exact],h[exact]])@transform
    deltas = tri[:,:,2] - interface(tri[:,:,0],tri[:,:,1],plane)
    clipped_head = tri[deltas >= 0]
    clipped_body = tri[deltas <= 0]
    edge_a = tri[:,[0,1,2]]
    edge_b = tri[:,[1,2,0]]
    d2 = deltas[:,[1,2,0]]
    cross = (deltas>=0)!=(d2>=0)
    frac = deltas[cross]/(deltas[cross]-d2[cross])
    points = edge_a[cross]+frac[:,None]*(edge_b[cross]-edge_a[cross])
    head_points = np.vstack([clipped_head,points,valid])
    body_points = np.vstack([clipped_body,points,valid])
    head = head_points @ transform
    head[:,2] -= base
    accessory = {}
    for key in ('nose','ear_l','ear_r','eye_l','eye_r','tongue'):
        ap = source[key].reshape(-1,3)
        accessory[key] = {"minimum_bed_height":float((ap@n).min()-base),
                          "minimum_seam_height":float((ap[:,2]-interface(ap[:,0],ap[:,1],plane)).min())}
    s = centers[:,2] >= interface(centers[:,0],centers[:,1],plane)
    ha = s & ((directions@n)<-np.sqrt(.5)) & ((centers@n-base) > .2)
    ba = ~s & (directions[:,2]<-np.sqrt(.5)) & (centers[:,2]>45.2)
    cut_head_down = mask & ~exact & (n[2]-n[1]*gy_der > np.sqrt(0.5)*np.sqrt(1+gx_der**2+gy_der**2))
    bed_body = np.max(abs(tri[:,:,2]-45.0),axis=1)<.025
    v5_seam_a = points[:,2] - natural(points[:,0],points[:,1])
    rear = points[:,1]>25
    foot = contact[:,:2]
    bounds = interface(columns[:,0],columns[:,1],plane)
    head_com, head_volume = centroid(bounds,True)
    body_com, body_volume = centroid(bounds,False)
    body_bed_points = np.array(flat_body_samples)
    head_com_bed = head_com@transform
    pocket_points = [(u+du,dv,174+dz) for u in (-12,12) for du in (-4.15,0,4.15)
                       for dv in (-4.15,0,4.15) for dz in (-5.1,0,5.1)]
    nearest = [tree.find_nearest(Vector(p))[3] for p in pocket_points]
    mx,my,mz = (points.reshape(-1,2,3).mean(axis=1)).T
    boundary_normals = directions[np.flatnonzero(cross.any(axis=1))]
    sx = (interface(mx+.05,my,plane)-interface(mx-.05,my,plane))/.1
    sy = (interface(mx,my+.05,plane)-interface(mx,my-.05,plane))/.1
    cap_normals = np.column_stack([-sx,-sy,np.ones_like(sx)])
    cap_normals /= np.linalg.norm(cap_normals,axis=1)[:,None]
    wedge = np.degrees(np.arccos(np.clip(np.abs(np.einsum('ij,ij->i',boundary_normals,cap_normals)),0,1)))
    rear_plane = (my > 25) & (np.abs(mz-(174+plane[0]*(my-plane[1])))<.15) if plane else my>25
    wedge_rear = wedge[rear_plane]
    results[label] = dict(head_xyz=np.ptp(head,axis=0).tolist(), head_bed_min=float(head[:,2].min()),
        body_xyz=np.ptp(body_points,axis=0).tolist(), head_contact=float(elem[exact].sum()),
        contact_bounds=np.ptp(foot,axis=0).tolist() if len(foot) else None,
        body_contact=len(flat_body_samples)*2.25, body_coplanar_triangle_area=float(area[bed_body].sum()), bond_area_upper=float(elem[mask].sum()),
        centroid_head_print=head_com_bed.tolist(), head_com_hull_margin=margin(foot,head_com_bed[:2]),
        body_com_hull_margin=margin(body_bed_points,body_com[:2]),
        body_uniform_volume=body_volume,head_uniform_volume=head_volume,odd_ray_columns=odd,
        pocket_sample_min_nearest_original=float(min(nearest)),
        pocket_sample_all_inside=all(contains(*p) for p in pocket_points),
        rear_smaller_edge_angle_p10_p50=np.percentile(wedge_rear,[10,50]).tolist(),
        exterior_overhang_head=float(area[ha].sum()), exterior_overhang_body=float(area[ba].sum()),
        head_downward_interface=float(elem[cut_head_down].sum()),
        seam_raise_rear=float(v5_seam_a[rear].max()) if rear.any() else None,
        seam_z_range=[float(points[:,2].min()),float(points[:,2].max())],
        attachments=accessory, slope=plane[0] if plane else 0, anchor=plane[1] if plane else None,
        central_stock_at_candidate_keys=[[(u,v,w), contains(u,v,w)] for u in (-12,12) for v in (-4,4) for w in (168,174,180)])
    plotdata.update({f'{label}_cut_segments':points.reshape(-1,2,3), f'{label}_mask':mask.reshape(gx.shape),
                     f'{label}_z':h.reshape(gx.shape), f'{label}_contact':contact,
                     f'{label}_head':s,f'{label}_com':head_com_bed, f'{label}_overhang_head':ha,f'{label}_overhang_body':ba})
np.savez_compressed(folder / "visual_data.npz", gx=gx,gy=gy,**plotdata)
(folder / "metrics.json").write_text(json.dumps(results,indent=2))
print(json.dumps({k:{f:v for f,v in r.items() if f not in ('attachments','central_stock_at_candidate_keys')} for k,r in results.items()},indent=2))


