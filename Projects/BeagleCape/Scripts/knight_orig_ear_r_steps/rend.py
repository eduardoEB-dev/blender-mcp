import bpy, numpy as np, json, sys, math
from mathutils import Vector
S=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load(S+'/orig.npz'); V,F=d['V'],d['F']
c=np.array([214,24,120.]); m=(np.linalg.norm(V[F].mean(1)-c,axis=1)<38)
FF=F[m]; u,inv=np.unique(FF,return_inverse=True)
me=bpy.data.meshes.new('o'); me.from_pydata(V[u].tolist(),[],inv.reshape(-1,3).tolist()); me.update()
o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o)
for p in me.polygons: p.use_smooth=False
mat=bpy.data.materials.new('w'); o.data.materials.append(mat)
def dots(P,col,name,r=0.35):
    for p in P:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=p,segments=8,ring_count=6)
        s=bpy.context.object; s.color=col
fr=np.array(json.load(open(S+'/picks.json')))+[85,0,0]
bk=np.array(json.load(open(S+'/back.json')))+[85,0,0]
dots(fr,(1,0,0,1),'f'); dots(bk[::3],(0,0.4,1,1),'b')
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='OBJECT'
o.color=(0.85,0.85,0.85,1); sc.render.resolution_x=900; sc.render.resolution_y=900
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=55; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
for nm,dirn in [('side',(1,0,0)),('back',(0,1,0)),('top',(0,0,1)),('diag',(1,1,0.4)),('front',(0.4,-1,0.2))]:
    dv=Vector(dirn).normalized(); co.location=Vector(c)+dv*150
    co.rotation_euler=(-dv).to_track_quat('-Z','Y' if nm=='top' else 'Z').to_euler()
    sc.render.filepath=S+'/r_'+nm+'.png'; bpy.ops.render.render(write_still=True)
