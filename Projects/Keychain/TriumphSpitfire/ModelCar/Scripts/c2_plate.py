import shapely as sh,json,pathlib
from shapely.geometry.polygon import orient
P=pathlib.Path(__file__).resolve().parents[1]
poly=max(sh.get_parts(sh.polygonize([sh.LineString(e) for e in json.load(open(P/'Validation/C2_contact.json'))])),key=lambda p:p.area)
p=sh.Polygon(poly.exterior).buffer(-1).simplify(.06)
p=sh.union(p,sh.box(-6,-96,6,94))
for y in (-68.96,60.96):
 for s in (-1,1):
  a,b=sorted([s*29.65,s*52]);p=p.difference(sh.box(a,y-20.5,b,y+20.5))
p=max(sh.get_parts(p),key=lambda q:q.area)
print(p.geom_type,p.bounds)
(P/'Validation/C2_plate.json').write_text(json.dumps(list(orient(p).exterior.coords)[:-1]))

