import bpy,bmesh,numpy as np,json, pathlib, struct
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
p=pathlib.Path(__file__).parent
data=np.load(p.parent/'hybrid_feasibility/visual_data.npz')
grid=data['A_z']; axis=data['gx'][0]; lo=axis[0]; step=axis[1]-lo
def field(x,y):
    u=(x-lo)/step; v=(y-lo)/step
    i=int(u); j=int(v); a=u-i; b=v-j
    return (1-a)*(1-b)*grid[j,i]+a*(1-b)*grid[j,i+1]+(1-a)*b*grid[j+1,i]+a*b*grid[j+1,i+1]
obj=bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']
bm=bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
for v in bm.verts:
    v.co.x-=462.9; v.co.y+=8.35
    v.co.z-=field(v.co.x,v.co.y)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=0.00001,
                       plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
boundary=[e for e in bm.edges if e.is_boundary]
verts=list({v for e in boundary for v in e.verts})
idx={v:i for i,v in enumerate(verts)}
samples=[Vector(v.co[:2]) for v in verts]
samples += [Vector((x,y)) for x in range(-77,78,2) for y in range(-75,76,2)]
xy, _, faces, origins, _, _=delaunay_2d_cdt(samples,[(idx[e.verts[0]],idx[e.verts[1]]) for e in boundary],[],0,1e-7)
# Test planar triangle centroids with an even/odd rule to respect separate loops and holes.
segments=np.array([[e.verts[0].co[:2],e.verts[1].co[:2]] for e in boundary])
(a,c),(b,d)=segments[:,0].T,segments[:,1].T
den=np.where(d!=c,d-c,1)
cap_layer=bm.faces.layers.int.new('diagnostic_cap')
cap={}
for face in faces:
    x,y=sum((xy[i] for i in face),Vector((0,0)))/len(face)
    if np.count_nonzero(((c>y)!=(d>y)) & (x < a+(b-a)*(y-c)/den))%2==0: continue
    for i in face:
        if i not in cap:
            original=next((k for k in origins[i] if k<len(verts)),None)
            cap[i]=verts[original] if original is not None else bm.verts.new((*xy[i],0))
    try:
        f=bm.faces.new([cap[i] for i in reversed(face)]); f[cap_layer]=1
    except ValueError: pass
for v in bm.verts:
    v.co.z+=field(v.co.x,v.co.y)
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bm.normal_update()
fac=list(bm.faces)
tri=np.array([[v.co[:] for v in f.verts] for f in fac])
is_cap=np.array([f[cap_layer] for f in fac],dtype=bool)
np.savez_compressed(p/'head_proxy.npz',triangles=tri,is_cap=is_cap)
def write(path,ray):
    ray=np.asarray(ray,dtype=float)
    r=np.array([1.,0,0]); u=np.cross(ray,r)
    xyz=tri@np.column_stack([r,u,ray])
    xyz[:,:,2]-=xyz[:,:,2].min()
    xyz[:,:,:2]+=[128,128]
    format=np.dtype([('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')])
    arr=np.zeros(len(xyz),dtype=format)
    arr['v']=xyz
    n=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    arr['n']=n/np.maximum(1e-20,np.linalg.norm(n,axis=1)[:,None])
    path.write_bytes(bytes(80)+struct.pack('<I',len(arr))+arr.tobytes())
poses={'upright':[0,0,1],'inverted':[0,0,-1]}
for angle in (8,-8,15,-15):
    s,c=np.sin(np.radians(angle)),np.cos(np.radians(angle))
    poses[f'up_{angle:+}']=[0,s,c]
    poses[f'down_{angle:+}']=[0,s,-c]
for key,pose in poses.items(): write(p/f'{key}.stl',pose)
(p/'poses.json').write_text(json.dumps(poses))
print('proxy',len(fac),'cap triangles',sum(is_cap),'boundary',sum(e.is_boundary for e in bm.edges),'nonmanifold',sum(not e.is_manifold for e in bm.edges))
