# Test plate source: one of each arm + leg icing strip (8 parts) from GB Girl White x11.3mf. Original pose; the workflow turns them over.
import os, re, sys, zipfile
sys.path.insert(0, r"G:\Blender\blender-mcp\Projects\Workflows\3MF_Print_Optimize")
import numpy as np, tmf_common as tc
D = r"G:\Blender\blender-mcp\Projects\GingerbreadTrophy\STL\Girl\Seed"
SRC = os.path.join(D, "GB Girl White x11.3mf"); DST = os.path.join(D, "GB White Flip TEST x1.3mf")
z = zipfile.ZipFile(SRC); ms = z.read("Metadata/model_settings.config").decode("utf-8"); main = z.read("3D/3dmodel.model").decode("utf-8")
O = tc.objects_cfg(ms); W = tc.world_parts(z)
keep = [o for o in W if re.search(r"icing_(arm|leg)_._(front|back) 1$", O[o]["meta"].get("name", ""))]
assert len(keep) == 8, keep
first_plate = tc.plates(ms)[0][2]; assert all(o in first_plate for o in keep)
for i, o in enumerate(keep):
    V = np.vstack([p[1] for p in W[o]]); c = (V.min(0) + V.max(0)) / 2; tx, ty = 40 + 30 * (i % 4), 60 + 30 * (i // 4)
    m = re.search(r'<item objectid="%s"[^>]*?transform="([^"]+)"' % o, main); t = m.group(1).split()
    t[9] = "%.6f" % (float(t[9]) + tx - c[0]); t[10] = "%.6f" % (float(t[10]) + ty - c[1])
    main = main.replace(m.group(0), m.group(0).replace(m.group(1), " ".join(t)))
drop = [o for o in W if o not in keep]
for o in drop:
    main = re.sub(r'\s*<item objectid="%s"[^>]*/>' % o, "", main); main = re.sub(r'\s*<object id="%s"[^>]*>.*?</object>' % o, "", main, flags=re.S)
    ms = re.sub(r'\s*<object id="%s">.*?</object>' % o, "", ms, flags=re.S)
ms = re.sub(r"\s*<model_instance>.*?</model_instance>", lambda m: m.group(0) if re.search(r'"object_id" value="(\d+)"', m.group(0)).group(1) in keep else "", ms, flags=re.S)
pl = re.findall(r"\s*<plate>.*?</plate>", ms, flags=re.S)
for p in pl[1:]: ms = ms.replace(p, "")
ms = re.sub(r"\s*<assemble_item[^>]*object_id=\"(\d+)\"[^>]*/>", lambda m: m.group(0) if m.group(1) in keep else "", ms)
rep = {"Metadata/model_settings.config": ms.encode(), "3D/3dmodel.model": main.encode()}
with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist(): o.writestr(i.filename, rep.get(i.filename, z.read(i.filename)))
print("TEST SOURCE OK: %d parts -> %s" % (len(tc.world_parts(zipfile.ZipFile(DST))), DST))
