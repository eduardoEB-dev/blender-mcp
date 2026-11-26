import bpy,bmesh,numpy as np,json
from mathutils import Vector
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
o=bpy.data.objects['PlushNose'];pass
backup=bpy.data.objects['nose_PRE_SMOOTH_BACKUP']
fit=np.load(r'G:\Blender\blender-mcp\scratch\nose_smooth_ellipsoid.npz');A=fit['Aworld'];c=fit['center'];n=fit['n'];plane=float(fit['plane']);M=fit['M'];Mi=np.linalg.inv(M)
bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
original=list(bm.verts);source={v:v.co.copy() for v in original}
def wp(v):return (M@np.r_[v.co[:],1])[:3]
def radial(p):q=p-c;return float(np.sqrt(q@A@q))
layer=bm.faces.layers.int.new('nose_outer_surface')
for f in bm.faces:f[layer]=int(all(radial(wp(v))>.88 for v in f.verts) and any(wp(v)@n<plane-.003 for v in f.verts))
external={v for f in bm.faces if f[layer] for v in f.verts}
locked=set(original)-external
locked_coords=[tuple(v.co) for v in locked]
print('outer vertices',len(external),'attachment/backing vertices fixed',len(locked),'exterior faces',sum(f[layer] for f in bm.faces))
# Add resolution only to the outer surface; no remeshing or modifier is used.
edges=[e for e in bm.edges if any(f[layer] for f in e.link_faces) and np.linalg.norm(wp(e.verts[0])-wp(e.verts[1]))>.8]
bmesh.ops.subdivide_edges(bm,edges=edges,cuts=3,use_grid_fill=True)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if f[layer]])
Ai=np.linalg.inv(A);k=plane-n@c;den=n@Ai@n;section=c+(Ai@n)*(k/den);sectionfactor=1-k*k/den
moved=[]
for v in bm.verts:
 if not any(f[layer] for f in v.link_faces):continue
 p=wp(v)
 if abs(p@n-plane)<.003:
  d=p-section;d-=n*(d@n);q=section+d*np.sqrt(sectionfactor/(d@A@d))
 else:
  d=p-c;q=c+d/np.sqrt(d@A@d)
 v.co=Vector((Mi@np.r_[q,1])[:3]);moved.append(v)
final_coords={tuple(v.co) for v in bm.verts}
assert all(p in final_coords for p in locked_coords),'Attachment geometry changed'
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update();bad=sum(not e.is_manifold for e in bm.edges);assert bad==0;assert bm.calc_volume(signed=True)>0
for f in bm.faces:f.smooth=bool(f[layer])
bm.faces.layers.int.remove(layer)
new=bpy.data.meshes.new('PlushNose_smooth_outer_surface');bm.to_mesh(new);bm.free();o.data=new;new.update()
# Original surface displacement uses stable retained vertex references before BMesh conversion.
report={'object':o.name,'original_vertices':len(original),'new_vertices':len(new.vertices),'outer_vertices_smoothed':len(moved),'backing_attachment_vertices_fixed':len(locked),'nonmanifold_edges':bad,'backup':backup.name,'method':'smooth fitted ellipsoid outer surface with local subdivision; backing and key holes retained','head_cuts':'undone; filled head kept for review'}
o['nose_smoothing_report']=json.dumps(report)
open(r'G:\Blender\blender-mcp\scratch\nose_smooth_report.json','w').write(json.dumps(report,indent=2))
print(json.dumps(report))
