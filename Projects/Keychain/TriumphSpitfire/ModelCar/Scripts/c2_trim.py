import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from c2_doors import *
def toolspec(n,g):
 axis,d,u,z,w,h,low,high=bounds[n]
 lo,hi=sorted((d*(low-1),d*(high+4)))
 w-=g;h-=g
 if n.startswith('head'):
  return prism([(z+h*cos(i*pi/96),u+w*sin(i*pi/96)) for i in range(192)],lo,hi,1)
 if axis==1:return rect(u-w,u+w,lo,hi,z-h,z+h)
 return rect(lo,hi,u-w,u+w,z-h,z+h)
def bumper(i,g):
 if i==0:
  q=rect(-48,48,-123,-109,29.35+g,34.7-g)
  for s in [-1,1]:
   cut(q,rect(*axial(s,15.5+g,25.6-g),-123,-114.8,16,30),'UNION')
  return q
 return rect(-48,48,111,123,28.6+g,34.25-g)
def bore(x,z,y):
 return prism([(z+1.05*cos(i*pi/24),x+1.05*sin(i*pi/24)) for i in range(48)],y-3,y+3,1)
def build(stage):
 body=load_stage(stage);out=[];tools=[];pins=[]
 for i,n in enumerate(['T1_front_bumper','T2_rear_bumper']):
  q=clone(body,n);cut(q,bumper(i,.15),'INTERSECT')
  for s in [-1,1]:
   t=bore(19*s,31.9,-109) if i==0 else bore(16*s,31.4,111)
   pins.append(clone(t,'pin'));cut(q,t)
  out.append(keep(q));tools.append(bumper(i,0))
 for n in bounds:
  if not n.startswith(('amber','head','marker','tail')):continue
  q=clone(body,n);cut(q,toolspec(n,.15),'INTERSECT');out.append(keep(q));tools.append(toolspec(n,0))
 cut(body,combine(tools));cut(body,combine(pins));body=keep(body)
 for o in out+[body]:
  bm=bmesh.new();bm.from_mesh(o.data)
  tiny=[e for e in bm.edges if e.calc_length()<.000025]
  if tiny:bmesh.ops.remove_doubles(bm,verts=list({v for e in tiny for v in e.verts}),dist=.000026)
  print(o.name,len(tiny),sum(not e.is_contiguous for e in bm.edges),sum(f.calc_area()<1e-10 for f in bm.faces),flush=True)
  assert all(e.is_contiguous for e in bm.edges) and not o.modifiers
  bm.to_mesh(o.data);bm.free()
 save('Body')
bounds=json.loads((P/'Validation/C2_bounds.json').read_text())
if __name__=='__main__':build(int(sys.argv[-1]))
