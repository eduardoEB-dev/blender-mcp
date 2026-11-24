import re, numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely.validation import make_valid
def load(p):
    """evenodd paths (M/L/Z) -> list of shapely geoms in svg mm coords (y down)"""
    s=open(p).read(); out=[]
    for d in re.findall(r'<path[^>]*\bd="([^"]+)"',s):
        cmds=set(re.findall(r'[A-Za-z]',d)); assert cmds<=set('MLZz'),cmds
        rings=[np.array(re.findall(r'-?\d+\.?\d*',r),float).reshape(-1,2) for r in re.split(r'M',d) if r.strip()]
        g=None
        for r in rings:
            q=make_valid(Polygon(r)); g=q if g is None else g.symmetric_difference(q)
        out.append(g)
    return out
