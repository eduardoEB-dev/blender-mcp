"""Colour copy for looking: blender -b step2.blend --python colors.py -- out.blend renderprefix"""
import bpy,sys,numpy as np
from mathutils import Vector
out,pre=sys.argv[-2:]; D=bpy.data
def mat(n,h):
    m=D.materials.new(n); m.use_nodes=True; c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; c=[x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=.55; m.diffuse_color=c; return m
W,K,R,B,G=mat('White','F4F4F2'),mat('Black','101010'),mat('Red','C12E1F'),mat('Brown','8B5A2B'),mat('Beige','D8C3A5')
C={'_TMP_Hat_GreenCurve':B,'V5_Brim':B,'V5_HatCuff':G,'V5_PlushEarR':K,'_TMP_PREVIEW_EarL_Seated':K,'_TMP_V5_EyeL_SmoothJoin':K,'_TMP_V5_EyeR_SmoothJoin':K,'_TMP_V5_PlushNose_BackSmooth':K,'V5_PlushTongue':R}
ob=[o for o in D.objects if o.type=='MESH' and 'ORIGINAL' not in o.name]; g=np.load('groove.npy')
for o in ob:
    m=o.data; m.materials.clear(); m.materials.append(C.get(o.name,W)); ix=np.zeros(len(m.polygons),int)
    if o.name.startswith('V6_Foot'):
        m.materials.append(K); assert len(m.vertices)==len(g); s=np.empty(len(m.polygons),int); m.polygons.foreach_get('loop_start',s); n=np.empty(len(m.polygons),int); m.polygons.foreach_get('loop_total',n); v=np.empty(len(m.loops),int); m.loops.foreach_get('vertex_index',v); ix=(np.add.reduceat(np.minimum(g[v],3.),s)/n<1.1-.02).astype(int); print('@',o.name,'black faces',ix.sum())
    m.polygons.foreach_set('material_index',ix); m.update()
bpy.ops.wm.save_as_mainfile(filepath=out,compress=False); print('@ WROTE',out)
s=bpy.context.scene
for o in D.objects:
    if o not in ob: o.hide_render=True
F=32.92; me=D.meshes.new('fl'); z=3000; me.from_pydata([(-z,-z,F),(z,-z,F),(z,z,F),(-z,z,F)],[],[(0,1,2,3)]); fl=D.objects.new('fl',me); s.collection.objects.link(fl); me.materials.append(mat('floor','D9DEE4'))
w=D.worlds.new('w'); s.world=w; w.use_nodes=True; bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); bg.inputs[0].default_value=(.85,.9,1,1); bg.inputs[1].default_value=.55
def sun(d,e,a): l=D.lights.new('s','SUN'); l.energy=e; l.angle=a; o=D.objects.new('s',l); s.collection.objects.link(o); o.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler()
sun((-.6,-.8,1.1),2.4,.35); sun((.9,.5,.8),.9,.6)
s.render.engine='CYCLES'; s.cycles.samples=48; s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'
try:
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',True) for d in p.devices]; s.cycles.device='GPU'
except Exception as e: print('@ cpu',e)
s.render.resolution_x=s.render.resolution_y=900; c=D.cameras.new('c'); c.lens=85; c.clip_end=9000; cam=D.objects.new('c',c); s.collection.objects.link(cam); s.camera=cam; T=Vector((462,0,172))
s.frame_set(1)
for n,d in dict(front=(0,-1,.16),fr34=(-.72,-.8,.28),side=(1,-.04,.14),back34=(.7,.8,.3)).items(): cam.location=T+Vector(d).normalized()*980; cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'{pre}_{n}.png'; bpy.ops.render.render(write_still=True)

qL=[('V6_FootL',np.load('V6_FootL_raw.npz')['q'],75),('V6_FootR',np.load('V6_FootR_raw.npz')['q'],75),('V6_Tail',np.load('tail_cut.npz')['axis'],55)]
for n,a,k in qL: D.objects[n].location-=Vector(a)*k
fl.hide_render=True; cd=cam.data; sh=dict(x_front=((-.75,-1,.12),(462,-30,120),900),x_back=((.75,.9,.12),(462,30,110),900),x_under=((-.15,-.5,-1),(462,-20,60),950))
for n,(d,t,k) in sh.items(): T=Vector(t); cam.location=T+Vector(d).normalized()*k; cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'{pre}_{n}.png'; bpy.ops.render.render(write_still=True)

for n,a,k in qL: D.objects[n].location+=Vector(a)*k
T=Vector((421,-125,80)); cam.location=T+Vector((-.25,-1,.15)).normalized()*330; cam.rotation_euler=(T-cam.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'{pre}_zoom.png'; bpy.ops.render.render(write_still=True)
