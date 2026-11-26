import bpy,bmesh,numpy as np,json
from mathutils import Vector
x=bpy.data.objects['PlushNose'];backup=bpy.data.objects['nose_PRE_SMOOTH_BACKUP'];fit=np.load(r'G:\Blender\blender-mcp\scratch\nose_smooth_ellipsoid.npz')
A=fit['Aworld'];c=fit['center'];n=fit['n'];plane=float(fit['plane']);M=fit['M'];Mi=np.linalg.inv(M)
eig,U=np.linalg.eigh(A);T=U@np.diag(1/np.sqrt(eig))
bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=192,v_segments=96,radius=1)
for v in bm.verts:v.co=Vector(c+T@np.array(v.co[:]))
res=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-5,plane_co=Vector(n*plane),plane_no=Vector(n),clear_outer=True,clear_inner=False)
bound=[e for e in bm.edges if e.is_boundary];assert bound
newfaces=bmesh.ops.holes_fill(bm,edges=bound,sides=0)['faces']
for f in bm.faces:f.smooth=f not in newfaces
bmesh.ops.triangulate(bm,faces=list(newfaces))
for v in bm.verts:v.co=Vector((Mi@np.r_[v.co[:],1])[:3])
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert not any(not e.is_manifold for e in bm.edges)
me=bpy.data.meshes.new('Nose_clean_elliptical_back_rim');bm.to_mesh(me);bm.free()
# Recover the exact original attachment voids from a small slab behind the backing.
# Only negative space already present in the backed-up nose is used as a cutter.
e1=np.cross(n,np.array([0,0,1.]));e1/=np.linalg.norm(e1);e2=np.cross(n,e1)
section=c+np.linalg.inv(A)@n*((plane-n@c)/(n@np.linalg.inv(A)@n))
V=[]
for d in [-9,1]:
 for u,v in [(-9,-6.5),(9,-6.5),(9,6.5),(-9,6.5)]:V.append((Mi@np.r_[section+e1*u+e2*v+n*d,1])[:3])
F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
boxme=bpy.data.meshes.new('_attachment_void_box');boxme.from_pydata(V,[],F)
bm=bmesh.new();bm.from_mesh(boxme);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(boxme);bm.free()
box=bpy.data.objects.new('_original_attachment_voids',boxme);bpy.context.scene.collection.objects.link(box);box.matrix_world=x.matrix_world.copy()
orig=bpy.data.objects.new('_nose_original_for_voids',backup.data.copy());bpy.context.scene.collection.objects.link(orig);orig.matrix_world=x.matrix_world.copy()
cand=bpy.data.objects.new('_clean_nose_candidate',me);bpy.context.scene.collection.objects.link(cand);cand.matrix_world=x.matrix_world.copy()
def boolean(obj,cutter,op):
 md=obj.modifiers.new('Temporary attachment preservation','BOOLEAN');md.solver='MANIFOLD';md.operation=op;md.object=cutter
 try:new=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 finally:obj.modifiers.remove(md)
 old=obj.data;obj.data=new
 if old.users==0:bpy.data.meshes.remove(old)
 return new
try:
 source=np.load(r'G:\Blender\blender-mcp\scratch\nose_outline_source.npz')['w']
 loops=np.load(r'G:\Blender\blender-mcp\scratch\nose_outline_loops.npz')
 for key in ['loop1','loop2']:
  points=source[loops[key]];uv=np.c_[points@e1,points@e2];lo=uv.min(0)-.15;hi=uv.max(0)+.15
  vertices=[]
  for depth in [plane-6,plane+.3]:
   for u,v in [(lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1])]:vertices.append((Mi@np.r_[e1*u+e2*v+n*depth,1])[:3])
  bm2=bmesh.new();mesh=bpy.data.meshes.new('_individual_original_key_pocket');mesh.from_pydata(vertices,[],F);bm2.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm2,faces=list(bm2.faces));bm2.to_mesh(mesh);bm2.free()
  oldbox=box.data;box.data=mesh
  if oldbox.users==0:bpy.data.meshes.remove(oldbox)
  boolean(box,orig,'DIFFERENCE');new=boolean(cand,box,'DIFFERENCE')
 bm=bmesh.new();bm.from_mesh(new);bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0;bm.free()
 # Smooth outer shading, flat backing and unchanged pocket faces.
 # Use analytic normal coordinate to identify the backing plane in local original placement.
 for f in new.polygons:
  p=(M@np.r_[f.center[:],1])[:3]
  f.use_smooth=bool(abs(p@n-plane)>.002)
 x.data=new
 report={'vertices':len(new.vertices),'nonmanifold_edges':bad,'clean_elliptical_back_rim':True,'original_attachment_voids_restored':True,'backup':backup.name,'head':'filled, no seat cuts','parts':'kept separate for inspection'}
 x['nose_smoothing_report']=json.dumps(report);print(json.dumps(report));open(r'G:\Blender\blender-mcp\scratch\nose_smooth_report.json','w').write(json.dumps(report,indent=2))
finally:
 for ob in [box,orig,cand]:
  data=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
  if data.users==0:bpy.data.meshes.remove(data)

