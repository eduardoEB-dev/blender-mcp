from pathlib import Path
import json
import numpy as np
from scipy.optimize import brentq
from shapely.geometry import Polygon
root=Path(__file__).resolve().parents[1]
d=np.load(root/'scratch/source_patches.npz')
p=Polygon(d['ev'][d['eprofiles'][0],:2])
s=d['hv'][d['hprofiles'][0],:2]
def gap(scale):
    socket=Polygon(s*scale)
    assert socket.contains(p)
    return socket.boundary.distance(p.boundary)
out={}
for tag,target in zip('ABC',[.179,.230,.280]):
    factor=1 if tag=='A' else brentq(lambda x:gap(x)-target,1,1.15,xtol=1e-13)
    out[tag]=dict(factor=factor,actual=gap(factor),target=target)
(root/'logs/scales.json').write_text(json.dumps(out,indent=2))
print(out)

