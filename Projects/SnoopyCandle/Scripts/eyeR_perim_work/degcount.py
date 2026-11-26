import bpy,bmesh
from mathutils import Vector
o=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRFit']; C0=Vector((479.07,-53.40,245.14))
bm=bmesh.new(); bm.from_mesh(o.data)
for R in (24,28): print('degenerate area<1e-7 within %d mm: %d'%(R,sum(1 for f in bm.faces if (f.calc_center_median()-C0).length<R and f.calc_area()<1e-7)))
s=bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRSealed']; b2=bmesh.new(); b2.from_mesh(s.data); print('sealed within 28:',sum(1 for f in b2.faces if (s.matrix_world@f.calc_center_median()-C0).length<28 and f.calc_area()<1e-7))
