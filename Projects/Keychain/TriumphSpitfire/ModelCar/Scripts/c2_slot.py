import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from c1_coupon import *
def prism(points,lo,hi,axis=0):
 n=len(points)
 verts=[]
 for h in (lo,hi):
  for a,d in points:
   verts.append([(h,a,d),(d,h,a),(a,d,h)][axis])
 faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
 faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
 m=b.data.meshes.new('profile');m.from_pydata(verts,[],faces);m.update()
 o=b.data.objects.new('profile',m);b.context.collection.objects.link(o);return o
def slot(c,center,z,lo,hi,axis=0):
 r=2+c
 return prism([(center-r,-1),(center+r,-1)]+[(center+r*cos(i*pi/64),z-c+r*sin(i*pi/64)) for i in range(65)],lo,hi,axis)
if __name__=='__main__':
 start();log={}
 block=box(36,8,13)
 for i,g in enumerate([15,20,25]):
  c=g/100;x=(i-1)*12;w=4+2*c
  tool=slot(c,x,8,0,5.5)
  for v in tool.data.vertices:v.co=(v.co.y,1-v.co.x,v.co.z)
  tool.data.update()
  cut(block,tool);mark(block,str(g),x,0,13)
  tab=box(w-.3,4.7,2.9)
  name='K1_tab_'+str(g)
  log[name]=export(tab,name,'K1_slot',(w-.3,4.7,2.9));tab.location=(x,-10,0)
  verts=[v.co for v in block.data.vertices if abs(v.co.x-x)<3 and v.co.z<11]
  assert abs(max(v.z for v in verts)-10)<1e-4 and abs(max(v.y for v in verts)-1)<1e-4
  assert abs(max(v.x for v in verts)-min(v.x for v in verts)-w)<1e-4
  log[name].update(slot_width=w,depth=5,apex=10,tab_clearance=.1)
 spacer=box(3.8,4.7,3)
 log['spacer']=export(spacer,'K1_spacer','K1_slot',(3.8,4.7,3));spacer.location=(0,10,0)
 log['block']=export(block,'K1_block','K1_slot',(36,8,13))
 (P/'Validation/C2_K1.json').write_text(json.dumps(log,indent=2))
 save('K1')


