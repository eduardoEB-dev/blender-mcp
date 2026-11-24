import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from preview import *
from mathutils.geometry import delaunay_2d_cdt
from math import pi
a=np.load(root/'scratch/shells.npz')
class Shells:
    def __getitem__(self,key):
        if key!='head':
            return original[key]
        return filtered_head
original=a
orphan=json.loads((root/'logs/inherited.json').read_text())['detached_source_tetrahedra']
drop_faces={tuple(f) for group in orphan for f in group['faces']}
filtered_head=np.array([f for f in a['head'].tolist() if tuple(f) not in drop_faces],dtype=np.int32)
a=Shells()
np.savez_compressed(root/'scratch/shells_trial2.npz',**{k:a[k] for k in original.files})
V=a['v'].astype(float); ring=a['ring']; c=a['c']; axes=a['axes']
rim=(V[ring]-c)@axes.T
def inside(p,loop):
    x,y=p
    u=loop; w=np.roll(u,-1,axis=0)
    mask=(u[:,1]>y)!=(w[:,1]>y)
    u,w=u[mask],w[mask]
    return np.count_nonzero(x<u[:,0]+(y-u[:,1])*(w[:,0]-u[:,0])/(w[:,1]-u[:,1]))%2==1
def d_profile(radius,flat):
    p=np.linspace(0,2*pi,72,endpoint=False)
    pts=np.column_stack([np.cos(p),np.sin(p)])
    r=np.full(len(p),radius)
    forward=pts[:,0]>0
    r[forward]=np.minimum(r[forward],flat/pts[forward,0])
    return pts*r[:,None]
def at(xy,height):
    return np.column_stack((xy,np.broadcast_to(height,len(xy))))
def locally_triangulate(outer,inner,reverse=False):
    xy=np.vstack((outer[:,:2],inner[:,:2]))
    m=len(outer); n=len(inner)
    constraints=[(i,(i+1)%m) for i in range(m)]+[(m+i,m+(i+1)%n) for i in range(n)]
    points,_,tri,orig,_,_=delaunay_2d_cdt([Vector(p) for p in xy],constraints,[],0,1e-7)
    if any(len(ids)!=1 for ids in orig) or len(orig)!=len(xy):
        raise ValueError('Constraints overlap in axial projection')
    faces=[]
    for face in tri:
        ids=[orig[i][0] for i in face]
        p=xy[ids].mean(0)
        if inside(p,xy[:m]) and not inside(p,xy[m:]):
            faces.append(ids[::-1] if reverse else ids)
    return np.array(faces)
def interface(socket):
    relief=.15 if socket else 0
    seat=rim.copy()
    seat[:,:2]*=.91
    seat[:,2]=rim[:,2]*.91+.09*.35+.24
    circle=at(d_profile(3.05,3.05),.35+relief)
    mouth=at(d_profile(2.55,1.85) if socket else d_profile(2.35,1.65),.35+relief)
    straight=at(d_profile(2.55,1.85) if socket else d_profile(2.35,1.65),3.35)
    floor=at(d_profile(2.55,1.85) if socket else d_profile(2.10,1.40),4.15 if socket else 3.85)
    layers=[rim,seat,circle,mouth,straight,floor]
    idx=[ring]
    out=V.tolist()
    for layer in layers[1:]:
        start=len(out)
        out.extend((layer@axes+c).tolist())
        idx.append(np.arange(start,len(out)))
    faces=[]
    # The ear-side cap faces inward (+local Z), the socket cap faces outward.
    reverse=socket
    for i in range(3):
        local=locally_triangulate(layers[i],layers[i+1],reverse)
        faces.extend(np.r_[idx[i],idx[i+1]][local].tolist())
    # Annular walls connect edge for edge. Their normals face the clearance.
    for i in range(3,5):
        for j in range(len(layers[i])):
            k=(j+1)%len(layers[i])
            p,q=idx[i][[j,k]]
            r,s=idx[i+1][[j,k]]
            faces.extend([[p,r,q],[q,r,s]] if socket else [[p,q,r],[q,s,r]])
    center=len(out)
    out.append((np.array([0,0,layers[-1][0,2]])@axes+c).tolist())
    for i,a0 in enumerate(idx[-1]):
        b=idx[-1][(i+1)%len(idx[-1])]
        faces.append([a0,center,b] if socket else [a0,b,center])
    # A cap diagonal can share its vertex IDs with a non-seam skin edge.
    # Give each such diagonal a cap-only midpoint without moving its surface.
    skin=a['head' if socket else 'ear']
    rim_ids=set(ring)
    seam_keys={tuple(sorted((x,y))) for x,y in zip(ring,np.roll(ring,-1))}
    skin_keys={tuple(sorted((x,y))) for x,y in skin[:,[0,1,1,2,2,0]].reshape(-1,2)
               if x in rim_ids and y in rim_ids}-seam_keys
    midpoint={}
    for tri in faces[:]:
        for x,y in zip(tri,tri[1:]+tri[:1]):
            k=tuple(sorted((x,y)))
            if k in skin_keys and k not in midpoint:
                midpoint[k]=len(out)
                out.append(((V[x]+V[y])/2+.045*axes[2]).tolist())
    for (x,y),mid in midpoint.items():
        repaired=[]
        for tri in faces:
            if x in tri and y in tri:
                i=next(i for i in range(3) if {tri[i],tri[(i+1)%3]}=={x,y})
                p,q,r=[tri[(i+j)%3] for j in range(3)]
                repaired.extend([[p,mid,r],[mid,q,r]])
            else:
                repaired.append(tri)
        faces=repaired
    return np.array(out),np.array(faces)
def compact(v,f):
    u,i=np.unique(f,return_inverse=True)
    return v[u],i.reshape(f.shape)
def check(v,shell,cap):
    vertices,faces=compact(v,np.vstack((shell,cap)))
    r=stats(vertices,faces)
    return vertices,faces,r
camera=setup()
ev,ec=interface(False)
hv,hc=interface(True)
e,ef,es=check(ev,a['ear'],ec)
h,hf,hs=check(hv,a['head'],hc)
print('EAR',es,'HEAD',hs,flush=True)
report=dict(ear=es,remaining=hs,head_receiver_depth_mm=3.65,ear_plug_depth_mm=3.50,
            nominal_side_gap_mm=.20,axial_floor_gap_mm=.30,straight_engagement_mm=3.0)
(root/'logs/stage_C_trial2.json').write_text(json.dumps(report,indent=2))
if es['boundary'] or es['overfull'] or es['winding'] or hs['winding']!=12 or hs['boundary']!=314 or hs['overfull']!=313:
    raise ValueError('Stitched topology differs from source baseline')
np.savez_compressed(root/'scratch/joint_trial2.npz',ev=ev,ec=ec,hv=hv,hc=hc,e=e,ef=ef,h=h,hf=hf)
ear=mesh('Ear.L keyed plug',e,ef,(.51,.62,.70))
head=mesh('Teddy remainder with socket',h,hf,(.51,.62,.70))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'scratch/engineering_trial2.blend'))
for i,d in enumerate([(1,-1,.3),(1,1,.3)]):
    shot(camera,(27,9,91),d,f'trial2_assembled_{i+1}')
ear.color=(.75,.43,.24,1)
ear.location=Vector(-axes[2])*17
for i,d in enumerate([(1,-1,1),(1,.8,.5)]):
    shot(camera,(34,10,93),d,f'trial2_exploded_{i+1}',49)
ear.hide_render=True
head.hide_render=True
reference=np.load(root/'scratch/source.npz')
tripo=mesh('Tripo comparison',reference['tripo_part_8_v']*100,reference['tripo_part_8_f'],(.68,.49,.38))
shot(camera,(27,9,91),(-1,-.25,-.4),'trial2_tripo_reference',24)
tripo.hide_render=True
ear.hide_render=False
ear.location=(0,0,0)
shot(camera,(27,9,91),(-1,-.25,-.4),'trial2_original_skin_joint_side',24)



