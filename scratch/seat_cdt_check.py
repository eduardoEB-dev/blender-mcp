import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
s=np.load(r'G:\Blender\blender-mcp\scratch\seat_clean_patch.npz');nb=int(s['boundary']);pts=s['pts'];vo,eo,fo,orig,_,_=delaunay_2d_cdt([Vector(p) for p in pts],[(i,(i+1)%nb) for i in range(nb)],[list(range(nb))],1,1e-7)
from collections import Counter
print('orig counts',dict(Counter(len(v) for v in orig)),'points',len(pts),len(vo))
print('unexpected',[(i,list(vo[i]),ids) for i,ids in enumerate(orig) if len(ids)!=1][:12])
