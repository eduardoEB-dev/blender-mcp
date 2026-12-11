# v8: original casing, only smooth the lip->body transition (inner step). Lip crest height unchanged.
import sys,json,math
sys.argv=["x","G:/Blender/blender-mcp/Projects/Workflows/SVG Sanitizer Holder/casing_template.stl"]
exec(open("sec.py").read().split("for y in")[0])
from shapely.geometry import box, LineString as L, Point
def cav(y):
    c=box(-22.9,-12.9,22.9,12.9).difference(section(1,y)); return max(getattr(c,'geoms',[c]),key=lambda p:p.area)
N=720
def ring(p):
    pts=[]
    for i in range(N):
        t=2*math.pi*i/N; r=L([(0,0),(60*math.cos(t),60*math.sin(t))]).intersection(p.exterior)
        q=min(getattr(r,'geoms',[r]),key=lambda q:q.distance(Point(0,0))); pts.append((q.x,q.y))
    return pts
Lp=ring(cav(-22)); Bd=ring(cav(-17))
YE=-18.3; out={}
for lab,b in [("R2",2.0),("R3.5",3.5)]:
    Y0=-20.5-b; st=[]
    ys=[Y0-0.3]+[Y0+(YE-Y0)*i/30 for i in range(31)]+[-17.5]
    for y in ys:
        f=0 if y<=Y0 else 1 if y>=YE else 0.5*(1-math.cos(math.pi*(y-Y0)/(YE-Y0)))
        rr=[]
        for (lx,lz),(bx,bz) in zip(Lp,Bd):
            x,z=lx+(bx-lx)*f,lz+(bz-lz)*f; r=math.hypot(x,z); k=(r-0.05)/r; rr.append((x*k,z*k))
        st.append((y,rr))
    out[lab]=st
json.dump(out,open("cutters8.json","w")); print("ok")
