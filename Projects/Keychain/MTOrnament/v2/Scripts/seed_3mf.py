"""One painted seed 3MF per piece (prints face up: back on the bed). Slot 1 = NeonCity (unpainted core), slot 2 = Gold.
python -I seed_3mf.py <Obj> <out.3mf>     reads Work/print_<Obj>.npz. Then NPMixUp s55_run.py (optimize + check + slice)."""
import sys, os, json, zipfile, uuid, numpy as np
W = r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Work"; U = lambda: str(uuid.uuid4())
HEX = {"NeonCity": "#1B3A8C", "Gold": "#F1B518", "White": "#F4F1E8", "Red": "#C8102E"}; CODE = [None, "4", "8", "0C", "1C", "2C", "3C"]
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
name, OUT = sys.argv[1:3]
q = np.load(os.path.join(W, f"print_{name}.npz")); V, T, M = q["V"], q["T"], q["M"]; nm = [str(s) for s in q["names"]]; FIL = nm                # slot order = material order, slot 1 = unpainted core
code = {k: ("" if nm[k] == FIL[0] else f' paint_color="{CODE[FIL.index(nm[k]) + 1]}"') for k in range(len(nm))}
cx, cz = [(V[:, k].min() + V[:, k].max()) / 2 for k in (0, 2)]; back = V[:, 1].max()
X = np.c_[V[:, 0] - cx, V[:, 2] - cz, back - V[:, 1]]          # x, y = up on the ornament, z = height from the bed
sub = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'
       f'  <object id="1" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n' + "".join(f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>\n' for x, y, z in X)
       + "    </vertices>\n    <triangles>\n" + "".join(f'     <triangle v1="{t[0]}" v2="{t[1]}" v3="{t[2]}"{code[m]}/>\n' for t, m in zip(T.tolist(), M.tolist()))
       + "    </triangles>\n   </mesh>\n  </object>\n </resources>\n</model>\n")
o = 1000; title = f"MTOrnament {name}"
main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n'
        f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{title}</metadata>\n <resources>\n'
        f'  <object id="{o}" p:UUID="{U()}" type="model">\n   <components>\n    <component p:path="/3D/Objects/object_1.model" objectid="1" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n'
        f' </resources>\n <build p:UUID="{U()}">\n  <item objectid="{o}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 128 128 0" printable="1"/>\n </build>\n</model>\n')
ms = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <object id="{o}">\n    <metadata key="name" value="{title}"/>\n    <metadata key="extruder" value="1"/>\n'
      f'    <part id="1" subtype="normal_part">\n      <metadata key="name" value="{name}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="1"/>\n    </part>\n  </object>\n'
      f'  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="{name}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
      f'    <model_instance>\n      <metadata key="object_id" value="{o}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{o + 500}"/>\n    </model_instance>\n  </plate>\n</config>\n')
col = [HEX[f] for f in FIL]; nf = len(col)
cfg = {"printer_settings_id": "seed", "nozzle_diameter": ["0.4"], "printable_area": ["0x0", "256x0", "256x256", "0x256"], "filament_colour": col,
       "filament_settings_id": ["Bambu PLA Basic"] * nf, "filament_colour_type": ["1"] * nf, "filament_multi_colour": col, "filament_type": ["PLA"] * nf,
       "different_settings_to_system": [""] * (nf + 2)}
rel = lambda t: f'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
F = {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
     "_rels/.rels": rel("/3D/3dmodel.model"), "3D/_rels/3dmodel.model.rels": rel("/3D/Objects/object_1.model"), "3D/3dmodel.model": main,
     "3D/Objects/object_1.model": sub, "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(cfg, indent=4)}
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for k, v in F.items(): z.writestr(k, v)
print(f"@@ seed {OUT}: {len(T)} tris, {np.round(X.max(0) - X.min(0), 2)} mm (x, y, height), slots " + ", ".join(f"{i + 1} {f}" for i, f in enumerate(FIL)))
