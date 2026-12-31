"""55 % plates: one 3MF, many copies, parts may differ (girl + boy). Reads Work/s55_*.npz. python -I Scripts/s55_seed.py <plan> <out.3mf>
Spots = front view x / y in mm, 0 = first spot. The prime tower goes in the corner left free (s55_run.sh sets it)."""
import sys, os, json, zipfile, uuid, numpy as np
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; U = lambda: str(uuid.uuid4())
HEX = {"NP5_Green": "#0D8A34", "NP5_Red": "#CF1422", "NP5_HairBrown": "#7B3B18", "NP5_Skin": "#F1BB8C", "NP5_White": "#F5F5F5", "NP5_Black": "#101010", "NP5_Gold": "#F1B518", "NP5_Rim": "#1B2A5E", "Navy": "#1B2A5E", "NP7_Globe": "#4B2EB8", "Cream": "#F9F3E3"}
HEX["NP5_Skin"] = os.environ.get("SKIN", HEX["NP5_Skin"])                                # env SKIN=#D6B074 = burlywood (2026-12-16)
NS = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
CODE = [None, "4", "8", "0C", "1C", "2C", "3C", "4C", "5C"]
PARTS = {"Elf Girl": ["ElfGirl"], "Elf Boy": ["ElfBoy"], "Elf Girl fine": ["ElfGirl_fine"], "Elf Boy fine": ["ElfBoy_fine"], "Elf Girl c": ["ElfGirlc"], "Elf Boy c": ["ElfBoyc"], "Elf Girl finec": ["ElfGirl_finec"], "Elf Boy finec": ["ElfBoy_finec"], "Machine": ["Machine"], "MachineP": ["MachineP"], "MachinePc": ["MachinePc"], "MachinePc2": ["MachinePc2"], "Globe": ["Globe"], "Cog": ["Cog"], "Ribbon": ["Ribbon_Red", "Ribbon_Cream", "Ribbon_Gold"], "Backing Girl": ["Backing_Girl"], "Backing Boy": ["Backing_Boy"]}
def grid(kinds, cols, dx, dy): return [(k, i % cols * dx, i // cols * dy) for i, k in enumerate(kinds)]
TURN = {"Backing Girl": 90, "Globe": -120}                # degrees: backing only to clear a false "lid straw hole" FAIL of check_3mf; globe = seams off the painted side
rot = lambda k: (lambda a: f"{np.cos(a):.6f} {np.sin(a):.6f} 0 {-np.sin(a):.6f} {np.cos(a):.6f} 0")(np.radians(TURN.get(k, 0)))
PLANS = {"elves": grid(["Elf Girl"] * 13 + ["Elf Boy"], 4, 56.4, 58.4), "elvesc": grid(["Elf Girl c"] * 13 + ["Elf Boy c"], 4, 56.4, 58.4), "elves_finec": grid(["Elf Girl finec"] * 13 + ["Elf Boy finec"], 4, 56.4, 58.4), "elves_fine": grid(["Elf Girl fine"] * 13 + ["Elf Boy fine"], 4, 56.4, 58.4),
         "machines": grid(["Machine"] * 8, 3, 68.5, 72.4), "machines6": grid(["Machine"] * 6, 3, 68.5, 72.4), "machinesP": grid(["MachineP"] * 8, 3, 68.5, 72.4), "machinesP6": grid(["MachineP"] * 6, 3, 68.5, 72.4), "machinesPc": grid(["MachinePc"] * 8, 3, 68.5, 72.4), "machinesPc6": grid(["MachinePc"] * 6, 3, 68.5, 72.4), "machinesPc2": grid(["MachinePc2"] * 8, 3, 68.5, 72.4), "machinesPc26": grid(["MachinePc2"] * 6, 3, 68.5, 72.4), "globes": grid(["Globe"] * 15, 5, 34.0, 34.0),
         "backings4": grid(["Backing Girl"] * 4, 2, 114.0, 118.0), "backings_last": [("Backing Girl", 0, 0), ("Backing Boy", 0, 117.0)], "backing1": [("Backing Girl", 0, 0)], "backing1boy": [("Backing Boy", 0, 0)],
         "cogs": grid(["Cog"] * 14, 5, 34.5, 48.5), "ribbons5": grid(["Ribbon"] * 5, 2, 91.8, 53.0), "ribbons4": grid(["Ribbon"] * 4, 2, 91.8, 53.0)}
if os.path.exists(W + "s55_split_plans.json"): _q = json.load(open(W + "s55_split_plans.json")); PARTS |= _q["parts"]; PLANS |= {k: [tuple(t) for t in v] for k, v in _q["plans"].items()}     # elf split (s55_split_plates.py)
if __name__ == "__main__":
    plan, OUT = sys.argv[1:3]; P = PLANS[plan]; fil = []; sub = [f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n']; KD = {}; cid = 0
    for kind in dict.fromkeys(k for k, _, _ in P):
        Q = [np.load(W + f"s55_{p}.npz") for p in PARTS[kind]]; A = np.vstack([q["V"] for q in Q]); back = A[:, 1].max(); cx, cz = [(A[:, k].min() + A[:, k].max()) / 2 for k in (0, 2)]; ids = []
        for p, q in zip(PARTS[kind], Q):
            cid += 1; V, T, M = q["V"], q["T"], q["M"]; nm = [str(s) for s in q["names"]]; a = V[T]; ar = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); use = np.bincount(M, ar, minlength=len(nm)); order = [k for k in np.argsort(-use) if (M == k).any()]
            bn = os.environ.get("BASE")                          # env BASE=NP5_Skin: that colour = unpainted core, every other one painted (with mmu_segmented_region_max_width = thin colour shells over it)
            if bn in nm and nm.index(bn) in order: order.remove(nm.index(bn)); order.insert(0, nm.index(bn))
            for k in order:
                if nm[k] not in fil: fil.append(nm[k])
            base = fil.index(nm[order[0]]) + 1; code = {k: ("" if k == order[0] else f' paint_color="{CODE[fil.index(nm[k]) + 1]}"') for k in order}; X = np.c_[V[:, 0] - cx, V[:, 2] - cz, back - V[:, 1]]
            sub.append(f'  <object id="{cid}" p:UUID="{U()}" type="model">\n   <mesh>\n    <vertices>\n' + "".join(f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>\n' for x, y, z in X) + "    </vertices>\n    <triangles>\n" + "".join(f'     <triangle v1="{t[0]}" v2="{t[1]}" v3="{t[2]}"{code[m]}/>\n' for t, m in zip(T.tolist(), M.tolist())) + "    </triangles>\n   </mesh>\n  </object>\n")
            ids.append((cid, p, base))
        KD[kind] = ids
    sub.append(" </resources>\n</model>\n"); col = [HEX[f] for f in fil]; nf = len(col); obj = items = ms = inst = ""; n = {}
    for i, (kind, x, y) in enumerate(P):
        o = 1000 + i; n[kind] = n.get(kind, 0) + 1
        obj += f'  <object id="{o}" p:UUID="{U()}" type="model">\n   <components>\n' + "".join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{c}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for c, _, _ in KD[kind]) + "   </components>\n  </object>\n"
        items += f'  <item objectid="{o}" p:UUID="{U()}" transform="{rot(kind)} 0 0 1 {50 + x:.3f} {30 + y:.3f} 0" printable="1"/>\n'
        ms += f'  <object id="{o}">\n    <metadata key="name" value="55 {kind} {n[kind]}"/>\n    <metadata key="extruder" value="{KD[kind][0][2]}"/>\n' + "".join(f'    <part id="{c}" subtype="normal_part">\n      <metadata key="name" value="{p}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{b}"/>\n    </part>\n' for c, p, b in KD[kind]) + "  </object>\n"
        inst += f'    <model_instance>\n      <metadata key="object_id" value="{o}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{o + 500}"/>\n    </model_instance>\n'
    main = f'<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" {NS}>\n <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">NPMixUp55 {plan}</metadata>\n <resources>\n{obj} </resources>\n <build p:UUID="{U()}">\n{items} </build>\n</model>\n'
    ms = f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n{ms}  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value="{plan}"/>\n    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n{inst}  </plate>\n</config>\n'
    cfg = {"printer_settings_id": "seed", "nozzle_diameter": ["0.4"], "printable_area": ["0x0", "256x0", "256x256", "0x256"], "filament_colour": col, "filament_settings_id": ["Bambu PLA Basic"] * nf, "filament_colour_type": ["1"] * nf, "filament_multi_colour": col, "filament_type": ["PLA"] * nf, "different_settings_to_system": [""] * (nf + 2)}
    rel = lambda t: f'<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n'
    F = {"[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n</Types>\n',
         "_rels/.rels": rel("/3D/3dmodel.model"), "3D/_rels/3dmodel.model.rels": rel("/3D/Objects/object_1.model"), "3D/3dmodel.model": main, "3D/Objects/object_1.model": "".join(sub), "Metadata/model_settings.config": ms, "Metadata/project_settings.config": json.dumps(cfg, indent=4)}
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in F.items(): z.writestr(k, v)
    print(plan, len(P), "parts | slots", list(zip(range(1, nf + 1), fil)))
