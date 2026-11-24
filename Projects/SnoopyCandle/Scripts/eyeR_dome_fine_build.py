import bpy, bmesh, numpy as np
from mathutils import Vector as V2, Matrix
from mathutils.geometry import delaunay_2d_cdt
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
P=r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts"
b=np.load(S+r"\domebuild_R3.npz"); f=np.load(P+r"\eye_split_R.npz")
O,e1,e2,n=f['O'],f['e1'],f['e2'],f['n']
ring,inner=b['ring'],b['inner']; R=len(ring)
hmap=np.r_[b['hr'],b['hi']]
pts=[V2((float(a),float(c))) for a,c in np.vstack([ring,inner])]
vo,eo,fo,ovo,oeo,ofo=delaunay_2d_cdt(pts,[(i,(i+1)%R) for i in range(R)],[list(range(R))],1,1e-6)
uv=np.array([tuple(p) for p in vo]); Nv=len(uv)
src=[o[0] if o else -1 for o in ovo]; assert min(src)>=0
h=hmap[src]
ridx=-np.ones(R,int)
for i,k in enumerate(src):
    if k<R: ridx[k]=i
assert (ridx>=0).all()
P2=O+np.outer(uv[:,0],e1)+np.outer(uv[:,1],e2)
Vw=np.vstack([P2, P2+h[:,None]*n])          # bottom w=0, top dome
Minv=np.array(bpy.data.objects['PlushDog'].matrix_world.inverted())
Vl=(Minv[:3,:3]@Vw.T).T+Minv[:3,3]
F=[list(t) for t in fo]+[[i+Nv for i in t[::-1]] for t in fo]
for i in range(R):
    a=ridx[i]; c=ridx[(i+1)%R]; F.append([a,c,c+Nv,a+Nv])
for o in [o for o in bpy.data.objects if o.name=='EyeR_dome_Smooth']:
    m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
me=bpy.data.meshes.new('EyeR_dome_Smooth'); me.from_pydata(Vl.tolist(),[],F)
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
bad=sum(1 for e in bm.edges if not e.is_manifold); vol=bm.calc_volume(signed=True); bm.to_mesh(me); bm.free()
eye=bpy.data.objects['EyeR']
ob=bpy.data.objects.new('EyeR_dome_Smooth',me); eye.users_collection[0].objects.link(ob)
ob.matrix_world=Matrix.Translation((0,0,30))@bpy.data.objects['EyeR_dome'].matrix_world
print('verts',len(me.vertices),'bad',bad,'vol %.1f'%vol)
