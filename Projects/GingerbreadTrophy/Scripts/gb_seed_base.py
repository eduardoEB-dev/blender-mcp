"""Seed 3MFs for the base + plaque (python -I), then 3MF_Print_Optimize:
  STL/Plaque/Seed/GB Plaque x18.3mf : 18 plaques, parts Plate/Frame/Text -> filament 1 cream / 2 red / 3 green, ONE A1 mini plate, 2 x 9, 10 mm apart
  STL/Base/Seed/GB Base x18.3mf     : 18 bases (green), A1 bed, 2 plates of 9 (2 columns x 5 rows, 10 mm apart)
python -I G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_seed_base.py"""
import os, struct, zipfile, json, uuid, numpy as np
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/STL/"
U = lambda: str(uuid.uuid4())
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
def stl(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3).astype(float)
    v, idx = np.unique(a.round(4), axis=0, return_inverse=True); return v, idx.reshape(-1, 3)
def seed(out, title, kind, partfiles, names, pos, fil, bed):
    meshes = [stl(f) for f in partfiles]; z0 = min(v[:, 2].min() for v, _ in meshes)
    sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']
    for mid, (v, t) in enumerate(meshes, 1):
        sub.append(f'  <object id="{mid}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n' + "".join(f'     <vertex x="{x:.4f}" y="{y:.4f}" z="{z - z0:.4f}"/>\n' for x, y, z in v)
                   + "    </vertices>\n    <triangles>\n" + "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in t) + "    </triangles>\n   </mesh>\n  </object>\n")
    sub.append(" </resources>\n</model>\n"); res, items, mcfg, plates = [], [], [], {}
    for k, (pl, x, y) in enumerate(pos):
        oid = 1000 + k
        res.append(f'  <object id="{oid}" p:UUID="{U()}" type="model">\n   <components>\n' + "".join(
            f'    <component p:path="/3D/Objects/object_1.model" objectid="{c}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for c in range(1, len(meshes) + 1)) + '   </components>\n  </object>\n')
        items.append(f'  <item objectid="{oid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {x + pl * (bed + 50):.3f} {y:.3f} 0" printable="1"/>\n')
        pxml = "".join(f'    <part id="{c}" subtype="normal_part">\n      <metadata key="name" value="{pn}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                       f'      <metadata key="extruder" value="{c}"/>\n    </part>\n' for c, pn in enumerate(names, 1))
        mcfg.append(f'  <object id="{oid}">\n    <metadata key="name" value="{kind} {k + 1}"/>\n    <metadata key="extruder" value="1"/>\n{pxml}  </object>\n'); plates.setdefault(pl, []).append(oid)
    main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n'
            f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{title}</metadata>\n <resources>\n{"".join(res)} </resources>\n <build p:UUID="{U()}">\n{"".join(items)} </build>\n</model>\n')
    px = "".join(f'  <plate>\n    <metadata key="plater_id" value="{pl + 1}"/>\n    <metadata key="plater_name" value="{kind} {pl + 1}"/>\n    <metadata key="locked" value="false"/>\n'
                 f'    <metadata key="filament_map_mode" value="Auto For Flush"/>\n' + "".join(f'    <model_instance>\n      <metadata key="object_id" value="{o}"/>\n      <metadata key="instance_id" value="0"/>\n'
                 f'      <metadata key="identify_id" value="{o + 500}"/>\n    </model_instance>\n' for o in oids) + '  </plate>\n' for pl, oids in plates.items())
    nf = len(fil); cfg = {"printer_settings_id": "seed", "nozzle_diameter": ["0.4"], "printable_area": ["0x0", f"{bed}x0", f"{bed}x{bed}", f"0x{bed}"], "filament_colour": fil,
        "filament_settings_id": ["Bambu PLA Basic"] * nf, "filament_colour_type": ["1"] * nf, "filament_multi_colour": fil, "filament_type": ["PLA"] * nf, "different_settings_to_system": [""] * (nf + 2)}
    R = '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="{}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
    files = {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
             ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
             "_rels/.rels": R.format("/3D/3dmodel.model"), "3D/_rels/3dmodel.model.rels": R.format("/3D/Objects/object_1.model"), "3D/3dmodel.model": main,
             "3D/Objects/object_1.model": "".join(sub), "Metadata/model_settings.config": "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<config>\n" + "".join(mcfg) + px + "</config>\n",
             "Metadata/project_settings.config": json.dumps(cfg, indent=4)}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in files.items(): z.writestr(k, v)
    xs = [x for _, x, _ in pos]; ys = [y for _, _, y in pos]
    print(f"{os.path.basename(out):22s} objects {len(pos):3d} plates {len(plates)} parts {len(meshes)} x {min(xs):.1f}..{max(xs):.1f} y {min(ys):.1f}..{max(ys):.1f}")
G = 10.0
W, H = 52.8, 10.23; x0, y0 = (180 - 2 * W - G) / 2 + W / 2, (180 - 9 * H - 8 * G) / 2 + H / 2           # plaques: 2 x 9 on the 180 bed
seed(P + "Plaque/Seed/GB Plaque x18.3mf", "GB Plaque", "Plaque", [P + f"Plaque/GB_Plaque_{k}.stl" for k in ("Plate", "Frame", "Text")], ["Plate", "Frame", "Text"],
     [(0, x0 + c * (W + G), y0 + r * (H + G)) for r in range(9) for c in range(2)], ["#F3E9C6", "#C62828", "#1E6B30"], 180)
W, H = 82.9, 28.05; x0, y0 = (256 - 2 * W - G) / 2 + W / 2, (256 - 5 * H - 4 * G) / 2 + H / 2           # bases: 2 plates x (2 x 5 - 1)
seed(P + "Base/Seed/GB Base x18.3mf", "GB Base", "Base", [P + "Base/GB_Base.stl"], ["Base"],
     [(pl, x0 + c * (W + G), y0 + r * (H + G)) for pl in range(2) for r in range(5) for c in range(2) if 2 * r + c < 9], ["#1E6B30"], 256)
