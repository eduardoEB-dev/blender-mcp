import sys, os, json, zipfile, uuid, struct, subprocess, numpy as np
stldir, out = sys.argv[1], sys.argv[2]
WF = r"G:\Blender\blender-mcp\Projects\Workflows"
CONVERT = os.path.join(WF, "3MF_Print_Optimize", "convert_printer.py"); VALIDATE = os.path.join(WF, "SVG Can Opener", "validate_3mf.py")
names = ["Providence Casing Smooth R2", "Providence Casing Smooth R3.5"]
def stl(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3).astype(float)
    v, t = np.unique(a.round(5), axis=0, return_inverse=True); return v, t.reshape(-1, 3)
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
U = lambda: str(uuid.uuid4())
sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']
res = items = mcfg = inst = ""
pos = [(55, 90), (125, 90)]
for i, nm in enumerate(names, 1):
    v, t = stl(os.path.join(stldir, nm + ".stl"))
    lo, hi = v.min(0), v.max(0); v = v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]
    sub.append(f'  <object id="{i}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n')
    sub.append("".join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>\n' for x, y, z in v))
    sub.append("    </vertices>\n    <triangles>\n")
    sub.append("".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in t))
    sub.append("    </triangles>\n   </mesh>\n  </object>\n")
    oid = len(names) + i
    res += (f'  <object id="{oid}" p:UUID="{U()}" type="model">\n   <components>\n    <component p:path="/3D/Objects/object_1.model" objectid="{i}" '
            f'p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n')
    items += f'  <item objectid="{oid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {pos[i-1][0]} {pos[i-1][1]} 0" printable="1"/>\n'
    mcfg += (f'  <object id="{oid}">\n    <metadata key="name" value="{nm}"/>\n    <metadata key="extruder" value="1"/>\n    <metadata face_count="{len(t)}"/>\n'
             f'    <part id="1" subtype="normal_part">\n      <metadata key="name" value="{nm}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
             f'      <metadata key="extruder" value="1"/>\n      <mesh_stat face_count="{len(t)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n  </object>\n')
    inst += (f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n      <metadata key="instance_id" value="0"/>\n'
             f'      <metadata key="identify_id" value="{100 + oid}"/>\n    </model_instance>\n')
sub.append(" </resources>\n</model>\n")
main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n'
        f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">Providence Smooth Step</metadata>\n <resources>\n{res} </resources>\n <build p:UUID="{U()}">\n{items} </build>\n</model>\n')
ms = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{mcfg}  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="Mouth Test"/>\n'
      f'    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n{inst}  </plate>\n</config>\n')
cfg = {"printer_settings_id": "seed", "nozzle_diameter": ["0.4"], "printable_area": ["0x0", "180x0", "180x180", "0x180"],
       "filament_colour": ["#FFFFFF"], "filament_settings_id": ["Bambu PLA Basic"], "filament_colour_type": ["1"], "filament_multi_colour": ["#FFFFFF"],
       "filament_type": ["PLA"], "different_settings_to_system": ["", "", ""]}
files = {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
  "_rels/.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n',
  "3D/_rels/3dmodel.model.rels": '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="/3D/Objects/object_1.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n',
  "3D/3dmodel.model": main, "3D/Objects/object_1.model": "".join(sub), "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(cfg, indent=4)}
seed = out.replace(".3mf", "_seed.3mf").replace(os.path.dirname(out), os.path.join(os.path.dirname(out), "Work"))
with zipfile.ZipFile(seed, "w", zipfile.ZIP_DEFLATED) as z:
    for k, v in files.items(): z.writestr(k, v)
r = subprocess.run([sys.executable, "-I", CONVERT, seed, out, "--printer", "A1mini", "--nozzle", "0.4"], capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-1500:])
if r.returncode: sys.exit("convert failed")
sys.exit(subprocess.run([sys.executable, "-I", VALIDATE, out]).returncode)
