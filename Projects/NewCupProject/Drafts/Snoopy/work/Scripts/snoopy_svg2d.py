import re, sys, numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import make_valid
SVG = r"G:/gimp-mcp/Projects/SVG/SVGs Drafts/Snoopy"
ART = f"{SVG}/Snoopy_v1/Snoopy"                                   # <ART>_<Color>.svg
TEXT = f"{SVG}/MerryChristmas/MerryChristmas_v1/MerryChristmas"  # <TEXT>_<Color>.svg
ART_COLORS = ("Black", "Green", "Red", "White", "Yellow")
TEXT_COLORS = ("Red", "White")
def bez(p0,p1,p2,p3,n=8):
    t=np.linspace(0,1,n+1)[1:,None]
    return ((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t**2*p2+t**3*p3)
def load_file(path):
    txt=open(path).read()
    rings=[]
    for d in re.findall(r'\sd="([^"]+)"',txt):
        toks=re.findall(r'[MCZ]|-?[\d.]+(?:e-?\d+)?',d)
        i=0; cur=None; ring=[]
        while i<len(toks):
            c=toks[i]; i+=1
            if c=='M':
                if len(ring)>2: rings.append(np.array(ring))
                cur=np.array([float(toks[i]),float(toks[i+1])]); i+=2; ring=[cur]
            elif c=='C':
                while i<len(toks) and toks[i] not in 'MCZ':
                    p=[np.array([float(toks[i+2*k]),float(toks[i+2*k+1])]) for k in range(3)]; i+=6
                    ring.extend(bez(cur,*p)); cur=p[2]
            elif c=='Z':
                if len(ring)>2: rings.append(np.array(ring))
                ring=[]
        if len(ring)>2: rings.append(np.array(ring))
    # evenodd: xor all rings
    g=None
    for r in rings:
        p=make_valid(Polygon(r))
        g=p if g is None else g.symmetric_difference(p)
    return g.buffer(0)
def load_set(prefix, names): return {n: load_file(f"{prefix}_{n}.svg") for n in names}
L = load_set(ART, ART_COLORS)
T = load_set(TEXT, TEXT_COLORS)
if __name__=="__main__":
    for s in (L, T):
        for n,g in s.items(): print(n, round(g.area), g.geom_type, len(getattr(g,'geoms',[g])), g.bounds)
        ns=list(s)
        for a in range(len(ns)):
            for b in range(a+1,len(ns)): print("overlap",ns[a],ns[b],round(s[ns[a]].intersection(s[ns[b]]).area))
