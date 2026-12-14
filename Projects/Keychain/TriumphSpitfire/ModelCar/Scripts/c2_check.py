from pathlib import Path
import sys,contextlib,io
sys.path.insert(0,str(Path(__file__).parent))
from c2_wells import *
for folder in ['blender-core','blender-asset-qa']:
 sys.path.insert(0,str(P.parents[3]/'.claude/skills-off'/folder/'scripts'))
import qa_check,self_intersect
args=sys.argv[sys.argv.index('--')+1:]
body=load_stage(int(args[0]))
for name in args[1:]:
 row={}
 if ':' not in name:
  row['qa']=qa_check.run([name],profile='print',max_tris=3000000,uv=False)
  print(name,row['qa']['errors'],flush=True)
 with contextlib.redirect_stdout(io.StringIO()):
  row['check']=self_intersect.run([name.split(':')[0]],against=name.split(':')[1] if ':' in name else None,max_list=4,tol=1e-6)
 print(name,row['check']['pass'],flush=True)
 (P/'Validation'/('C2_check_'+name.replace(':','_')+'.json')).write_text(json.dumps(row,indent=2,default=str))
