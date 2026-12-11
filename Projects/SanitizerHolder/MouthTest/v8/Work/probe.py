import sys; sys.argv=["x","G:/Blender/blender-mcp/Projects/Workflows/SVG Sanitizer Holder/casing_template.stl"]
exec(open("sec.py").read().split("for y in")[0])
from shapely.geometry import box
for y in [-25.3,-24,-23,-22,-21.5,-21.2,-21,-20.8,-20.5,-20,-19,-17,-12]:
    g=section(1,y); cav=box(-22.9,-12.9,22.9,12.9).difference(g); c=max(getattr(cav,'geoms',[cav]),key=lambda p:p.area)
    print(y,round(c.area,1),[round(v,2) for v in c.bounds])
