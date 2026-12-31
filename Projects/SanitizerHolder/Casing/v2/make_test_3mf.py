"""Casing-only test 3MF (top plate down, no supports, white PLA) for every printer. Run: python -I make_test_3mf.py   (never overwrites)"""
import json, os, subprocess, sys, tempfile, uuid, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); W = r"G:\Blender\blender-mcp\Projects\Workflows"
PRINTERS = ["X2D", "A1mini", "A1", "P1S", "P2S"]; NAME = "Casing v2 Test"; HEXC = "#FFFFFF"
b = open(os.path.join(HERE, "casing_v2.stl"), "rb").read(); n = int.from_bytes(b[80:84], "little")
P = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))["v"].reshape(-1, 3)
V, T = np.unique(P, axis=0, return_inverse=True); T = T.reshape(-1, 3); V = V.astype(float) * [1, -1, -1] + [0, 0, 13.0]   # turn over: top plate on the bed
U = lambda: str(uuid.uuid4())
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
H = f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n'
sub = (H + ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n' + f'  <object id="1" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n'
       + "".join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>\n' for x, y, z in V) + "    </vertices>\n    <triangles>\n"
       + "".join(f'     <triangle v1="{i}" v2="{j}" v3="{k}"/>\n' for i, j, k in T) + "    </triangles>\n   </mesh>\n  </object>\n </resources>\n</model>\n")
main = (H + f' <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{NAME}</metadata>\n <resources>\n'
        f'  <object id="2" p:UUID="{U()}" type="model">\n   <components>\n    <component p:path="/3D/Objects/object_1.model" objectid="1" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n'
        f' </resources>\n <build p:UUID="{U()}">\n  <item objectid="2" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 128 128 0" printable="1"/>\n </build>\n</model>\n')
ms = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <object id="2">\n    <metadata key="name" value="{NAME}"/>\n    <metadata key="extruder" value="1"/>\n    <metadata face_count="{len(T)}"/>\n'
      f'    <part id="1" subtype="normal_part">\n      <metadata key="name" value="Casing v2"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="1"/>\n'
      f'      <mesh_stat face_count="{len(T)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n  </object>\n'
      f'  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="{NAME}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
      '    <model_instance>\n      <metadata key="object_id" value="2"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="102"/>\n    </model_instance>\n  </plate>\n</config>\n')
cfg = {"printer_settings_id": "seed", "nozzle_diameter": ["0.4"], "printable_area": ["0x0", "256x0", "256x256", "0x256"], "filament_colour": [HEXC], "filament_settings_id": ["Bambu PLA Basic"],
       "filament_colour_type": ["1"], "filament_multi_colour": [HEXC], "filament_type": ["PLA"], "different_settings_to_system": [""] * 3}
RT = 'xmlns="http://schemas.openxmlformats.org/package/2006/relationships"'; TY = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"; X = '<?xml version="1.0" encoding="UTF-8"?>\n'
files = {"[Content_Types].xml": X + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
         "_rels/.rels": X + f'<Relationships {RT}>\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="{TY}"/>\n</Relationships>\n',
         "3D/_rels/3dmodel.model.rels": X + f'<Relationships {RT}>\n <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="{TY}"/>\n</Relationships>\n',
         "3D/3dmodel.model": main, "3D/Objects/object_1.model": sub, "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(cfg, indent=4)}
bad = 0
with tempfile.TemporaryDirectory() as d:
    seed = os.path.join(d, "seed.3mf")
    with zipfile.ZipFile(seed, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items(): z.writestr(k, v)
    for p in PRINTERS:
        out = os.path.join(HERE, "Test 3MF", f"{NAME} {p}.3mf"); os.makedirs(os.path.dirname(out), exist_ok=True)
        if os.path.exists(out): print("SKIP exists", out); continue
        print("=====", p)
        raw = os.path.join(d, p + ".3mf")
        r = subprocess.run([sys.executable, "-I", "-B", os.path.join(W, "3MF_Print_Optimize", "convert_printer.py"), seed, raw, "--printer", p, "--nozzle", "0.4"], capture_output=True, text=True)
        if r.returncode: sys.exit(r.stdout + r.stderr)
        with zipfile.ZipFile(raw) as zi, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zo:
            for it in zi.infolist():
                b = zi.read(it.filename)
                if it.filename == "Metadata/project_settings.config":      # user rules: Supertack plate always; X2D aux fan off
                    c = json.loads(b); c["curr_bed_type"] = "Supertack Plate"
                    for k in () if p != "X2D" else ("first_x_layer_fan_speed", "first_x_layer_optional_fan_speed", "additional_cooling_fan_speed", "optional_cooling_fan_speed"):
                        if k in c: c[k] = ["0"] * len(c[k])
                    b = json.dumps(c, indent=4).encode()
                zo.writestr(it, b)
        for cmd in ([os.path.join(W, "SVG Can Opener", "validate_3mf.py"), out], [os.path.join(W, "3MF_Print_Optimize", "slice_check.py"), out], [os.path.join(W, "3MF_Print_Optimize", "check_3mf.py"), out]):
            r = subprocess.run([sys.executable, "-I", "-B"] + cmd, capture_output=True, text=True); bad += r.returncode != 0
            print(f"[{os.path.basename(cmd[0])}] exit {r.returncode}"); print("\n".join("  " + l for l in (r.stdout + r.stderr).splitlines() if any(k in l for k in ("FAIL", "WARN", "RESULT", "slices", "defect", "Error", "support"))))
sys.exit(bool(bad))
