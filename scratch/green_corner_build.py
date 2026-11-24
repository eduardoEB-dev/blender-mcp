import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

SOURCE = "_TMP_HatFS3"
PREVIEW = "_TMP_Hat_GreenCurve"
Y_START, Y_END = -39.67, -51.76
Z_JOIN = 270.3
X_MIN, X_MAX = 403.0, 427.0
LOG = "D:/Blender/blender-mcp/scratch/green_corner_build.log"

def log(*values):
    with open(LOG, "a") as stream:
        print(*values, file=stream)

def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def cubic(points, parameter):
    t = parameter[:, None]
    a, b, c, d = np.array(points)
    return (1 - t)**3 * a + 3*(1 - t)**2*t*b + 3*(1 - t)*t*t*c + t**3*d

src = bpy.data.objects[SOURCE]
bm = bmesh.new()
bm.from_mesh(src.data)
tree = BVHTree.FromBMesh(bm)

def wall_x(y, z, right):
    start = X_MAX if right else X_MIN
    direction = -1 if right else 1
    hit, _, _, _ = tree.ray_cast((start, y, z), (direction, 0, 0), X_MAX-X_MIN)
    if hit is None:
        raise ValueError(f"No surface at Y {y:.4f}, Z {z}")
    return hit.x

def center(y):
    return (wall_x(y, Z_JOIN, False) + wall_x(y, Z_JOIN, True)) / 2

source_triangles = np.load("D:/Blender/blender-mcp/scratch/green__TMP_HatFS3.npy")

def profile_parameter(points, xc):
    points=np.array(points)
    theta=np.arctan2(np.maximum(0,Z_JOIN-points[:,1]),xc-points[:,0])
    theta=np.maximum.accumulate(theta)
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    theta=.58*theta+.42*math.pi*lengths/lengths[-1]
    theta[0],theta[-1]=0,math.pi
    return theta

def source_profile(y,xc):
    active=source_triangles
    signs=active[:,:,1]>y
    tri=active[(signs.sum(1)>0)&(signs.sum(1)<3)]
    ends=np.roll(tri,-1,axis=1)
    ia,ib=np.nonzero((tri[:,:,1]>y)!=(ends[:,:,1]>y))
    a,b=tri[ia,ib],ends[ia,ib]
    # Opposite triangle windings must interpolate each shared edge identically.
    ordered=a[:,1]<b[:,1]
    a,b=np.where(ordered[:,None],a,b),np.where(ordered[:,None],b,a)
    co=a+(b-a)*((y-a[:,1])/(b[:,1]-a[:,1]))[:,None]
    pairs=co[:,[0,2]].reshape(-1,2,2)
    graph={}
    positions={}
    for a,b in pairs:
        if min(a[1],b[1])>=Z_JOIN or max(a[0],b[0])<X_MIN or min(a[0],b[0])>X_MAX:
            continue
        if a[1]>Z_JOIN:
            a=a+(b-a)*((Z_JOIN-a[1])/(b[1]-a[1]))
        if b[1]>Z_JOIN:
            b=b+(a-b)*((Z_JOIN-b[1])/(a[1]-b[1]))
        u,v=tuple(np.round(a,5)),tuple(np.round(b,5))
        if u!=v:
            graph.setdefault(u,set()).add(v)
            graph.setdefault(v,set()).add(u)
            positions[u],positions[v]=a,b
    starts=sorted(k for k,n in graph.items() if abs(k[1]-Z_JOIN)<.00005)
    if len(starts)!=2:
        raise ValueError(f"Expected two profile endpoints at {y:.4f}, found {len(starts)}")
    from collections import deque
    queue=deque([starts[0]])
    previous={starts[0]:None}
    while queue and starts[1] not in previous:
        node=queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in previous:
                previous[neighbor]=node
                queue.append(neighbor)
    if starts[1] not in previous:
        raise ValueError(f"Unconnected profile at {y:.4f}")
    path=[starts[1]]
    while previous[path[-1]] is not None:
        path.append(previous[path[-1]])
    path.reverse()
    points=np.array([positions[k] for k in path])
    return profile_parameter(points,xc),points

def core_floor(y):
    # Approximate the green trace in side view. The end transition is adjusted
    # after stitching to account for the original brim underside behind it.
    y_samples = [39.67, 41.55, 42.7, 43.9, 45.1, 45.7, 47.2, 48.6, 49.8, 50.6, 51.1, 51.5, 51.76]
    z_samples = [260.27, 260.62, 260.74, 261.01, 261.27, 261.54, 262.12, 262.90, 263.86, 264.90, 266.20, 267.65, 268.55]
    s = -y
    i = int(np.clip(np.searchsorted(y_samples, s) - 1, 0, len(y_samples)-2))
    y0, y1 = y_samples[i:i+2]
    z0, z1 = z_samples[i:i+2]
    t = np.clip((s-y0)/(y1-y0), 0, 1)
    m0 = (z1-z_samples[max(i-1, 0)])/(y1-y_samples[max(i-1,0)])
    m1 = (z_samples[min(i+2, len(z_samples)-1)]-z0)/(y_samples[min(i+2, len(y_samples)-1)]-y0)
    return ((2*t**3-3*t**2+1)*z0 + (t**3-2*t**2+t)*(y1-y0)*m0
            +(-2*t**3+3*t**2)*z1 + (t**3-t**2)*(y1-y0)*m1)

# Filter rib variation along the attachment line before extending the surface.
# The exact rail is restored only within a short distance of the original wall.
rail_y=np.linspace(Y_END,Y_START,320)
def rails(ys):
    out=[]
    for right in (False,True):
        rail=np.array([wall_x(y,Z_JOIN,right) for y in ys])
        below=np.array([wall_x(y,Z_JOIN-.24,right) for y in ys])
        above=np.array([wall_x(y,Z_JOIN+.24,right) for y in ys])
        out.extend((rail,(below-above)/.48))
    return out
sigma=.36
spacing=rail_y[1]-rail_y[0]
offset=np.arange(-int(3*sigma/spacing),int(3*sigma/spacing)+1)
gauss=np.exp(-.5*(offset*spacing/sigma)**2)
gauss/=gauss.sum()
base_offsets=np.interp(-rail_y,[39.67,42,45,48,50,51.76],[-1.5,-1.0,-.72,.55,1.18,1.90])
base_offsets=np.convolve(np.pad(base_offsets,len(offset)//2,mode='edge'),gauss,mode='valid')
rail_raw=rails(rail_y)
rail_smooth=[np.convolve(np.pad(v,len(offset)//2,mode='edge'),gauss,mode='valid') for v in rail_raw]

def ideal_profile(y, xc):
    left,l_dx,right,r_dx = [float(np.interp(y,rail_y,row)) for row in rail_smooth]
    width = right-left
    low = core_floor(y)
    depth = Z_JOIN-low
    # The cross-section retains a soft outer roll and a longer underside.
    # As the corner turns upward, the profile becomes shallower and narrower.
    offsets = np.interp(y,rail_y,base_offsets)
    bottom = left+offsets
    l_handle = min(3.4, .63*depth)
    r_handle = min(3.8, .60*depth)
    sample = np.linspace(0,1,151)
    outer = cubic([(left,Z_JOIN),(left+l_dx*l_handle,Z_JOIN-l_handle),
                   (bottom-width*.22,low),(bottom,low)], sample)
    inner = cubic([(bottom,low),(bottom+width*.37,low),
                   (right+r_dx*r_handle,Z_JOIN-r_handle),(right,Z_JOIN)], sample)
    p = np.vstack((outer,inner[1:]))
    dl=wall_x(y,Z_JOIN,False)-left
    dr=wall_x(y,Z_JOIN,True)-right
    weight=1-smoothstep((Z_JOIN-p[:,1])/.68)
    p[:,0]+=weight*np.r_[np.full(len(outer),dl),np.full(len(inner)-1,dr)]
    angles=profile_parameter(p,xc)
    return angles,p

def blend_profile(y, xc, theta, ideal, original):
    weight = smoothstep((-y-40.9)/2.5)*smoothstep((y-Y_END)/.86)
    target=np.array([np.interp(theta,ideal[0],ideal[1][:,i]) for i in (0,1)])
    if original is None:
        return target
    initial=np.array([np.interp(theta,original[0],original[1][:,i]) for i in (0,1)])
    return initial+(target-initial)*weight

open(LOG, "w").close()
base_bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
log("source",len(bm.verts),len(bm.faces),"bad edges",base_bad)
def local_geometry(y_low,y_high,z_limit):
    faces = [f for f in bm.faces if
             min(v.co.y for v in f.verts) <= y_high and
             max(v.co.y for v in f.verts) >= y_low and
             min(v.co.x for v in f.verts) < X_MAX and
             max(v.co.x for v in f.verts) > X_MIN and
             min(v.co.z for v in f.verts) < z_limit]
    return list(set(faces) | {e for f in faces for e in f.edges} |
                {v for f in faces for v in f.verts})

for p, n, ylow, yhigh in [
    ((0,Y_START,0),(0,1,0),Y_START-.06,Y_START+.06),
    ((0,Y_END,0),(0,1,0),Y_END-.06,Y_END+.06),
    ((0,0,Z_JOIN),(0,0,1),Y_END-.02,Y_START+.02)
]:
    bmesh.ops.bisect_plane(bm,geom=local_geometry(ylow,yhigh,Z_JOIN+.04),
                         dist=.000015,plane_co=p,plane_no=n)

start_cut=[v for v in bm.verts if abs(v.co.y-Y_START)<.000023 and X_MIN<=v.co.x<=X_MAX and v.co.z<=Z_JOIN+.000023]
bmesh.ops.remove_doubles(bm,verts=start_cut,dist=.000014)
remove = {f for f in bm.faces if all(
    Y_END-.000022 <= v.co.y <= Y_START+.000022 and
    X_MIN <= v.co.x <= X_MAX and v.co.z <= Z_JOIN+.000022 for v in f.verts
)}
border_edges = [e for e in {e for f in remove for e in f.edges}
                if sum(f in remove for f in e.link_faces)==1]
border = {}
for e in border_edges:
    a,b = e.verts
    border.setdefault(a,[]).append(b)
    border.setdefault(b,[]).append(a)
if not border or any(len(n)!=2 for n in border.values()):
    raise ValueError("Patch does not have a closed unbranched border")
loop = [next(iter(border))]
while True:
    nxt = [v for v in border[loop[-1]] if len(loop)<2 or v!=loop[-2]][0]
    if nxt==loop[0]:
        break
    loop.append(nxt)
if len(loop)!=len(border):
    all_border = set(border)
    for batch in (set(loop),all_border-set(loop)):
        points = np.array([list(v.co) for v in batch])
        log("loop bbox",len(batch),points.min(0),points.max(0))
    raise ValueError(f"Patch has multiple border loops: {len(loop)} of {len(border)} vertices")
log("patch faces",len(remove),"border vertices",len(loop))
# Flatten the boundary using its along-band position and its angle around
# the rounded cross-section. This parameterization includes the underside.
boundary=[None]*len(loop)
for y in (Y_START,Y_END):
    indices=[i for i,v in enumerate(loop) if abs(v.co.y-y)<.000023]
    index_set=set(indices)
    n=len(loop)
    begin=next(i for i in indices if (i-1)%n not in index_set)
    ordered=[]
    while begin in index_set:
        ordered.append(begin)
        begin=(begin+1)%n
    if len(ordered)!=len(indices):
        raise ValueError("End points do not form a continuous path")
    if loop[ordered[0]].co.x>loop[ordered[-1]].co.x:
        ordered.reverse()
    theta=profile_parameter([list(loop[i].co.xz) for i in ordered],center(y))
    for i,q in zip(ordered,theta):
        boundary[i]=(Y_START-y,q*3)
for i,v in enumerate(loop):
    if boundary[i] is None:
        x,y,z=v.co
        if abs(z-Z_JOIN)>.000023:
            raise ValueError(f"Unclassified patch border at {list(v.co)}")
        boundary[i]=(Y_START-y,0 if x<center(y) else math.pi*3)
length = Y_START-Y_END
interior = [(s,t) for s in np.linspace(0,length,173)[1:-1]
            for t in np.linspace(0,3*math.pi,101)[1:-1]]
nb=len(loop)
uv = [Vector(p) for p in boundary+interior]
triangulated = delaunay_2d_cdt(uv,[(i,(i+1)%nb) for i in range(nb)],
                              [list(range(nb))],1,1e-7)
coords,_,faces,origins=triangulated[:4]
vmap={}
for i,indices in enumerate(origins):
    ids=[j for j in indices if j<nb]
    if len(ids)>1:
        raise ValueError(f"Boundary collapsed at {[(j,boundary[j],list(loop[j].co)) for j in ids]}")
    if ids:
        vmap[i]=loop[ids[0]]
if len(vmap)!=nb:
    raise ValueError("Could not preserve all border vertices")

affected = {v for f in remove for v in f.verts}
removed_edges={e for f in remove for e in f.edges}
bmesh.ops.delete(bm,geom=list(remove),context='FACES_ONLY')
for edge in removed_edges:
    if edge.is_valid and not edge.link_faces:
        bm.edges.remove(edge)
bare = [v for v in affected if v.is_valid and not v.link_faces and v not in border]
bmesh.ops.delete(bm,geom=bare,context='VERTS')
guide=np.linspace(0,math.pi,400)
guide_y=np.linspace(Y_START,-43.43,128)
def samples(y):
    q,p=source_profile(y,center(y))
    return np.column_stack([np.interp(guide,q,p[:,i]) for i in (0,1)])
exterior=np.array([samples(y) for y in guide_y])
kernel_offset=np.arange(-24,25)
kernel=np.exp(-.5*(kernel_offset/11.2)**2)
kernel/=kernel.sum()
padded=np.pad(exterior,((24,24),(0,0),(0,0)),mode='reflect')
smoothed=sum(k*padded[i:i+len(exterior)] for i,k in enumerate(kernel))
def from_band(y):
    t=(Y_START-y)/(Y_START-guide_y[-1])*(len(guide_y)-1)
    i=min(max(0,int(t)),len(guide_y)-2)
    fraction=min(1,max(0,t-i))
    original=exterior[i]*(1-fraction)+exterior[i+1]*fraction
    filtered=smoothed[i]*(1-fraction)+smoothed[i+1]*fraction
    blend=smoothstep((Y_START-y)/.65)
    p=original+(filtered-original)*blend
    # Soften the old roll's projecting tip as it feathers into the rebuilt corner.
    profile_kernel=np.exp(-.5*(np.arange(-18,19)/7.0)**2)
    profile_kernel/=profile_kernel.sum()
    p_arc=np.column_stack([np.convolve(np.pad(p[:,i],18,mode='edge'),profile_kernel,mode='valid')
                           for i in (0,1)])
    feather=smoothstep((Y_START-y)/1.1)
    arc_weight=feather*np.sin(guide)**2
    p+=(p_arc-p)*arc_weight[:,None]
    wl=(1-smoothstep((Z_JOIN-p[:,1])/.75))*(guide<math.pi/2)
    wr=(1-smoothstep((Z_JOIN-p[:,1])/.75))*(guide>=math.pi/2)
    p[:,0]+=wl*(wall_x(y,Z_JOIN,False)-p[0,0])+wr*(wall_x(y,Z_JOIN,True)-p[-1,0])
    depth=np.maximum(0,Z_JOIN-p[:,1])
    low=p[:,1].min()
    low_goal=core_floor(y)
    shift=(low_goal-low)*smoothstep((Y_START-y)/1.5)
    p[:,1]+=shift*(depth/max(depth))**2
    return guide,p
profiles={}
for i in sorted({i for f in faces for i in f}):
    if i in vmap:
        continue
    s,t=coords[i]
    y=Y_START-s
    theta=t/3
    if y not in profiles:
        xc=center(y)
        if -y<43.4:
            original=from_band(y)
        elif (y-Y_END)<.86:
            original=source_profile(y,xc)
        else:
            original=None
        profiles[y]=(xc,ideal_profile(y,xc),original)
    xc,ideal,original=profiles[y]
    x,z=blend_profile(y,xc,theta,ideal,original)
    vmap[i]=bm.verts.new((x,y,z))
new_faces=[]
for f in faces:
    face=bm.faces.new([vmap[i] for i in reversed(f)])
    face.smooth=True
    new_faces.append(face)

# Verify stitching and orient the patch consistently with the original.
patch_faces=set(new_faces)
boundary_edges={e for f in new_faces for e in f.edges if len(e.link_faces)==2 and
                any(g not in patch_faces for g in e.link_faces)}
if len(boundary_edges)!=len(border_edges):
    raise ValueError(f"Stitched only {len(boundary_edges)} of {len(border_edges)} edges")
for edge in boundary_edges:
    edge.smooth = True
if not next(iter(boundary_edges)).is_contiguous:
    bmesh.ops.reverse_faces(bm,faces=new_faces)
bm.normal_update()
bad = sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
zero = sum(f.calc_area()<=1e-10 for f in new_faces)
log("mesh",len(bm.verts),len(bm.faces),"bad edges",bad,"zero patch faces",zero)
patch_bad=[list(e.verts[0].co) for e in {e for f in new_faces for e in f.edges} if not e.is_manifold or not e.is_contiguous]
log("patch bad",patch_bad[:25]); log([(len(e.link_faces),list(e.verts[0].co),list(e.verts[1].co)) for e in bm.edges if not e.is_manifold or not e.is_contiguous][:20])
if bad!=base_bad or patch_bad or zero:
    raise ValueError("Patch verification failed")

me=bpy.data.meshes.new(PREVIEW)
bm.to_mesh(me)
bm.free()
me.update()
old=bpy.data.objects.get(PREVIEW)
if old:
    previous=old.data
    old.data=me
    if not previous.users:
        bpy.data.meshes.remove(previous)
    o=old
else:
    o=bpy.data.objects.new(PREVIEW,me)
    src.users_collection[0].objects.link(o)
o.matrix_world=src.matrix_world.copy()
for slot in src.data.materials:
    me.materials.append(slot)
o.hide_set(True)
print("Built hidden",o.name,len(me.vertices))




