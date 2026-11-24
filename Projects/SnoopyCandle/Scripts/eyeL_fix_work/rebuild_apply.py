import bpy,bmesh,numpy as np,os,json
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
W=r'D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\eyeL_fix_work'
assert bpy.data.filepath.endswith('SnoopyCandle_V4.blend')
if bpy.context.mode=='EDIT_MESH':bpy.ops.object.mode_set(mode='OBJECT')
o=bpy.data.objects['EyeL_black'];B=np.load(W+'/basis.npy')
if not o.get('eyeL_prerebuild_mesh'):
 m=o.data.copy();m.use_fake_user=True;o['eyeL_prerebuild_mesh']=m.name
src=bpy.data.meshes[o['eyeL_tip_original_mesh']];o.data=src.copy()
d=np.load(W+'/rebuild_patch.npz');pts=d['pts'];nb=d['nb'];edges=[];start=0
for n in nb:
 edges.extend([(start+i,start+(i+1)%n) for i in range(n)]);start+=n
vo,eo,fo,orig,_,_=delaunay_2d_cdt([Vector(p) for p in pts],edges,[],0,1e-7)
uv=np.array([v[:] for v in vo]);srcid=np.array([x[0] for x in orig]);height=d['height'][srcid];E=np.array(edges);a=pts[E[:,0]];b=pts[E[:,1]];tris=[]
for f in fo:
 if len(f)!=3:continue
 q=uv[list(f)].mean(0);inside=np.count_nonzero(((a[:,1]>q[1])!=(b[:,1]>q[1]))&(q[0]<a[:,0]+(q[1]-a[:,1])*(b[:,0]-a[:,0])/(b[:,1]-a[:,1]+1e-30)))%2
 if inside:tris.append(f)
from collections import Counter
count=Counter(tuple(sorted(e)) for f in tris for e in zip(f,f[1:]+f[:1]));bd=[e for e,c in count.items() if c==1]
N=len(uv);V=np.vstack([np.c_[uv,height],np.c_[uv,np.full(N,61.9101)]])@B.T;F=list(tris)+[[x+N for x in reversed(f)] for f in tris]+[[a,b,b+N,a+N] for a,b in bd]
Mi=o.matrix_world.inverted()
def obj(name,V,F):
 me=bpy.data.meshes.new(name);me.from_pydata([Mi@Vector(p) for p in V],[],F);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(name,me);o.users_collection[0].objects.link(ob);ob.matrix_world=o.matrix_world;return ob
def boolean(c,op):
 md=o.modifiers.new(op,'BOOLEAN');md.solver='MANIFOLD';md.operation=op;md.object=c;new=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.remove(md);o.data=new
 me=c.data;bpy.data.objects.remove(c,do_unlink=True);bpy.data.meshes.remove(me)
patch=obj('_clean_lid',V,F)
# Remove the original end, leaving the pupil junction untouched.
outline=np.array([[210,218],[233.1,218],[233.1,234.4],[210,234.4]])
Vbox=np.vstack([np.c_[outline,np.full(4,55.)],np.c_[outline,np.full(4,90.)]])@B.T
Fbox=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
cut=obj('_old_lid_removal',Vbox,Fbox);boolean(cut,'DIFFERENCE');boolean(patch,'UNION')
# Smooth shading on the top, flat back and walls retained.
for f in o.data.polygons:
 normal=o.matrix_world.to_3x3().inverted().transposed()@f.normal
 cp=np.array((o.matrix_world@f.center)[:])@B
 if cp[0]<233.6 and cp[1]<235:
  f.use_smooth=True
bm=bmesh.new();bm.from_mesh(o.data)
for e in bm.edges:
 if e.is_manifold and e.calc_face_angle()>1.0:e.smooth=False
bm.to_mesh(o.data)
bad=sum(not e.is_manifold for e in bm.edges);vol=bm.calc_volume(signed=True)*abs(o.matrix_world.determinant());print('rebuilt',len(bm.verts),'verts',bad,'non-manifold','volume',vol);bm.free();assert bad==0 and vol>0
print('unsaved rebuild')
