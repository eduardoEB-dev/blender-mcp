import importlib.util,json,os
from pathlib import Path
p=Path('Projects/Workflows/Reduce Num Of Vertices/reduce_verts.py');s=importlib.util.spec_from_file_location('rv_workflow',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
names=['PlushDog','PlushArmL','PlushArmR','PlushFeet','PlushTail','PlushNose','PlushTongue','PlushEarL','PlushEarR','EyeL_dome','EyeL_black','EyeR_dome','EyeR_black','_SC_Rest','_SC_Piece','HatCuff','PlushBiscuit1','PlushBiscuit2','PlushBiscuit3','PlushBiscuit4','GlueKey12','GlueKey13','GlueKey14','GlueKey15']
p=Path('Projects/SnoopyCandle/Blender/SnoopyCandle_V4.blend').resolve();counts=m.headless(str(p),dict(task='counts',objects=names));Path('Projects/SnoopyCandle/Scripts/chubbybeagle_print_work/reduction_checked/saved_file_counts.json').write_text(json.dumps(counts,indent=2));print('saved + checked from disk:',p,'size MB',round(p.stat().st_size/1e6,2));print(counts)
