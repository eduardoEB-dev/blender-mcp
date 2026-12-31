import bpy as b,bmesh,json,math,struct
from pathlib import Path
from math import sin,cos,pi
P=Path(__file__).resolve().parents[1]
O=b.ops.object
def start():
 assert b.data.filepath==''
 b.ops.wm.read_factory_settings(use_empty=True)
 u=b.context.scene.unit_settings
 u.system='METRIC';u.scale_length=.001;u.length_unit='MILLIMETERS'
def active(o):
 O.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
def turn(profile,n=192):
 v=[];f=[];rings=[]
 for r,z in profile:
  rings.append([len(v)+i for i in range(n if r else 1)])
  v.extend((r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for i in range(len(rings[-1])))
 for a,c in zip(rings,rings[1:]+rings[:1]):
  for i in range(n):
   face=list(dict.fromkeys([a[i%len(a)],a[(i+1)%len(a)],c[(i+1)%len(c)],c[i%len(c)]]))
   if len(face)>2:f.append(face)
 m=b.data.meshes.new('turned');m.from_pydata(v,[],f);m.update()
 o=b.data.objects.new('part',m);b.context.collection.objects.link(o);return o
def box(w,h,d,x=0,y=0,z=0):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+d/2))
 o=b.context.object;o.dimensions=w,h,d;O.transform_apply(location=True,rotation=False,scale=True);return o
def cut(o,t,op='DIFFERENCE'):
 active(o);m=o.modifiers.new('tool','BOOLEAN');m.operation=op;m.solver='MANIFOLD';m.object=t
 O.modifier_apply(modifier=m.name);b.data.objects.remove(t,do_unlink=True)
def mark(o,s,x,y,z):
 b.ops.object.text_add(location=(x,y,z))
 t=b.context.object;d=t.data;d.body=s;d.align_x=d.align_y='CENTER';d.extrude=.4;d.resolution_u=3
 O.convert(target='MESH');t=b.context.object;t.scale.x=t.scale.y=3.1/t.dimensions.y
 O.transform_apply(location=False,rotation=False,scale=True)
 b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.mesh.remove_doubles();O.mode_set(mode='OBJECT')
 cut(o,t)
def pin():return turn([(0,0),(2,0),(2,9.4),(0,9.4)],96)
def export(o,name,folder,dims):
 o.name=name;active(o)
 path=P/'Exports'/folder;path.mkdir(exist_ok=True)
 file=path/(name+'.stl')
 b.ops.wm.stl_export(filepath=str(file),export_selected_objects=True,ascii_format=False)
 data=file.read_bytes();assert len(data)==84+50*struct.unpack_from('<I',data,80)[0]
 bm=bmesh.new();bm.from_mesh(o.data)
 bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
 actual=[round(x,4) for x in o.dimensions]
 print(name,actual,bad,flush=True)
 assert bad==0 and bm.calc_volume(signed=True)>0 and all(abs(a-d)<.005 for a,d in zip(actual,dims))
 bm.free()
 return dict(mm=actual,bad_edges=bad,triangles=(len(data)-84)//50)
def save(kind):
 for i in range(1,1000):
  path=P/'Blender'/('Spitfire_%s_v%03d.blend'%(kind,i))
  if not path.exists():break
 b.context.preferences.filepaths.file_preview_type='NONE' # Codex sandbox account has no user folder: thumbnails made junk-named folders
 assert not path.exists();b.ops.wm.save_as_mainfile(filepath=str(path))
if __name__=='__main__':
 start();log={}
 def put(o,name,x,y,*dims):
  log[name]=export(o,name,'K0_coupon',dims);o.location=(x,y,0)
 for i,g in enumerate([15,20,25]):
  r=2+g/100
  o=box(11,15,6.4);t=turn([(0,1.4),(r,1.4),(r,6),(r+.4,6.4),(r+.4,7),(0,7)],96);t.location.y=2.5;cut(o,t)
  mark(o,str(g),0,-4,6.4);put(o,'socket_%d'%g,i*14,0,11,15,6.4)
  for j in range(2):
   o=box(11,15,4.5);cut(o,box(2*r,2*r,4,0,2.5,1.4));mark(o,str(g),0,-4,4.5)
   put(o,'key_%d_%s'%(g,'AB'[j]),14*i,18+18*j,11,15,4.5)
  put(box(4,4,6),'key_plug%d'%i,43,10*i,4,4,6)
  gap=[10,15,20][i];a=11.5+gap/100
  o=turn([(a,0),(17,0),(17,3),(a,3)]);mark(o,str(gap),0,-14,3)
  put(o,'bore_%d'%gap,37*i,66,34,34,3)
 for i in range(5):put(pin(),'pin%d'%i,52,i*9,4,4,9.4)
 put(turn([(8,0),(12.8,0),(12.8,1.2),(11.5,1.2),(11.5,4.2),(8,4.2)]),'seat',75,29,25.6,25.6,4.2)
 o=box(60,14,4.4)
 for i,g in enumerate([6,7,8,9,10,12]):
  x=10*i-25;cut(o,box(g/10,10,4,x,3,1.4));mark(o,str(g),x,-4.5,4.4)
 put(o,'PET',25,-18,60,14,4.4)
 (P/'Validation/C1_coupon.json').write_text(json.dumps(log,indent=2))
 save('Coupon')
