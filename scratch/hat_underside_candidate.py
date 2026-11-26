import bpy,bmesh,numpy as np,json,time
from pathlib import Path
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
h=bpy.data.objects['_SC_Rest_Rebuild'];s=np.load(r'G:/Blender/blender-mcp/scratch/original_hat_source.npz');m=np.array(bpy.data.objects['PlushHat'].matrix_world);sv=s['v']@m[:3,:3].T+m[:3,3]
created=[]
def mk(name,v,f):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);created.append(o);return o
def boolean(o,c,op):
 mod=o.modifiers.new('Restore lower source silhouette','BOOLEAN');mod.object=c;mod.operation=op;mod.solver='EXACT';bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
src=mk('original_hat_underside_TEMP',sv.tolist(),s['f'].tolist())
# Only the lower front shelf: preserve the rounded corner crease and all upper features.
C=np.array([234.3045,2.6945]);angles=np.radians(np.linspace(-118.62,17.62,241));xy=np.vstack((C,C+120*np.c_[np.cos(angles),np.sin(angles)]));n=len(xy)
v=np.vstack((np.c_[xy,np.full(n,200.)],np.c_[xy,np.full(n,280.)]));f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
for i in range(n):j=(i+1)%n;f.append((i,j,j+n,i+n))
cut=mk('underside_restore_removal_TEMP',v.tolist(),f);boolean(cut,src,'DIFFERENCE')
candidate=h.copy();candidate.data=h.data.copy();candidate.name='hat_ORIGINAL_UNDERSIDE_CANDIDATE';bpy.context.scene.collection.objects.link(candidate);boolean(candidate,cut,'DIFFERENCE')
bm=bmesh.new();bm.from_mesh(candidate.data);bad=sum(not e.is_manifold for e in bm.edges);vol=abs(bm.calc_volume())*abs(candidate.matrix_world.determinant());bm.free()
report={'candidate':candidate.name,'vertices':len(candidate.data.vertices),'faces':len(candidate.data.polygons),'nonmanifold_edges':bad,'volume_mm3':vol,'brim_cut_protection':'Only difference operations on current hat; existing brim void cannot be filled','scope':'front lower shelf below z280, crease-to-crease','applied':False,'saved':False}
candidate.hide_set(True);candidate.hide_render=True
for o in created:
 me=o.data;bpy.data.objects.remove(o,do_unlink=True)
 if me.users==0:bpy.data.meshes.remove(me)
Path(r'G:/Blender/blender-mcp/scratch/hat_underside_candidate_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
