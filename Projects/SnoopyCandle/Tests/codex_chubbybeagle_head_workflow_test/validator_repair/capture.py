import json, sys
sys.path.insert(0, "C:/Users/eduar/.agents/skills/blender-asset-qa/scripts")
import self_intersect as si
import numpy as np
original = si.classify
def capture(a,b,sa,sb,tol):
    try:
        return original(a,b,sa,sb,tol)
    except IndexError:
        print("TRIGGER",json.dumps(dict(a=a.tolist(),b=b.tolist(),sa=sa.tolist(),sb=sb.tolist(),tol=tol,
              separation=float(min(np.linalg.norm(b[i]-b[j]) for i,j in ((0,1),(1,2),(0,2)))),
              raw_areas=[float(np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))/2) for t in (a,b)])),flush=True)
        raise
si.classify=capture
si.main()
