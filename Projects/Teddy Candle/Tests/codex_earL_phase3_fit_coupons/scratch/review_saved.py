import json,sys
from pathlib import Path
import bpy
import numpy as np
root=Path(__file__).resolve().parents[1]
data=np.load(root/'scratch/coupons.npz')
bpy.ops.wm.open_mainfile(filepath=str(root/'scratch/coupon_source.blend'),load_ui=False)
assert bpy.app.version[:3]==(5,1,2)
assert abs(bpy.context.scene.unit_settings.scale_length-.001)<1e-8
sys.dont_write_bytecode=True
sys.path.insert(0,r'C:/Users/eduar/.agents/skills/blender-asset-qa/scripts')
import qa_check,review_shots
reports={}
for tag in 'ABC':
    for role in ('Plug','Socket'):
        name=tag+'_'+role
        obj=bpy.data.objects[name]
        v=np.empty(len(obj.data.vertices)*3,np.float32)
        obj.data.vertices.foreach_get('co',v)
        obj.data.calc_loop_triangles()
        f=np.empty(len(obj.data.loop_triangles)*3,np.int32)
        obj.data.loop_triangles.foreach_get('vertices',f)
        assert np.array_equal(v.reshape(-1,3),data[name+'_v'])
        assert np.array_equal(f.reshape(-1,3),data[name+'_f'])
        assert np.array_equal(obj.location,data[name+'_offset'])
        reports[name]=qa_check.run(objects=[name],profile='print')
(root/'logs/asset_qa_individual.json').write_text(json.dumps(reports,default=str,indent=2))
assert all(r['pass'] for r in reports.values())
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'out/EarL_PETG_Coupons.blend'))
review_shots.run(objects=['A_Plug','A_Socket'],out=str(root/'scratch/review_wire.png'),mode='wire',res=380)

