import bpy, bmesh, numpy as np, sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load(S+'/orig.npz'); VO,FO=d['V'],d['F']; ear=np.load(S+'/ear_faces.npy'); path=np.load(S+'/seamR.npy')
st=np.load(S+'/S_trim.npz'); VS,FS=st['V'],st['F']
# compact skin
Fs=FO[ear]; us,inv=np.unique(Fs,return_inverse=True); Vs=VO[us]; Fs=inv.reshape(-1,3)
uS,invS=np.unique(FS,return_inverse=True); VS=VS[uS]; FS=invS.reshape(-1,3)+len(Vs)
rg=np.load(S+'/ring.npz'); R1=rg['R1']
bm=bmesh.new(); vv=[bm.verts.new(p) for p in np.r_[Vs,VS,R1]]; bm.verts.ensure_lookup_table()
for t in np.r_[Fs,FS]: bm.faces.new([vv[i] for i in t])
pos={int(u):k for k,u in enumerate(us)}; sk=[pos[int(p)] for p in path]; r0=len(Vs)+len(VS); Np=len(path)
for i in range(Np):
    j=(i+1)%Np; bm.faces.new([vv[sk[i]],vv[sk[j]],vv[r0+j],vv[r0+i]])
bm.edges.ensure_lookup_table()
bd=[e for e in bm.edges if e.is_boundary]; print('boundary edges before bridge',len(bd))
r=bmesh.ops.bridge_loops(bm,edges=bd,use_pairs=False,use_cyclic=False,use_merge=False,merge_factor=0.5,twist_offset=0)
bmesh.ops.triangulate(bm,faces=bm.faces[:])
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
bad=sum(1 for e in bm.edges if not e.is_manifold); print('ear after bridge: verts',len(bm.verts),'faces',len(bm.faces),'bad edges',bad,'bridge faces',len(r['faces']))
# strip faces for body
strip=[[v.co[:] for v in f.verts] for f in bm.faces if f.index>=0]
me=bpy.data.meshes.new('ear'); bm.to_mesh(me); 
# self intersection check: strip vs rest
bm2=bmesh.new(); bm2.from_mesh(me); bm2.faces.ensure_lookup_table()
tree=BVHTree.FromBMesh(bm2); pairs=tree.overlap(tree)
nadj=0
for i,j in pairs:
    if i>=j: continue
    a=set(v.index for v in bm2.faces[i].verts); b_=set(v.index for v in bm2.faces[j].verts)
    if a&b_: continue
    nadj+=1
print('self-intersecting face pairs (non-adjacent)',nadj)
V=np.array([v.co[:] for v in bm2.verts]); F=np.array([[v.index for v in f.verts] for f in bm2.faces])
np.savez(S+'/ear_final.npz',V=V,F=F,nskin=len(Fs))
