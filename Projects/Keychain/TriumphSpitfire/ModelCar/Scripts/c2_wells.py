"""Run after c2_body.py. Reuse the unmodified pre-well checkpoint."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from c2_fasteners import *
import numpy as np
def load_stage(n):
 path=P/'Blender'/('Spitfire_Body_v%03d.blend'%n)
 assert not b.data.filepath and path.stat().st_size<10**9
 b.ops.wm.open_mainfile(filepath=str(path))
 assert Path(b.data.filepath).resolve()==path.resolve()
 return b.data.objects['B1']
def clone(o,name):
 q=o.copy();q.data=o.data.copy();q.name=name;b.context.scene.collection.objects.link(q);return q
def rect(x1,x2,y1,y2,z1,z2):
 return box(x2-x1,y2-y1,z2-z1,(x1+x2)/2,(y1+y2)/2,z1)
def combine(obs):
 active(obs[0])
 for o in obs:o.select_set(True)
 O.join();return obs[0]
def keep(o):
 active(o);O.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.mesh.separate(type='LOOSE');O.mode_set(mode='OBJECT')
 pieces=sorted(b.context.selected_objects,key=lambda q:len(q.data.vertices),reverse=True)
 name=o.name
 print(name,len(pieces),[(len(q.data.vertices),tuple(round(x,2) for x in q.dimensions)) for q in pieces[:6]],flush=True)
 for q in pieces[1:]:b.data.objects.remove(q,do_unlink=True)
 pieces[0].name=name
 return pieces[0]
def axial(s,x1,x2):return sorted([s*x1,s*x2])
def envelope(s,y):
 stl=np.fromfile(P/'Exports/W_wheels/W1_tire.stl',dtype='3f4,(3,3)f4,u2',offset=84)['f1'].reshape(-1,3)
 xx=stl[:,2].astype(float)-7;rr=np.hypot(stl[:,0],stl[:,1])
 profile=[(38.2305+d+np.sign(d)*.301,float(max(rr[xx==d]))+.502) for d in np.unique(xx)]
 profile=[(30.0305,profile[0][1])]+profile
 verts=[];faces=[];n=128
 for x,r in sorted((s*x,r) for x,r in profile):
  ring=[(y-r,-4),(y+r,-4)]+[(y+r*cos(i*pi/n),20+r*sin(i*pi/n)) for i in range(n+1)]
  m=len(ring);k=len(verts)
  if k:
   for i in range(m):
    j=(i+1)%m;faces.append((k-m+i,k-m+j,k+j,k+i))
  verts.extend((x,a,h) for a,h in ring)
 faces.extend([tuple(reversed(range(m))),tuple(range(k,k+m))])
 me=b.data.meshes.new('sweep');me.from_pydata(verts,[],faces);me.update()
 o=b.data.objects.new('sweep',me);b.context.scene.collection.objects.link(o);return o
def keys(lo,hi):return combine([box(4+2*K,4+2*K,hi-lo,0,y,lo) for y in YKEY])
if __name__=='__main__':
 body=load_stage(2)
 old=json.loads((P/'Data/baseline_measurements.json').read_text())['wheels']
 radii=json.loads((P/'Validation/C2_sweeps.json').read_text())
 pads=[];slots=[];new=[];sweeps=[];boxes=[]
 for name,w in old.items():
  x,y0,z=w['center_xyz'];s=1 if x>0 else -1;y=-68.96 if y0<0 else 60.96
  new.append(envelope(s,y))
  sweeps.append(prism([(y0+r*cos(i*pi/180),z+r*sin(i*pi/180)) for i,r in enumerate(radii[name])],*axial(s,30.0305,49)))
  pads.append(prism([(y+13.5*cos(i*pi/64),20+13.5*sin(i*pi/64)) for i in range(128)],*axial(s,26,30.0305)))
  slots.append(slot(C,y,20,*axial(s,25.0305,31)))
  boxes.append(rect(*axial(s,29.65,52),y-20.5,y+20.5,-5,16))
 chassis=clone(body,'CH1')
 cut(chassis,rect(-55,55,-125,125,-5,15),'INTERSECT')
 cut(chassis,combine(boxes));cut(chassis,clone(combine(sweeps),'old'))
 cut(chassis,keys(11.9,16));chassis=keep(chassis)
 for tool,op in [(combine(new),'DIFFERENCE'),(sweeps[0],'DIFFERENCE'),(combine(pads),'UNION'),(combine(slots),'DIFFERENCE'),(rect(-55,55,-125,125,-5,15),'DIFFERENCE'),(keys(14,18.1),'DIFFERENCE')]:
  cut(body,tool,op);print(op,len(body.data.vertices),flush=True)
 body=keep(body);save('Body')
