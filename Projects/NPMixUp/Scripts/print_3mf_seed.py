"""Seed 3MFs from Work/print_*.npz (one part per file, back on the bed, centred). Painted = per-triangle paint_color; ribbon = 3 parts in one object.
python -I Scripts/print_3mf_seed.py <out_dir> <plate_centre_mm> [copies per plate] ["Elf Girl,Machine"]   -> then convert_printer / optimize (3MF_Print_Optimize)"""
import sys, os, json, zipfile, uuid, numpy as np
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; OUT, C = sys.argv[1], float(sys.argv[2]); NC = int(sys.argv[3]) if len(sys.argv) > 3 else 1; ONLY = sys.argv[4].split(",") if len(sys.argv) > 4 else None; GAP = 10.0; os.makedirs(OUT, exist_ok=True); U = lambda: str(uuid.uuid4())
HEX = {"NP5_Green": "#0D8A34", "NP5_Red": "#CF1422", "NP5_HairBrown": "#7B3B18", "NP5_Skin": "#F1BB8C", "NP5_White": "#F5F5F5", "NP5_Black": "#101010", "NP5_Gold": "#F1B518", "NP5_Rim": "#1B2A5E", "Navy": "#1B2A5E", "NP7_Globe": "#4B2EB8", "Cream": "#F9F3E3"}
CODE = [None, "4", "8", "0C", "1C", "2C", "3C", "4C", "5C"]                                              # Bambu paint code per filament slot
JOBS = {"Elf Girl": ["ElfGirl"], "Elf Boy": ["ElfBoy"], "Machine": ["Machine"], "Cog": ["Cog"], "Ribbon": ["Ribbon_Red", "Ribbon_Cream", "Ribbon_Gold"], "Backing Girl": ["Backing_Girl"], "Backing Boy": ["Backing_Boy"]}
NS = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
for job, parts in JOBS.items():
    if ONLY and job not in ONLY: continue
    Q = [np.load(W + f"print_{p}.npz") for p in parts]; back = max(q["V"][:, 1].max() for q in Q); allv = np.vstack([q["V"] for q in Q]); cx, cz = [(allv[:, k].min() + allv[:, k].max()) / 2 for k in (0, 2)]
    fil = []; sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']; pm = []; comps = []
    for i, (p, q) in enumerate(zip(parts, Q), 1):
        V = q["V"]; T = q["T"]; M = q["M"]; nm = [str(s) for s in q["names"]]; a = V[T]; ar = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); use = np.bincount(M, ar, minlength=len(nm)); order = [k for k in np.argsort(-use) if (M == k).any()]
        for k in order:
            if nm[k] not in fil: fil.append(nm[k])
        base = fil.index(nm[order[0]]) + 1; code = {k: ("" if k == order[0] else f' paint_color="{CODE[fil.index(nm[k]) + 1]}"') for k in order}
        X = np.c_[V[:, 0] - cx, V[:, 2] - cz, back - V[:, 1]]                                                # rotation (x, y, z) -> (x, z, -y): no mirroring
        sub.append(f'  <object id="{i}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n' + "".join(f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>\n' for x, y, z in X) + "    </vertices>\n    <triangles>\n"
                   + "".join(f'     <triangle v1="{t[0]}" v2="{t[1]}" v3="{t[2]}"{code[m]}/>\n' for t, m in zip(T.tolist(), M.tolist())) + "    </triangles>\n   </mesh>\n  </object>\n")
        comps.append(i); pm.append(f'    <part id="{i}" subtype="normal_part">\n      <metadata key="name" value="{p}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{base}"/>\n    </part>\n')
    sub.append(" </resources>\n</model>\n"); col = [HEX[f] for f in fil]; nf = len(col); oid = 1000
    sx, sy = [np.ptp(allv[:, k]) + GAP for k in (0, 2)]; spots = [(C + (k % 2 - (.5 if NC > 1 else 0)) * sx, C + (k // 2 - (.5 if NC > 2 else 0)) * sy) for k in range(NC)] if NC != 2 else [(C, C - sy / 2), (C, C + sy / 2)]; ids = [1000 + k for k in range(NC)]; PM = "".join(pm); NO = lambda o: "" if NC == 1 else f" {o - 999}"
    obj = "".join(f'  <object id="{o}" p:UUID="{U()}" type="model">\n   <components>\n' + "".join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{c}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for c in comps) + '   </components>\n  </object>\n' for o in ids)
    main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">NPMixUp {job}</metadata>\n <resources>\n{obj} </resources>\n <build p:UUID="{U()}">\n'
            + "".join(f'  <item objectid="{o}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {x:.3f} {y:.3f} 0" printable="1"/>\n' for o, (x, y) in zip(ids, spots)) + ' </build>\n</model>\n')
    ms = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "".join(f'  <object id="{o}">\n    <metadata key="name" value="NPMixUp {job}{NO(o)}"/>\n    <metadata key="extruder" value="1"/>\n{PM}  </object>\n' for o in ids)
          + f'  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="{job}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
          + "".join(f'    <model_instance>\n      <metadata key="object_id" value="{o}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{o + 500}"/>\n    </model_instance>\n' for o in ids) + '  </plate>\n</config>\n')
    cfg = {"printer_settings_id": "seed", "nozzle_diameter": ["0.4"], "printable_area": ["0x0", "256x0", "256x256", "0x256"], "filament_colour": col, "filament_settings_id": ["Bambu PLA Basic"] * nf, "filament_colour_type": ["1"] * nf, "filament_multi_colour": col, "filament_type": ["PLA"] * nf, "different_settings_to_system": [""] * (nf + 2)}
    rel = lambda t: f'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
    F = {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
         "_rels/.rels": rel("/3D/3dmodel.model"), "3D/_rels/3dmodel.model.rels": rel("/3D/Objects/object_1.model"), "3D/3dmodel.model": main, "3D/Objects/object_1.model": "".join(sub), "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(cfg, indent=4)}
    with zipfile.ZipFile(f"{OUT}/NPMixUp {job}.3mf", "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in F.items(): z.writestr(k, v)
    print(job, "| size", np.ptp(np.c_[allv[:, 0], allv[:, 2], allv[:, 1]], axis=0).round(1), "| slots", list(zip(range(1, nf + 1), fil)))
