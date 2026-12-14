"""Blender 5.1 headless, same C2_SLOT and C2_KEY parameters used by body."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from c2_slot import *
C=float(os.getenv('C2_SLOT','.20'))
K=float(os.getenv('C2_KEY','.20'))
YKEY=(-90,-35,88)
if __name__=='__main__':
 start()
 for folder in ['blender-core','blender-asset-qa']:
  sys.path.insert(0,str(P.parents[3]/'.claude/skills-off'/folder/'scripts'))
 import qa_check,self_intersect
 log={}
 for typ,qty,folder,dims in [('filler',6,'B1_body',(4.7,3.7+2*C,2.9)),('key',3,'CH1_chassis',(4,4,6)),('steering_pin',1,'IN_interior',(1.75,1.75,5.6)),('roof_pin',2,'IN_interior',(1.75,1.75,5.6)),('cowl_pin',2,'B1_body',(1.75,1.75,5.6))]:
  for i in range(qty):
   o=box(*dims) if 'pin' not in typ else turn([(0,0),(.875,0),(.875,5.6),(0,5.6)],48)
   n=typ+'_'+str(i+1)
   row=log[n]=export(o,n,folder,dims)
   row['qa']=qa_check.run([n],profile='print')
   row['self']=self_intersect.run([n])
   assert row['qa']['pass'] and row['self']['pass']
   b.data.objects.remove(o,do_unlink=True)
 (P/'Validation/C2_fasteners.json').write_text(json.dumps(log,indent=2,default=str))

