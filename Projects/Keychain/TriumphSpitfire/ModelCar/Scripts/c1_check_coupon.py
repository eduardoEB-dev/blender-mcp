from pathlib import Path
import sys,bpy,contextlib,io,json
P=Path(__file__).resolve().parents[1]
for folder in ['blender-core','blender-asset-qa']:
 sys.path.insert(0,str(P.parents[3]/'.claude/skills-off'/folder/'scripts'))
import self_intersect,qa_check
assert not bpy.data.filepath
bpy.ops.wm.read_factory_settings(use_empty=True)
log={}
for file in sorted((P/'Exports/K0_coupon').glob('*.stl')):
 bpy.ops.wm.stl_import(filepath=str(file))
 o=bpy.context.object
 with contextlib.redirect_stdout(io.StringIO()):
  qa=qa_check.run([o.name],profile='print')
  check=self_intersect.run([o.name],max_list=1)
 log[file.stem]=dict(qa=qa,mesh=check)
 print(file.stem,qa['errors'],check['pass'],flush=True)
(P/'Validation/C1_coupon_QA.json').write_text(json.dumps(log,indent=2,default=str))
