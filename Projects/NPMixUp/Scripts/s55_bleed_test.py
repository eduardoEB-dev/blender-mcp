"""Small bleed test: one flat tile per colour, all settings (flush, grouping, tower) from a ready 3MF.
python -I s55_bleed_test.py <src.3mf> <dst.3mf> <height mm> <slot:name:x:y:size> ..."""
import sys, re, json, zipfile, uuid
src, dst, h = sys.argv[1:4]; h = float(h); T = [a.split(":") for a in sys.argv[4:]]
z = zipfile.ZipFile(src); U = lambda: str(uuid.uuid4())
NS = re.search(r"<model [^>]*>", z.read("3D/3dmodel.model").decode())[0]; X = '<?xml version="1.0" encoding="UTF-8"?>\n'
F = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
ob = top = items = ms = inst = ""
for i, (sl, nm, x, y, s) in enumerate(T):
    s = float(s) / 2; V = [(a, b, c) for c in (0, h) for a, b in ((-s, -s), (s, -s), (s, s), (-s, s))]; o = 1000 + i
    ob += f'<object id="{i+1}" p:UUID="{U()}" type="model"><mesh><vertices>' + "".join(f'<vertex x="{a}" y="{b}" z="{c}"/>' for a, b, c in V) + "</vertices><triangles>" + "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in F) + "</triangles></mesh></object>\n"
    top += f'<object id="{o}" p:UUID="{U()}" type="model"><components><component p:path="/3D/Objects/object_1.model" objectid="{i+1}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/></components></object>\n'
    items += f'<item objectid="{o}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0" printable="1"/>\n'
    ms += f'<object id="{o}"><metadata key="name" value="{nm}"/><metadata key="extruder" value="{sl}"/><metadata key="enable_support" value="0"/><part id="{i+1}" subtype="normal_part"><metadata key="name" value="{nm}"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="{sl}"/></part></object>\n'
    inst += f'<model_instance><metadata key="object_id" value="{o}"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="{1500+i}"/></model_instance>\n'
old = z.read("Metadata/model_settings.config").decode(); ph = re.search(r"<plate>.*?(?=<model_instance>)", old, re.S)[0]; ph = re.sub(r'(plater_name" value=")[^"]*', r"\g<1>bleed test", ph)
new = {"3D/3dmodel.model": X + NS + '<metadata name="Application">BambuStudio-02.09.02.62</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><metadata name="Title">bleed test</metadata><resources>' + top + f'</resources><build p:UUID="{U()}">' + items + "</build></model>",
       "3D/Objects/object_1.model": X + NS + '<metadata name="BambuStudio:3mfVersion">1</metadata><resources>' + ob + "</resources><build/></model>",
       "Metadata/model_settings.config": X + "<config>\n" + ms + ph + inst + "</plate></config>"}
o = zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED)
for n in z.namelist(): o.writestr(n, new.get(n) or z.read(n))
o.close(); print("wrote", dst)
