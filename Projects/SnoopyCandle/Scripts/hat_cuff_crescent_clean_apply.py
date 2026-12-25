# Swap crescent-cut hat/cuff (world seated coords, from hat_cuff_crescent*.py) into _SC_Rest / HatCuff. Keeps both transforms.
import bpy, bmesh, numpy as np
from pathlib import Path
W=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\hat_cuff_work"
path=Path(bpy.data.filepath); assert path.name=='SnoopyCandle_V4.blend'
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
bk=path.with_name('SnoopyCandle_V4_pre_cuff_crescent_clean.blend')
if not bk.exists(): bpy.ops.wm.save_as_mainfile(filepath=str(bk),copy=True)
hat=bpy.data.objects['_SC_Rest']; cuff=bpy.data.objects['HatCuff']
Mh=np.array(hat.matrix_world); d=np.array(cuff.matrix_world)[:3,3]-Mh[:3,3]
def put(o,V,F):
    M=np.array(o.matrix_world); L=(V-M[:3,3])@np.linalg.inv(M[:3,:3]).T
    me=bpy.data.meshes.new(o.name); me.from_pydata([tuple(x) for x in L],[],[tuple(x) for x in F]); me.update()
    old=o.data; o.data=me; assert o.data==me; bpy.data.meshes.remove(old)
    bm=bmesh.new(); bm.from_mesh(me); bad=sum(not e.is_manifold for e in bm.edges); vol=abs(bm.calc_volume())*o.matrix_world.to_scale()[0]**3; bm.free()
    return dict(v=len(me.vertices),bad=bad,vol=round(vol,1))
h=np.load(W+r"\cres3_hat.npz"); c=np.load(W+r"\cres3_cuff.npz")
r={'hat':put(hat,h['V'],h['F']),'cuff':put(cuff,c['V']+d,c['F'])}
p=bpy.data.objects.get('HatCuff_Smooth')
if p: me=p.data; bpy.data.objects.remove(p,do_unlink=True); bpy.data.meshes.remove(me)
cuff['split_from']='_SC_Rest chubbybeagle obj3 cuff, crescent clean (chord inner face only, 0.5deg, 3mm recess wall)'
bpy.ops.wm.save_mainfile(); print(r, 'cuff offset',d.round(2))
