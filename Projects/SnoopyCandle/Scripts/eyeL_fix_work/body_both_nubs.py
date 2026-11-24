import bpy,bmesh,numpy as np
from mathutils import Vector
W=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\eyeL_fix_work'
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.mode=='EDIT_MESH':bpy.ops.object.mode_set(mode='OBJECT')
d=np.load(W+'/fix.npz');B=d['B'];o=bpy.data.objects['PlushDog']
if not o.get('before_both_eye_nub_cleanup'):
 original=o.data.copy();original.use_fake_user=True;o['before_both_eye_nub_cleanup']=original.name
o.data=bpy.data.meshes[o['before_both_eye_nub_cleanup']].copy()
u=np.linspace(-4.5,4.5,46);v=np.linspace(-4,4,41);x,y=np.meshgrid(u,v);x=x.ravel();y=y.ravel();coef=d['coef'];z=np.c_[np.ones(len(x)),x,y,x*x,x*y,y*y]@coef
rr=np.sqrt((x/4.5)**2+(y/4)**2);z+=.03+30*np.maximum(rr-.75,0)**3
uv=np.c_[x,y]+d['uvc'];N=len(x);bot=np.c_[uv,z];top=np.c_[uv,np.full(N,100.)];verts=np.vstack([bot,top])@B.T
nx=len(u);ny=len(v);F=[]
for j in range(ny-1):
 for i in range(nx-1):
  k=j*nx+i;F.extend([(k,k+1,k+1+nx,k+nx),(k+N+nx,k+N+1+nx,k+N+1,k+N)])
bnd=list(range(nx))+[j*nx+nx-1 for j in range(1,ny)]+list(range((ny-1)*nx+nx-2,(ny-1)*nx-1,-1))+[j*nx for j in range(ny-2,0,-1)]
for a,b in zip(bnd,bnd[1:]+bnd[:1]):F.append((a,b,b+N,a+N))
# Apply the same local surface cutter to both sides of the current body.
C=242.8679428100586
Mi=o.matrix_world.inverted()
for side in ('L','R'):
 V=verts.copy()
 if side=='R':V[:,0]=2*C-V[:,0]
 me=bpy.data.meshes.new('_nub_cap_'+side);me.from_pydata([Mi@Vector(p) for p in V],[],F)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 cut=bpy.data.objects.new('_nub_cap_'+side,me);o.users_collection[0].objects.link(cut);cut.matrix_world=o.matrix_world
 md=o.modifiers.new('Remove outer eye nub '+side,'BOOLEAN');md.solver='MANIFOLD';md.operation='DIFFERENCE';md.object=cut
 new=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.remove(md);o.data=new
 bpy.data.objects.remove(cut,do_unlink=True);bpy.data.meshes.remove(me)
 bm=bmesh.new();bm.from_mesh(new);bad=sum(not e.is_manifold for e in bm.edges);print(side,'body',len(bm.verts),'bad',bad,'volume',bm.calc_volume()*abs(o.matrix_world.determinant()));bm.free();assert bad==0
print('Both nubs cut from current body; eye parts untouched')
