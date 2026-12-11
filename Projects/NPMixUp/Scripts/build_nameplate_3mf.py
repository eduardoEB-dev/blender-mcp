"""Seed 3MF: one object per name (parts plate/frame/text -> filament 1/2/3), 7 names per plate.
python -I build_nameplate_3mf.py <out_seed.3mf> [names...]  (then convert_printer --printer A1mini)"""
import sys, os, struct, zipfile, json, uuid
import numpy as np
D = r"G:\Blender\blender-mcp\Projects\NPMixUp\STL\NamePlates"
NAMES = sys.argv[2:] or ["Mini Toddler", "Lily", "Hannah", "Olivia", "Kasie", "Sofia", "Ella", "Faithlyn", "Heaven",
                         "Arielle", "Phoebe", "Blythe", "Rebeca", "Samson", "Rainey"]
PER = int(os.environ.get("PER", 6)); COLS = int(os.environ.get("COLS", 1)); H = 18.6; GAP = 10.0   # A1mini: 6 per plate, 1 column; X2D: PER=15 COLS=2
FIL = ["#F7E6DE", "#E4BD68", "#1B2A5E"]  # beige, gold, navy (user 2026-12-09; was cream, yellow, green)

def stl(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3)
    v, idx = np.unique(a.round(5), axis=0, return_inverse=True)
    return v, idx.reshape(-1, 3)

U = lambda: str(uuid.uuid4())
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
shared = [stl(os.path.join(D, "NamePlate_Plate.stl")), stl(os.path.join(D, "NamePlate_Frame.stl"))]
sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']
res, items, mcfg, plates = [], [], [], {}
mid = 0
for k, name in enumerate(NAMES):
    parts = shared + [stl(os.path.join(D, f"NamePlate_Text_{name.replace(' ', '')}.stl"))]
    comps = []
    for (v, t) in parts:
        mid += 1
        sub.append(f'  <object id="{mid}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n')
        sub.append("".join(f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>\n' for x, y, z in v))
        sub.append("    </vertices>\n    <triangles>\n")
        sub.append("".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in t))
        sub.append("    </triangles>\n   </mesh>\n  </object>\n")
        comps.append(mid)
    oid = 1000 + k
    res.append(f'  <object id="{oid}" p:UUID="{U()}" type="model">\n   <components>\n' + "".join(
        f'    <component p:path="/3D/Objects/object_1.model" objectid="{c}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for c in comps)
        + '   </components>\n  </object>\n')
    pl = k // PER; row = k % PER // COLS; cx = k % PER % COLS * (96.0 + GAP)
    items.append(f'  <item objectid="{oid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {60 + cx + pl * 300} {20 + row * (H + GAP)} 0" printable="1"/>\n')
    pxml = "".join(f'    <part id="{cid}" subtype="normal_part">\n      <metadata key="name" value="{pn}"/>\n'
                   f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{n}"/>\n    </part>\n'
                   for n, (cid, pn) in enumerate(zip(comps, ["Plate", "Frame", "Text"]), 1))
    mcfg.append(f'  <object id="{oid}">\n    <metadata key="name" value="NamePlate {name}"/>\n    <metadata key="extruder" value="1"/>\n{pxml}  </object>\n')
    plates.setdefault(pl, []).append(oid)
sub.append(" </resources>\n</model>\n")
main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
        f' <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        f' <metadata name="Title">NPMixUp NamePlates</metadata>\n <resources>\n{"".join(res)} </resources>\n <build p:UUID="{U()}">\n{"".join(items)} </build>\n</model>\n')
pxml = ""
for pl, oids in plates.items():
    pxml += (f'  <plate>\n    <metadata key="plater_id" value="{pl + 1}"/>\n    <metadata key="plater_name" value="Name Plates {pl + 1}"/>\n'
             f'    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n' + "".join(
                 f'    <model_instance>\n      <metadata key="object_id" value="{o}"/>\n      <metadata key="instance_id" value="0"/>\n'
                 f'      <metadata key="identify_id" value="{o + 500}"/>\n    </model_instance>\n' for o in oids) + '  </plate>\n')
ms = f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{"".join(mcfg)}{pxml}</config>\n'
nf = len(FIL)
cfg = {"printer_settings_id": "seed", "nozzle_diameter": ["0.4"], "printable_area": ["0x0", "256x0", "256x256", "0x256"],
       "filament_colour": FIL, "filament_settings_id": ["Bambu PLA Basic"] * nf, "filament_colour_type": ["1"] * nf,
       "filament_multi_colour": FIL, "filament_type": ["PLA"] * nf, "different_settings_to_system": [""] * (nf + 2)}
files = {
    "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        ' <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
    "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n',
    "3D/_rels/3dmodel.model.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n',
    "3D/3dmodel.model": main, "3D/Objects/object_1.model": "".join(sub),
    "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(cfg, indent=4)}
with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as z:
    for k, v in files.items(): z.writestr(k, v)
print("seed", sys.argv[1], len(NAMES), "names,", len(plates), "plates")
