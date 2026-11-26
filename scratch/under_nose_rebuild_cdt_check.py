import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from collections import Counter
s=np.load(r'G:\Blender\blender-mcp\scratch\under_nose_rebuild.npz');vo,eo,fo,orig,_,_=delaunay_2d_cdt([Vector(p) for p in s['uv']],s['edges'].tolist(),[s['loop'].tolist()],1,1e-9)
print('CDT',len(vo),len(fo),'orig counts',dict(Counter(map(len,orig))))
print('unexpected',[(i,ids) for i,ids in enumerate(orig) if len(ids)!=1][:12])
