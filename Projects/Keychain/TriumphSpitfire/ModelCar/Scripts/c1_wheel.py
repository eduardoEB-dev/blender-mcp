import sys,contextlib,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from c1_coupon import *
import numpy as np
from mathutils import Vector
for folder in ['blender-core','blender-asset-qa']:
 sys.path.insert(0,str(P.parents[3]/'.claude/skills-off'/folder/'scripts'))
import qa_check,self_intersect
def shader(mat):
 mat.use_nodes=True
 bs=mat.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=mat.diffuse_color
 bs.inputs['Roughness'].default_value=.68 if 'tire' in mat.name else .32
 if 'wheel' in mat.name:bs.inputs['Metallic'].default_value=.68
start()
params=json.loads((P/'Data/wheel_params.json').read_text())
globals().update(params)
R=od/2;B=seat_d/2;H=stop_z+width;A=socket_d/2
# 2 mm crown flat, elliptical shoulders with a 45 degree bed lead
arc=[(R-5+5*cos(i*pi/48),1+(width/2-1)*sin(i*pi/48)) for i in range(25)]
arc=arc[:14];arc.append((arc[-1][0]+arc[-1][1]-width/2,width/2))
bore=B+radial_gap
t=turn([(bore,0)]+[(r,width/2-x) for r,x in arc[::-1]]+[(r,width/2+x) for r,x in arc]+[(bore,width)])
w=turn([(A+.4,0),(stop_d/2,0),(stop_d/2,stop_z),(B,stop_z),(B,H-.3),(B-.35,H),(B-.95,H),(9.6,H-1.45),(6.35,H-1.45),(hubcap_d/2,H-.65)]+[(hubcap_d/2*cos(i*pi/32),H-.65+1.25*sin(i*pi/32)) for i in range(1,16)]+[(0,H+.6),(0,depth),(A,depth),(A,.4)])
for i in range(vents):
 a=2*pi*i/vents+.013
 tool=turn([(0,H-2.35),(.84,H-2.35),(1.15,H-1.6),(1.15,H),(0,H)],32)
 tool.location=(8.45*cos(a),8.45*sin(a),0);cut(w,tool)
for i in range(4):
 a=pi/12+i*pi/2+.013
 tool=turn([(0,H-2),(.8,H-2),(.8,H-.65),(.54,H-.37),(0,H-.37)],6)
 tool.location=(6.75*cos(a),6.75*sin(a),0);cut(w,tool,'UNION')
p=turn([(0,0),(pin_d/2,0),(pin_d/2,pin_length),(0,pin_length)],96)
log={}
for o,name,dims,color in [(t,'W1_tire',(od,od,width),(.025,.025,.025)),(w,'W2_wheel',(stop_d,stop_d,H+.6),(.55,.58,.62)),(p,'W3_axle_pin',(pin_d,pin_d,pin_length),(.2,.2,.2))]:
 row=log[name]=export(o,name,'W_wheels',dims)
 mat=b.data.materials.new(name);mat.diffuse_color=(*color,1);shader(mat);o.data.materials.append(mat)
 row['qa']=qa_check.run([name],profile='print')
 with contextlib.redirect_stdout(io.StringIO()):row['self']=self_intersect.run([name],max_list=2)
 print(name,row['qa']['errors'],row['self']['pass'],flush=True)
t.location.z=stop_z;p.location.z=-pin_length/2;b.context.view_layer.update()
with contextlib.redirect_stdout(io.StringIO()):log['fit']=self_intersect.run([t.name,p.name],against=w.name,max_list=2)
def ring(o,r):
 v=np.array([v.co[:] for v in o.data.vertices]);d=np.linalg.norm(v[:,:2],axis=1)
 return v[abs(d-r)<.0001,:2]
t.location.z+=.01;b.context.view_layer.update()
with contextlib.redirect_stdout(io.StringIO()):log['before_stop_0.01']=self_intersect.run([t.name],against=w.name,max_list=2)
t.location.z=stop_z
crown=ring(t,R)
log.update(roundness=float(R-np.linalg.norm(crown,axis=1).min()*cos(pi/192)),concentricity=float(np.linalg.norm(crown.mean(0)-ring(w,B).mean(0))),gap=float(np.linalg.norm(ring(t,bore),axis=1).min()-np.linalg.norm(ring(w,B),axis=1).max()))
(P/'Validation/C1_wheel_validation.json').write_text(json.dumps(log,indent=2,default=str))


# Load the original indexed mesh with no edit operators on the source.
import hashlib
data=(P/'GLB/Spitfire v1.glb').read_bytes()
assert hashlib.sha256(data).hexdigest()=='ca763dc1206122f34847bfe12dbe92621346cd7df96e586c7001c94acd089725'
jl=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+jl]);prim=doc['meshes'][0]['primitives'][0]
def read(i):
 a=doc['accessors'][i];view=doc['bufferViews'][a['bufferView']]
 return np.frombuffer(data,{5125:'<u4',5126:'<f4'}[a['componentType']],a['count']*(3 if a['type']=='VEC3' else 1),28+jl+view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
v=read(prim['attributes']['POSITION'])[:,[0,2,1]]*[240,-240,240];f=read(prim['indices'])
sc=b.context.scene
def source(f,name):
 m=b.data.meshes.new(name);m.vertices.add(len(v));m.vertices.foreach_set('co',v.astype('f').flatten())
 m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.astype('i').flatten())
 m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'));m.update()
 o=b.data.objects.new(name,m);sc.collection.objects.link(o);o.hide_select=True
 mat=b.data.materials.new(name);mat.diffuse_color=(.46,.035,.022,1);shader(mat);m.materials.append(mat);return o
ref=source(f,'REFERENCE GLB 240 mm');ref.hide_render=True;ref.hide_set(True)
groups=[]
for y in axle_y:
 for s in [1,-1]:
  group=[]
  for obj,dz in zip([t,w,p],[stop_z,0,-pin_length/2]):
   o=obj if not groups else obj.copy()
   if groups:sc.collection.objects.link(o)
   o.rotation_euler.y=s*pi/2;o.location=(s*(half_track-width/2-stop_z+dz),y,R);group.append(o)
  groups.append(group)
b.ops.object.camera_add();cam=sc.camera=b.context.object;cam.data.type='ORTHO';cam.data.clip_end=2000
sc.world=b.data.worlds.new('Studio');sc.world.color=(.55,.59,.65);sc.world.use_nodes=True;sc.world.node_tree.nodes.get("Background").inputs[0].default_value=(.55,.59,.65,1)
for xyz,energy in [((3,-4,6),3),((2,4,1),1.4),((-3,-1,3),2)]:
 b.ops.object.light_add(type='SUN',location=xyz);l=b.context.object;l.data.energy=energy;l.data.angle=.18;l.rotation_euler=Vector(xyz).to_track_quat('Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True;sc.render.resolution_percentage=100
def shot(name,center,xyz,size,x=850,y=850):
 cam.location=Vector(center)+Vector(xyz).normalized()*400;cam.rotation_euler=Vector(xyz).to_track_quat('Z','Y').to_euler()
 cam.data.ortho_scale=size;sc.render.resolution_x=x;sc.render.resolution_y=y
 sc.render.filepath=str(P/'Renders/2026-12-14_codex-wheel'/(name+'.png'))
 if name:b.ops.render.render(write_still=True)
center=(half_track,axle_y[0],R)
shot('',center,(1,-.65,.45),51)
active(w);save('Wheel')
for g in groups[1:]:
 for o in g:o.hide_render=True
shot('quarter',center,(1,-.65,.45),51);shot('side',center,(1,0,0),48)
for g in groups:
 for o in g:o.hide_render=False
# Temporary visualization only, crop the old fused wheels inside the arch.
x,y,z=v[f].mean(axis=1).T
keep=np.ones(len(f),bool)
for yc in axle_y:
 keep &= ~((abs(x)>28)&(np.hypot(y-yc,z-21)<np.where(z<18,22.1,19.85)))
proxy=source(f[keep],'Display crop')
shot('car_side',(0,0,38),(1,0,0),263,1450,570)
shot('car_front',(0,0,38),(0,-1,0),113,900,740)

