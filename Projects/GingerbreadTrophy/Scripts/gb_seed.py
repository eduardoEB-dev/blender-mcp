"""BOY step 3 (system python): Bambu seed 3MFs (one plate each, one filament) from Work/gb_boy_parts.npz, for 3MF_Print_Optimize.
Run: python -I G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_seed.py [out_root] [sets]
Out: STL/Boy/Seed/GB Boy Bodies x7.3mf, GB Boy Black x7.3mf, GB Boy Red x7.3mf, GB Boy White x7.3mf  (sets default 7)
Orientation (print): body = standing on its feet. Black/red = flat (tilted, v2) back down (plane -> z 0), domed top up.
White icing v2 = 8 strips (front / back per limb), each standing on its two ends, arch up (supports under the arch).
Layout: one set per row, 12 mm gaps, block centred on a 256 bed (P1S). Bambu 3MF: components + model_settings + project_settings stub,
like NPMixUp s55_seed.py. Never hand-edit the result; optimize.py switches it to the real printer."""
import sys, os, json, zipfile, uuid, numpy as np
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
OUT = (sys.argv[1].rstrip("/\\") + "/") if len(sys.argv) > 1 else P
N = int(sys.argv[2]) if len(sys.argv) > 2 else 7
GAP, BED = 12.0, 256.0
U = lambda: str(uuid.uuid4())
HEX = {"Body": "#8B4A1C", "Black": "#101010", "Red": "#CF1422", "White": "#F5F5F5"}
NS = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
D = np.load(OUT + "Work/gb_boy_parts.npz"); R = json.load(open(OUT + "Work/gb_boy_report.json"))
names = [str(n) for n in D["names"]]
def oriented(n):
    V, T = D[n + "_V"].copy(), D[n + "_T"]
    if n == "Boy_Body": X = V
    else:
        key = n.split("_", 2)[2]; r = R[key]
        if "plane" in r:                                        # v2 black/red: tilted flat back y = a x + b z + C -> bed
            a, b, _ = r["plane"]; e3 = np.array([a, -1.0, b]); e3 /= np.linalg.norm(e3)      # out of the back = up
            e1 = np.array([1.0, 0, 0]) - e3[0] * e3; e1 /= np.linalg.norm(e1); e2 = np.cross(e3, e1)
            X = V @ np.c_[e1, e2, e3]                           # rotation (det +1); flat (0,0): = (x, z, -y) as v1
        else:
            sg = 1.0 if r["insert"] == "+y" else -1.0           # white v2 strip: stands on its two ends, arch (outside) up
            X = np.c_[sg * V[:, 0], V[:, 2], -sg * V[:, 1]]         # rotation (det +1): front strip (x, z, -y), back strip (-x, z, y)
    X = X - [(X[:, 0].min() + X[:, 0].max()) / 2, (X[:, 1].min() + X[:, 1].max()) / 2, X[:, 2].min()]
    return X, T
def write(title, parts, colour, fn):
    sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']
    geo = {}
    for cid, n in enumerate(parts, 1):
        X, T = oriented(n); geo[n] = (cid, np.ptp(X[:, 0]), np.ptp(X[:, 1]))
        sub.append(f'  <object id="{cid}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n' + "".join(f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>\n' for x, y, z in X)
                   + "    </vertices>\n    <triangles>\n" + "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in T.tolist()) + "    </triangles>\n   </mesh>\n  </object>\n")
    sub.append(" </resources>\n</model>\n")
    # rows: one set per row (bodies: 3 per row)
    per = len(parts); rows = [[parts] for _ in range(N)] if per > 1 else [[parts] * k for k in [3] * (N // 3) + ([N % 3] if N % 3 else [])]
    place, y = [], 0.0
    for row in rows:
        flat = [n for s in row for n in s]; w = sum(geo[n][1] for n in flat) + GAP * (len(flat) - 1); h = max(geo[n][2] for n in flat); x = -w / 2
        for n in flat:
            place.append((n, x + geo[n][1] / 2, y + h / 2)); x += geo[n][1] + GAP
        y += h + GAP
    span_y = y - GAP; assert span_y < BED - 20, (title, "does not fit", span_y)
    obj = items = ms = inst = ""; cnt = {}
    for i, (n, px, py) in enumerate(place):
        o = 1000 + i; cid = geo[n][0]; cnt[n] = cnt.get(n, 0) + 1; label = n.replace("Boy_", "")
        obj += f'  <object id="{o}" p:UUID="{U()}" type="model">\n   <components>\n    <component p:path="/3D/Objects/object_1.model" objectid="{cid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n'
        items += f'  <item objectid="{o}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {BED / 2 + px:.3f} {BED / 2 - span_y / 2 + py:.3f} 0" printable="1"/>\n'
        ms += (f'  <object id="{o}">\n    <metadata key="name" value="GB {label} {cnt[n]}"/>\n    <metadata key="extruder" value="1"/>\n'
               f'    <part id="{cid}" subtype="normal_part">\n      <metadata key="name" value="{label}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="1"/>\n    </part>\n  </object>\n')
        inst += f'    <model_instance>\n      <metadata key="object_id" value="{o}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{o + 500}"/>\n    </model_instance>\n'
    main = f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{title}</metadata>\n <resources>\n{obj} </resources>\n <build p:UUID="{U()}">\n{items} </build>\n</model>\n'
    ms = f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{ms}  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="{title}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n{inst}  </plate>\n</config>\n'
    col = [HEX[colour]]
    cfg = {"printer_settings_id": "seed", "nozzle_diameter": ["0.4"], "printable_area": ["0x0", "256x0", "256x256", "0x256"], "filament_colour": col, "filament_settings_id": ["Bambu PLA Basic"],
           "filament_colour_type": ["1"], "filament_multi_colour": col, "filament_type": ["PLA"], "different_settings_to_system": ["", "", ""]}
    rel = lambda t: f'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
    F = {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
         "_rels/.rels": rel("/3D/3dmodel.model"), "3D/_rels/3dmodel.model.rels": rel("/3D/Objects/object_1.model"), "3D/3dmodel.model": main, "3D/Objects/object_1.model": "".join(sub),
         "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(cfg, indent=4)}
    with zipfile.ZipFile(fn, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in F.items(): z.writestr(k, v)
    print(f"{title:22s} objects {len(place):3d} span {max(abs(p[1]) for p in place) * 2:.0f} x {span_y:.0f} mm -> {fn}")
os.makedirs(OUT + "STL/Boy/Seed", exist_ok=True)
groups = {"Bodies": ["Boy_Body"]} | {c: [n for n in names if n.startswith(f"Boy_{c}_")] for c in ("Black", "Red", "White")}
for g, parts in groups.items():
    write(f"GB Boy {g} x{N}", parts, "Body" if g == "Bodies" else g, OUT + f"STL/Boy/Seed/GB Boy {g} x{N}.3mf")
