# FINAL GATE. Run on every output 3mf before reporting. Read-only.
#   python -I check_3mf.py <out.3mf> [--src <original.3mf>] [--use functional|decorative]
# Prints PASS / WARN / FAIL lines, then a settings table to paste into the report.
# Exit code 1 if any FAIL. Never tell the user a file is ready while this FAILs.
import sys, os, re, json, math, zipfile, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, tmf_common as tc, pose_tools

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("--src", default=""); ap.add_argument("--use", default="", choices=["", "functional", "decorative"])
ap.add_argument("--slice", action="store_true", help="slice every plate in Bambu Studio and gate on its warnings (final file only)")
a = ap.parse_args()
res = []
def R(level, msg): res.append((level, msg))

z = zipfile.ZipFile(a.out)
bad = z.testzip()
R("FAIL" if bad else "PASS", "zip integrity" + (" (bad entry %s)" % bad if bad else ""))
c = json.loads(z.read("Metadata/project_settings.config"))
ms = z.read("Metadata/model_settings.config").decode("utf-8")
objs = tc.objects_cfg(ms); plates = tc.plates(ms)

# ---------- 1. printer identity: must equal a real Bambu-saved template ----------
T = None
for f in sorted(os.listdir(os.path.join(HERE, "templates"))):
    if f.endswith(".json") and f[0].isupper():
        tj = json.load(open(os.path.join(HERE, "templates", f), encoding="utf-8"))
        if tj["settings"].get("printer_settings_id") == c.get("printer_settings_id"): T = (f[:-5], tj["settings"])
if not T:
    R("FAIL", "printer '%s' has no template: file was not made by convert_printer.py / Bambu Studio" % c.get("printer_settings_id"))
    t = {}
else:
    tname, t = T
    IDENT = ["printer_model", "printer_settings_id", "printer_variant", "nozzle_diameter", "printable_area", "printable_height",
             "bed_exclude_area", "extruder_type", "extruder_variant_list", "extruder_printable_area", "machine_start_gcode",
             "machine_end_gcode", "change_filament_gcode", "layer_change_gcode", "print_extruder_variant", "printer_extruder_variant"]
    diff = [k for k in IDENT if k in t and c.get(k) != t.get(k)]
    R("FAIL" if diff else "PASS", "printer identity = template %s" % tname + (": differs in %s" % diff if diff else ""))
    empty = [k for k in ("machine_start_gcode", "machine_end_gcode", "change_filament_gcode") if not str(c.get(k, "")).strip()]
    if empty: R("FAIL", "empty gcode %s: printer would not home/heat/swap. Never blank gcode; use convert_printer.py" % empty)
    nf = len(c["filament_colour"]); nft = len(t["filament_colour"]); NV = len(t["filament_extruder_variant"]) // nft
    FK = set(json.load(open(os.path.join(HERE, "templates", "filament_keys.json"))))
    badlen = [k for k, v in c.items() if isinstance(v, list) and (k in FK or k.startswith("filament_")) and isinstance(t.get(k), list)
              and len(t[k]) in (nft, nft * NV) and len(v) not in (nf, nf * NV)]
    R("FAIL" if badlen else "PASS", "filament lists sized for %d filaments x %d variants" % (nf, NV) + (": wrong %s" % badlen[:8] if badlen else ""))
    tag = t["filament_settings_id"][0].split("@")[-1] if "@" in t["filament_settings_id"][0] else ""
    foreign = sorted({f for f in c.get("filament_settings_id", []) if "@" in f and f.split("@")[-1] != tag})
    if foreign: R("FAIL", "filament profiles of another printer: %s (expected @%s)" % (foreign, tag))
    if any(not f for f in c.get("filament_settings_id", [])): R("FAIL", "blank filament_settings_id entries")
    ltn = float(t["max_layer_height"][0]); ltm = float(t["min_layer_height"][0])
_fan = tc.x2d_fan_off(c)
if _fan: R("WARN", "X2D aux fan ON %s: user rule is OFF unless really needed (user asked?)" % {k: sorted(set(c[k])) for k in _fan})
if "Textured" in str(c.get("curr_bed_type")): R("FAIL", "bed is %s: user rule 2026-12-26 = Supertack Plate always, never Textured PEI" % c["curr_bed_type"])
if re.search(r'key="bed_type" value="Textured', ms): R("FAIL", "a plate is set to Textured PEI: user rule = Supertack always. PLA Silk cannot print on Supertack: ASK the user")
if any(re.search(r"\.gcode$", n) for n in z.namelist()): R("FAIL", "stale sliced gcode inside the 3mf")

# ---------- 2. geometry / placement per plate ----------
pp = tc.painted_parts(z)
area = [tuple(map(float, s.split("x"))) for s in c["printable_area"]]
BW, BH = max(p[0] for p in area), max(p[1] for p in area)
XMIN = max([min(float(p.split("x")[0]) for p in s.split(",")) for s in c.get("extruder_printable_area", [])] or [0])
EXC = []
if c.get("bed_exclude_area"):
    q = [tuple(map(float, s.split("x"))) for s in c["bed_exclude_area"]]
    EXC = [(min(x for x, _ in q), min(y for _, y in q), max(x for x, _ in q), max(y for _, y in q))]
TW = float(c.get("prime_tower_width", 35))
COLS = math.ceil(math.sqrt(len(plates)))
def E(k, oid):
    v = objs[oid]["meta"].get(k, c.get(k)); return v[0] if isinstance(v, list) and v else v
rows = []
plate_multi = {}
for pn, nm in tc.bad_plate_names(ms):
    R("FAIL", "plate %d name '%s' has a character Bambu Studio rejects (<>:/\\|?*\"): 'Invalid name' popup on load" % (pn, nm))
for pn, pname, ids in plates:
    i = pn - 1; ox, oy = (i % COLS) * BW * 1.2, -(i // COLS) * BH * 1.2
    ids = [o for o in ids if o in pp]
    sil = {}; fil = set(); painted = False
    for oid in ids:
        V = np.vstack([p[0] for p in pp[oid]]); xy = V[:, :2] - (ox, oy)
        sil[oid] = xy[::max(1, len(xy) // 6000)]
        lo, hi = xy.min(0), xy.max(0); zmin, zmax = V[:, 2].min(), V[:, 2].max()
        nm = objs[oid]["meta"].get("name", oid)
        if lo[0] < XMIN - 0.5 or lo[1] < -0.5 or hi[0] > BW + 0.5 or hi[1] > BH + 0.5:
            R("FAIL", "plate %d obj %s '%s' outside the bed%s (x %.0f..%.0f y %.0f..%.0f)" % (pn, oid, nm,
              " / right-nozzle limit x>=%.1f" % XMIN if XMIN else "", lo[0], hi[0], lo[1], hi[1]))
        if abs(zmin) > 0.05: R("FAIL", "plate %d obj %s '%s' not on the bed (z min %.2f)" % (pn, oid, nm, zmin))
        tri = pose_tools.obj_tris([(q["id"], p[0], p[1]) for q, p in zip(objs[oid]["parts"], pp[oid])], objs[oid]["parts"]) if len(objs[oid]["parts"]) == len(pp[oid]) else None
        if tri is not None and str(E("enable_support", oid)) != "1":
            wk, ft = pose_tools.is_weak(tri)
            if wk: R("FAIL", "plate %d obj %s '%s' only %.1f mm2 touches the bed and supports are off: needs a better pose or supports" % (pn, oid, nm, ft))
        if t and zmax > float(c["printable_height"]): R("FAIL", "plate %d obj %s taller than printer" % (pn, oid))
        for ex in EXC:
            if lo[0] < ex[2] and lo[1] < ex[3] and (sil[oid][:, 0] < ex[2]).any() and \
               ((sil[oid][:, 0] < ex[2]) & (sil[oid][:, 1] < ex[3])).any():
                R("FAIL", "plate %d obj %s in bed exclusion zone %s" % (pn, oid, ex))
        o = objs[oid]; fil.add(o["meta"].get("extruder", "1"))
        fil |= {p["meta"]["extruder"] for p in o["parts"] if "extruder" in p["meta"]}
        for _, _, codes in pp[oid]:
            for cd in set(codes):
                if cd:
                    painted = True
                    fil |= {str(s) for s in tc.paint_states(cd) if s}
    multi = len(fil) > 1; plate_multi[pn] = (multi, painted, fil)
    # gaps between parts (XY silhouettes)
    for x in range(len(ids)):
        for y in range(x + 1, len(ids)):
            A, B = sil[ids[x]], sil[ids[y]]
            d = min(np.sqrt(((A[:, None] - B[None, k:k + 400]) ** 2).sum(-1)).min() for k in range(0, len(B), 400))
            if d < 3: R("FAIL", "plate %d objs %s & %s only %.1f mm apart: parts fuse / gcode path conflict (need >= 10)" % (pn, ids[x], ids[y], d))
            elif d < 10: R("WARN", "plate %d objs %s & %s %.1f mm apart (rule 10-15 mm)" % (pn, ids[x], ids[y], d))
    if multi and ids:
        tx, ty = float(c["wipe_tower_x"][i]), float(c["wipe_tower_y"][i])
        allp = np.vstack([sil[o] for o in ids])
        inx = (allp[:, 0] > tx - 10) & (allp[:, 0] < tx + TW + 10) & (allp[:, 1] > ty - 10) & (allp[:, 1] < ty + TW + 10)
        hard = (allp[:, 0] > tx - 2) & (allp[:, 0] < tx + TW + 2) & (allp[:, 1] > ty - 2) & (allp[:, 1] < ty + TW + 2)
        if hard.any(): R("FAIL", "plate %d prime tower (%.0f,%.0f, %.0f wide) overlaps parts" % (pn, tx, ty, TW))
        elif inx.any(): R("WARN", "plate %d prime tower within 10 mm of parts" % pn)
        if tx < XMIN or tx + TW > BW or ty < 0 or ty + TW > BH: R("FAIL", "plate %d prime tower off the bed" % pn)
    # layer heights
    lhs = {oid: float(E("layer_height", oid)) for oid in ids}
    if multi and len(set(lhs.values())) > 1:
        R("FAIL", "plate %d multi-filament with different layer heights %s: prime tower error" % (pn, lhs))
    for oid, lh in lhs.items():
        if t and not (ltm <= lh <= ltn): R("FAIL", "obj %s layer_height %g outside nozzle range %g-%g" % (oid, lh, ltm, ltn))
        noz = float(c["nozzle_diameter"][0])
        if painted and noz >= 0.4 and lh < 0.16:
            R("WARN", "plate %d obj %s painted at %g: many more colour swaps (rule: keep >= 0.16 on painted plates unless the user asked)" % (pn, oid, lh))
    if multi and len(fil - {"0"}) > 8:
        R("WARN", "plate %d uses %d filaments > 8 AMS slots" % (pn, len(fil)))
    for oid in ids:
        rows.append((pn, oid, objs[oid]["meta"].get("name", oid)))

# ---------- 3. settings rules ----------
anysup = [oid for _, oid, _ in rows if str(E("enable_support", oid)) == "1"]
if anysup:
    tz = str(c.get("support_top_z_distance"))
    R("PASS" if tz == "0.275" else "FAIL", "support_top_z_distance %s (user rule 0.275 when supports are on)" % tz)
    for oid in anysup:
        pn = next(p for p, o, _ in rows if o == oid)
        if plate_multi[pn][0]:
            sf = str(E("support_filament", oid)); fs = str(E("flush_into_support", oid))
            if sf in ("0", "None") or fs == "1":
                R("WARN", "obj %s supports on a multi-colour plate: support_filament=%s flush_into_support=%s "
                          "(rule: support filament = body colour, flush into support 0)" % (oid, sf, fs))
if any(m for m, _, _ in plate_multi.values()) and str(c.get("precise_z_height")) == "1":
    R("FAIL", "precise_z_height=1 on a multi-colour file: prime tower bloats")
if a.use:
    for _, oid, nm in rows:
        if tc.cooler_cup_body(a.src or a.out, nm):    # cup body keeps profile walls/infill/layer (user rule 2026-12-01)
            for k in ("layer_height", "wall_loops", "sparse_infill_density"):
                g = c.get(k); g = g[0] if isinstance(g, list) and g else g
                if k in objs[oid]["meta"] and str(objs[oid]["meta"][k]) != str(g):
                    R("FAIL", "obj %s '%s' Cooler Cup body overrides %s=%s (must use profile value)" % (oid, nm, k, objs[oid]["meta"][k]))
            continue
        wl = int(E("wall_loops", oid) or 2)
        need = 4 if a.use == "functional" else 3
        if wl < need: R("FAIL", "obj %s '%s' wall_loops %d < %d for %s" % (oid, nm, wl, need, a.use))
        if a.use == "functional":
            dens = float(str(E("sparse_infill_density", oid)).rstrip("%"))
            if dens < 15 or E("sparse_infill_pattern", oid) != "gyroid":
                R("FAIL", "obj %s '%s' functional needs >= 15%% gyroid (has %s %s)" % (oid, nm, E("sparse_infill_density", oid), E("sparse_infill_pattern", oid)))
# seam / art: art must face the front when the seam is on the back
SKIP = tc.snapin_skip(objs)
for oid, parts in pp.items():
    if oid in SKIP: continue
    lid = tc.lid_hole(parts)                       # cup lid: straw hole goes to the back (seam at the hole)
    if lid:
        if str(E("seam_position", oid)) == "back" and tc.ang_diff(lid[0], 90) > 30:
            R("FAIL", "obj %s lid straw hole faces %.0f deg, not the back (90): run seam_orient.py report, rotate" % (oid, lid[0]))
        elif str(E("seam_position", oid)) == "back":
            R("PASS", "obj %s lid straw hole at the back, seam at the hole" % oid)
        continue
    r = tc.art_direction(parts)
    if not r or r[1] < 0.5: continue
    if str(E("seam_position", oid)) == "back" and tc.ang_diff(r[0], 270) > 30:
        R("FAIL", "obj %s art faces %.0f deg, not the front (270): back seam lands on the art side. "
                  "Run seam_orient.py report, ASK, then apply" % (oid, r[0]))
    elif str(E("seam_position", oid)) == "back":
        R("PASS", "obj %s art faces front, seam on back" % oid)

# thin lines vs nozzle: never silently print lines the nozzle can't lay down. USER decides the fix.
for lv, msg in tc.thin_report(z, "thicken those lines in the art (keychain: --thicken <Color>=0.3)"): R(lv, msg)

# ---------- 4. source comparison ----------
if a.src:
    zs = zipfile.ZipFile(a.src)
    mesh = [n for n in zs.namelist() if n.startswith("3D/Objects/")]
    chg = [n for n in mesh if n not in z.namelist() or zs.read(n) != z.read(n)]
    R("FAIL" if chg else "PASS", "meshes + paint identical to source" + (": changed %s" % chg if chg else ""))
    cs = json.loads(zs.read("Metadata/project_settings.config"))
    if len(cs["filament_colour"]) != len(c["filament_colour"]) or [x.upper() for x in cs["filament_colour"]] != [x.upper() for x in c["filament_colour"]]:
        R("FAIL", "filament colours changed vs source")
    else: R("PASS", "filament colours kept")

# ---------- 5. real slice: Bambu Studio's own warnings ----------
if a.slice:
    import slice_check
    for lv, msg in slice_check.slice_all(a.out): R(lv, msg)

# ---------- report ----------
for lv in ("FAIL", "WARN", "PASS"):
    for l, m in res:
        if l == lv: print("%-4s %s" % (l, m))
K = [("layer_height", "layer"), ("wall_loops", "walls"), ("sparse_infill_density", "infill"), ("sparse_infill_pattern", "pattern"),
     ("seam_position", "seam"), ("seam_slope_type", "scarf"), ("enable_support", "sup"), ("support_type", "sup type"), ("brim_type", "brim")]
print("\n| plate | obj | name | " + " | ".join(h for _, h in K) + " |")
print("|" + "---|" * (3 + len(K)))
for pn, oid, nm in rows:
    print("| %s | %s | %s | " % (pn, oid, nm) + " | ".join(str(E(k, oid)) for k, _ in K) + " |")
print("\nprinter: %s | process %s | bed %s | filaments %d" % (c.get("printer_settings_id"), c.get("print_settings_id"), c.get("curr_bed_type"), len(c["filament_colour"])))
nfail = sum(1 for l, _ in res if l == "FAIL"); nw = sum(1 for l, _ in res if l == "WARN")
print("RESULT: %s (%d FAIL, %d WARN)" % ("FAIL" if nfail else "PASS", nfail, nw))
sys.exit(1 if nfail else 0)
