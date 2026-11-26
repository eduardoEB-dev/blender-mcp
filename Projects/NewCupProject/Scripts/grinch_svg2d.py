import re, sys, numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import make_valid
SRC = r"G:/gimp-mcp/Projects/SVG/SVGs Drafts/Grinch_v1"
def bez(p0,p1,p2,p3,n=8):
    t=np.linspace(0,1,n+1)[1:,None]
    return ((1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t**2*p2+t**3*p3)
def load(name):
    return load_file(f"{SRC}/Grinch_{name}.svg")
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
L={n:load(n) for n in ("Black","Green","Red","White")}
if __name__=="__main__":
    for n,g in L.items(): print(n, round(g.area), g.geom_type, len(getattr(g,'geoms',[g])), g.bounds)
    ns=list(L)
    for a in range(4):
        for b in range(a+1,4): print("overlap",ns[a],ns[b],round(L[ns[a]].intersection(L[ns[b]]).area))
    allu=unary_union(list(L.values()))
    sil=unary_union([Polygon(p.exterior) for p in getattr(allu,'geoms',[allu])])
    print("union",round(allu.area),"silhouette",round(sil.area),"gaps",round(sil.difference(allu).area))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from shapely.plotting import plot_polygon
    fig,ax=plt.subplots(1,2,figsize=(20,9))
    col={"White":"#ddd","Red":"#D2232A","Green":"#9FB836","Black":"#111"}
    for n in ("White","Red","Green","Black"): plot_polygon(L[n],ax=ax[0],add_points=False,facecolor=col[n],edgecolor='none')
    plot_polygon(sil.difference(allu),ax=ax[1],add_points=False,facecolor='m',edgecolor='m')
    for a in ax: a.set_aspect('equal'); a.invert_yaxis()
    plt.savefig(sys.argv[1],dpi=80,bbox_inches='tight')
