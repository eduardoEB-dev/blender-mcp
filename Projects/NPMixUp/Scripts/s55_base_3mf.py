"""Seed 3MF: 55 % bases (STL/Size55/Base/NPMixUp55_Base.stl), 14 on ONE X2D plate (2 columns x 6 + a turned column of 2, 10 mm apart).
python -I s55_base_3mf.py <out_seed.3mf>  (then convert_printer --printer X2D)"""
import sys, os, struct, zipfile, json, uuid
import numpy as np
D = r"G:\Blender\blender-mcp\Projects\NPMixUp\STL\Size55\Base"
PL = [14]
NAMES = [f"{k + 1}" for k in range(sum(PL))]; WH = [(p, q) for p, n in enumerate(PL) for q in range(n)]
W, H, GAP = 82.9, 28.05, 10.0; POS = [(c * (W + GAP), r * (H + GAP), 0) for r in range(6) for c in range(2)] + [(1.5 * W + 1.5 * GAP + H / 2 + GAP / 2, W / 2 - H / 2 + r * (W + GAP), 1) for r in range(2)]
FIL = ["#1B2A5E"]            # navy
def stl(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3)
    v, idx = np.unique(a.round(5), axis=0, return_inverse=True)
    return v, idx.reshape(-1, 3)

U = lambda: str(uuid.uuid4())
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
shared = [stl(os.path.join(D, "NPMixUp55_Base.stl"))]
sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']
res, items, mcfg, plates = [], [], [], {}
mid = 0
for k, name in enumerate(NAMES):
    parts = shared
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
    pl, i = WH[k]; x, y, turn = POS[i]; rot = "0 1 0 -1 0 0" if turn else "1 0 0 0 1 0"
    items.append(f'  <item objectid="{oid}" p:UUID="{U()}" transform="{rot} 0 0 1 {60 + x + pl * 300:.3f} {30 + y:.3f} 0" printable="1"/>\n')
    pxml = "".join(f'    <part id="{cid}" subtype="normal_part">\n      <metadata key="name" value="{pn}"/>\n'
                   f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{n}"/>\n    </part>\n'
                   for n, (cid, pn) in enumerate(zip(comps, ["Base"]), 1))
    mcfg.append(f'  <object id="{oid}">\n    <metadata key="name" value="Base {name}"/>\n    <metadata key="extruder" value="1"/>\n{pxml}  </object>\n')
    plates.setdefault(pl, []).append(oid)
sub.append(" </resources>\n</model>\n")
main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
        f' <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        f' <metadata name="Title">NPMixUp 55 Bases</metadata>\n <resources>\n{"".join(res)} </resources>\n <build p:UUID="{U()}">\n{"".join(items)} </build>\n</model>\n')
pxml = ""
for pl, oids in plates.items():
    pxml += (f'  <plate>\n    <metadata key="plater_id" value="{pl + 1}"/>\n    <metadata key="plater_name" value="Bases {pl + 1}"/>\n'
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
