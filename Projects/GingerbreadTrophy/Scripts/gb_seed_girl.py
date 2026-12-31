"""GIRL step 3 (system python): Bambu seed 3MFs from Work/gb_girl_parts.npz (gb_girl.py v6 print split), for 3MF_Print_Optimize. P1S 256 bed.
Run: python -I G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_seed_girl.py [out_root] [sets]
Out: STL/Girl/Seed/GB Girl {Bodies,Dress,Hem,Black,Red,White} x11.3mf  (sets default 11)
Orientation (print): head, arms, legs, dress, hem = ASSEMBLED orientation (legs on their feet, dress + hem upright, supports under/inside, hidden).
Black/red/white flat pieces (eyes, mouth, bow, collar, buttons) = tilted flat back down (plane -> z 0), dome up (= boy).
White icing strips (8 limb + 1 head) = as boy: x, z, -sg*y (front strips face up).
Layout: shelf rows (largest first), GAP apart, new plate when the bed is full (plate k at x + k * (BED + 50), like gb_seed_base.py).
Never hand-edit the result; optimize.py switches it to the real printer."""
import sys, os, json, zipfile, uuid, numpy as np
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
OUT = (sys.argv[1].rstrip("/\\") + "/") if len(sys.argv) > 1 else P
N = int(sys.argv[2]) if len(sys.argv) > 2 else 11
GAP, BED, EDGE_M = 12.0, 256.0, 8.0
U = lambda: str(uuid.uuid4())
HEX = {"Body": "#8B4A1C", "Black": "#101010", "Red": "#CF1422", "White": "#F5F5F5"}
NS = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
D = np.load(OUT + "Work/gb_girl_parts.npz"); R = json.load(open(OUT + "Work/gb_girl_report.json"))
names = [str(n) for n in D["names"]]
IDENT = {"Girl_Head", "Girl_Arm_L", "Girl_Arm_R", "Girl_Legs", "Girl_Red_dress", "Girl_DressWhite_hem"}
def oriented(n):
    V, T = D[n + "_V"].copy(), D[n + "_T"]
    if n in IDENT: X = V
    else:
        key = n.split("_", 2)[2]; r = R[key]
        if "plane" in r:                                        # flat piece: tilted flat back y = a x + b z + C -> bed
            a, b, _ = r["plane"]; e3 = np.array([a, -1.0, b]); e3 /= np.linalg.norm(e3)
            e1 = np.array([1.0, 0, 0]) - e3[0] * e3; e1 /= np.linalg.norm(e1); e2 = np.cross(e3, e1)
            X = V @ np.c_[e1, e2, e3]
        else:
            sg = 1.0 if r["insert"] == "+y" else -1.0
            X = np.c_[sg * V[:, 0], V[:, 2], -sg * V[:, 1]]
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
    # shelf packing, largest footprint first; new plate when full
    allp = sorted([n for n in parts for _ in range(N)], key=lambda n: (-geo[n][2], -geo[n][1]))
    place, pl, x, y, rowh = [], 0, 0.0, 0.0, 0.0; U_ = BED - 2 * EDGE_M
    for n in allp:
        w, h = geo[n][1], geo[n][2]
        if x + w > U_: x, y, rowh = 0.0, y + rowh + GAP, 0.0
        if y + h > U_: pl, x, y, rowh = pl + 1, 0.0, 0.0, 0.0
        place.append((n, pl, EDGE_M + x + w / 2, EDGE_M + y + h / 2)); x += w + GAP; rowh = max(rowh, h)
    obj = items = ms = ""; inst = {}; cnt = {}
    for i, (n, pl_, px, py) in enumerate(place):
        o = 1000 + i; cid = geo[n][0]; cnt[n] = cnt.get(n, 0) + 1; label = n.replace("Girl_", "")
        obj += f'  <object id="{o}" p:UUID="{U()}" type="model">\n   <components>\n    <component p:path="/3D/Objects/object_1.model" objectid="{cid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n'
        items += f'  <item objectid="{o}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {px + pl_ * (BED + 50):.3f} {py:.3f} 0" printable="1"/>\n'
        ms += (f'  <object id="{o}">\n    <metadata key="name" value="GB {label} {cnt[n]}"/>\n    <metadata key="extruder" value="1"/>\n'
               f'    <part id="{cid}" subtype="normal_part">\n      <metadata key="name" value="{label}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="1"/>\n    </part>\n  </object>\n')
        inst.setdefault(pl_, ""); inst[pl_] += f'    <model_instance>\n      <metadata key="object_id" value="{o}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{o + 500}"/>\n    </model_instance>\n'
    main = f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">{title}</metadata>\n <resources>\n{obj} </resources>\n <build p:UUID="{U()}">\n{items} </build>\n</model>\n'
    ms = f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{ms}' + "".join(f'  <plate>\n    <metadata key="plater_id" value="{k + 1}"/>\n    <metadata key="plater_name" value="{title} {k + 1}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n{v}  </plate>\n' for k, v in sorted(inst.items())) + '</config>\n'
    col = [HEX[colour]]
    cfg = {"printer_settings_id": "seed", "nozzle_diameter": ["0.4"], "printable_area": ["0x0", "256x0", "256x256", "0x256"], "filament_colour": col, "filament_settings_id": ["Bambu PLA Basic"],
           "filament_colour_type": ["1"], "filament_multi_colour": col, "filament_type": ["PLA"], "different_settings_to_system": ["", "", ""]}
    rel = lambda t: f'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
    F = {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
         "_rels/.rels": rel("/3D/3dmodel.model"), "3D/_rels/3dmodel.model.rels": rel("/3D/Objects/object_1.model"), "3D/3dmodel.model": main, "3D/Objects/object_1.model": "".join(sub),
         "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(cfg, indent=4)}
    with zipfile.ZipFile(fn, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in F.items(): z.writestr(k, v)
    print(f"{title:22s} objects {len(place):3d} plates {len(inst)}")
os.makedirs(OUT + "STL/Girl/Seed", exist_ok=True)
groups = {"Bodies": ["Girl_Head", "Girl_Arm_L", "Girl_Arm_R", "Girl_Legs"], "Dress": ["Girl_Red_dress"], "Hem": ["Girl_DressWhite_hem"],
          "Black": [n for n in names if n.startswith("Girl_Black_")], "Red": [n for n in names if n.startswith("Girl_Red_") and n != "Girl_Red_dress"],
          "White": [n for n in names if n.startswith("Girl_White_")]}
for g, parts in groups.items():
    assert parts, g
    write(f"GB Girl {g} x{N}", parts, {"Bodies": "Body", "Dress": "Red", "Hem": "White"}.get(g, g), OUT + f"STL/Girl/Seed/GB Girl {g} x{N}.3mf")
