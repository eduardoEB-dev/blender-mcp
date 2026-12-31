# Analyze a Bambu Studio 3mf (all plates or --plate N) and write a suggested per-object settings plan.
# python -I analyze_3mf.py <file.3mf> [--plate 6[,7]] [--use decorative|functional] [--plan <out.json>]
# Read-only: never modifies the 3mf. Review/edit the plan, then run apply_3mf.py.
import sys, os, json, argparse, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tmf_common import load, project_settings, model_settings, objects_cfg, plates, world_parts, non_manifold, eff, cooler_cup_body, x2d_fan_off
import pose_tools

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("--plate", default="")
ap.add_argument("--use", default="decorative", choices=["decorative", "functional"])
ap.add_argument("--plan", default="")
ap.add_argument("--name", default="", help="original file path (cup rules) when src is a temp copy")
a = ap.parse_args()

z, _ = load(a.src)
cfg = project_settings(z); ms = model_settings(z)
objs = objects_cfg(ms); pls = plates(ms); geo = world_parts(z)
want = {int(x) for x in a.plate.split(",") if x.strip()}
pls_sel = [p for p in pls if not want or p[0] in want]
if want and not pls_sel: sys.exit("plate(s) %s not found; file has %s" % (a.plate, [p[0] for p in pls]))

# ---- printer ----
area = [tuple(map(float, s.split("x"))) for s in cfg.get("printable_area", [])]
bed = (max(x for x, _ in area) - min(x for x, _ in area), max(y for _, y in area) - min(y for _, y in area)) if area else (0, 0)
bed_h = float(cfg.get("printable_height", 0) or 0)
nozzle = cfg.get("nozzle_diameter"); nozzle = nozzle[0] if isinstance(nozzle, list) else nozzle
print("=" * 78)
print("File     :", a.src)
print("Printer  :", cfg.get("printer_model"), "| nozzle", nozzle, "| bed", cfg.get("curr_bed_type"),
      "| volume %gx%gx%g" % (*bed, bed_h))
print("Process  :", cfg.get("print_settings_id"))
print("Filaments:", ", ".join("%d %s %s" % (i + 1, t, c) for i, (t, c) in
                              enumerate(zip(cfg.get("filament_type", []), cfg.get("filament_colour", [])))))
KEYS = ["layer_height", "wall_loops", "seam_position", "seam_slope_type", "wall_sequence", "sparse_infill_density",
        "sparse_infill_pattern", "top_surface_pattern", "enable_support", "support_type", "support_threshold_angle",
        "brim_type", "brim_width", "precise_z_height", "outer_wall_speed"]
print("Globals  :", "; ".join("%s=%s" % (k, eff(k, {}, cfg)) for k in KEYS))
print("Plates   :", ", ".join("%d%s(%d obj)" % (n, (" '%s'" % nm) if nm else "", len(ids)) for n, nm, ids in pls),
      "| analyzing", [p[0] for p in pls_sel])

def analyze(oid):
    parts = [(pid, v, t, p) for pid, v, t, p in geo.get(oid, [])]
    sub = {pp["id"]: pp["subtype"] for pp in objs[oid]["parts"]}
    norm = [(v, t) for pid, v, t, p in parts if sub.get(pid, "normal_part") == "normal_part" and len(t)]
    mods = sorted({s for s in sub.values() if s != "normal_part"})
    paint = {k: sum(p[k] for _, _, _, p in parts) for k in ("paint_color", "paint_supports", "paint_seam")}
    V = [v for v, _ in norm]; allv = np.concatenate(V)
    tri = np.concatenate([v[t] for v, t in norm])                    # (n,3,3)
    pix = np.concatenate([np.full(len(t), i) for i, (_, t) in enumerate(norm)])   # part index per face
    cr = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ar = np.linalg.norm(cr, axis=1) / 2; ok = ar > 1e-12
    tri, cr, ar, pix = tri[ok], cr[ok], ar[ok], pix[ok]
    n = cr / (2 * ar[:, None]); nz = n[:, 2]
    zmin, zmax = allv[:, 2].min(), allv[:, 2].max()
    lo, hi = allv.min(0), allv.max(0); size = hi - lo
    fzmin, fzmax = tri[:, :, 2].min(1), tri[:, :, 2].max(1)
    total = ar.sum()
    weak, foot02 = pose_tools.is_weak(tri)
    on_bed = (nz < -0.985) & (fzmax < zmin + 0.05)
    contact = ar[on_bed].sum()
    # mean footprint width = 2 * area / outline length (a 0.4 ring -> 0.4)
    foot_w = 0.0
    if on_bed.any():
        ed = {}
        for f in np.round(tri[on_bed][:, :, :2], 4):
            for i in range(3):
                e = tuple(sorted((tuple(f[i]), tuple(f[(i + 1) % 3]))))
                ed[e] = ed.get(e, 0) + 1
        per = sum(math.dist(a, b) for (a, b), c in ed.items() if c == 1)
        foot_w = 2 * contact / per if per > 0 else 0.0
    # footprint span (smaller XY extent of the bed faces): part much wider than its foot = top-heavy
    foot_span = float(np.ptp(tri[on_bed][:, :, :2].reshape(-1, 2), axis=0).min()) if on_bed.any() else 0.0
    top_flat = ar[(nz > 0.985) & (fzmin > zmax - 0.05)].sum()
    # overhangs: down-facing, slope from horizontal below 30 deg (Bambu-style threshold), not on bed
    ov = (nz < -math.cos(math.radians(30))) & (fzmin > zmin + 0.3)
    ov45 = (nz < -math.cos(math.radians(45))) & (fzmin > zmin + 0.3)
    # a part's bottom resting on another part's top (art stacked on a keychain body) is not an overhang
    if len(norm) > 1 and ov45.any():
        cen0 = tri.mean(1); upi = np.where(nz > 0.985)[0]; rest = np.zeros(len(nz), bool)
        for i in np.where(ov45)[0]:                                    # centroid inside another part's top face at same z?
            u = upi[(pix[upi] != pix[i]) & (np.abs(tri[upi, :, 2].mean(1) - cen0[i, 2]) < 0.06)]
            if not len(u): continue
            A, B, C = tri[u, 0, :2], tri[u, 1, :2], tri[u, 2, :2]; p = cen0[i, :2]
            d = lambda P, Q, R: (Q[:, 0] - P[:, 0]) * (R[1] - P[:, 1]) - (Q[:, 1] - P[:, 1]) * (R[0] - P[:, 0])
            s1, s2, s3 = d(A, B, p), d(B, C, p), d(C, A, p)
            rest[i] = bool((((s1 >= -1e-9) & (s2 >= -1e-9) & (s3 >= -1e-9)) | ((s1 <= 1e-9) & (s2 <= 1e-9) & (s3 <= 1e-9))).any())
        ov &= ~rest; ov45 &= ~rest
    # keychain / plaque / sign: low flat body with thin colour parts (or paint) on top
    bz = [(v[:, 2].min(), v[:, 2].max(), np.ptp(v[:, 0]) * np.ptp(v[:, 1])) for v, _ in norm]
    body = max(range(len(bz)), key=lambda i: bz[i][2])
    art = [i for i, (lo_, hi_, _) in enumerate(bz) if i != body and lo_ >= bz[body][1] - 0.3 and hi_ - lo_ <= 1.5]
    h_all = float(zmax - zmin); span = float(max(np.ptp(allv[:, 0]), np.ptp(allv[:, 1])))
    plaque = h_all <= 12 and span >= 3 * h_all and (len(art) > 0 or any(p[3]["paint_color"] for p in parts))
    ov_area, ov45_area = ar[ov].sum(), ar[ov45].sum()
    # overhang over the model (support would start on the part) - 2 mm grid heuristic
    on_model = False
    if ov.any():
        cen = tri.mean(1); up = nz > 0.1
        g = lambda p: (np.floor(p[:, 0] / 2).astype(int), np.floor(p[:, 1] / 2).astype(int))
        ux, uy = g(cen[up]); uz = cen[up][:, 2]
        low = {}
        for x, y, zz in zip(ux, uy, uz): low[(x, y)] = min(low.get((x, y), 1e9), zz)
        ox, oy = g(cen[ov])
        hits = sum(1 for x, y, zz in zip(ox, oy, cen[ov][:, 2]) if low.get((x, y), 1e9) < zz - 1.0)
        on_model = hits > 0.1 * ov.sum()
    # stair-stepping: shallow slopes 3-35 deg from horizontal (up or down facing)
    shallow = ar[(np.abs(nz) > math.cos(math.radians(35))) & (np.abs(nz) < math.cos(math.radians(3)))].sum() / total
    # roundness of side walls: area-weighted azimuth coverage of near-vertical faces
    side = np.abs(nz) < 0.5
    if side.any():
        az = np.degrees(np.arctan2(n[side, 1], n[side, 0])) % 360
        h, _ = np.histogram(az, bins=36, range=(0, 360), weights=ar[side])
        cover = float((h > 0.25 * h.sum() / 36).mean())
    else:
        cover = 0.0
    shape = "round" if cover >= 0.6 else ("faceted" if cover <= 0.3 else "mixed")
    nm = sum(non_manifold(t) for _, t in norm)
    return dict(weak=weak, foot02=foot02, size=size, h=float(size[2]), total=float(total), contact=float(contact), top_flat=float(top_flat),
                foot_w=float(foot_w), foot_span=foot_span,
                ov=float(ov_area), ov45=float(ov45_area), on_model=on_model, shallow=float(shallow), cover=cover,
                shape=shape, nm=nm, tris=int(len(ar)), mods=mods, paint=paint, plaque=plaque, art=len(art))

plan = {"source": os.path.abspath(a.src), "plates": [p[0] for p in pls_sel], "use": a.use,
        "printer": cfg.get("printer_model"), "global": {}, "objects": {}, "notes": []}
lh_max = float((cfg.get("max_layer_height") or ["0.28"])[0]) if isinstance(cfg.get("max_layer_height"), list) else float(cfg.get("max_layer_height") or 0.28)
ask = []; any_support = False; any_plaque = False
multi_any = False
for pn, pname, ids in pls_sel:
    print("-" * 78)
    print("PLATE %d%s" % (pn, (" '%s'" % pname) if pname else ""))
    exts = set()
    for oid in ids:
        if oid not in objs or oid not in geo: continue
        exts.add(objs[oid]["meta"].get("extruder", "1"))
        exts |= {pp["meta"]["extruder"] for pp in objs[oid]["parts"] if "extruder" in pp["meta"]}
        if any(p[3]["paint_color"] for p in geo[oid]): exts.add("painted")
    for oid in ids:
        if oid not in objs or oid not in geo: continue
        o = objs[oid]; om = o["meta"]; name = om.get("name", oid)
        r = analyze(oid)
        ovr = {k: v for k, v in om.items() if k not in ("name", "extruder")}
        E = lambda k: eff(k, om, cfg)
        sx, sy, sz = r["size"]
        print(" [%s] %s  ext %s  %.1fx%.1fx%.1f mm  %d tris" % (oid, name, om.get("extruder", "1"), sx, sy, sz, r["tris"]))
        print("     shape %s (side coverage %.0f%%) | shallow slopes %.0f%% | bed contact %.0f mm2 (%.2f wide) | top flat %.0f mm2"
              % (r["shape"], 100 * r["cover"], 100 * r["shallow"], r["contact"], r["foot_w"], r["top_flat"]))
        print("     overhang <30deg %.0f mm2 (<45deg %.0f)%s | non-manifold edges %d | modifiers %s | paint %s"
              % (r["ov"], r["ov45"], " over model" if r["on_model"] else "", r["nm"], r["mods"] or "-",
                 {k: v for k, v in r["paint"].items() if v} or "-"))
        if ovr: print("     current overrides:", ovr)
        s, why, flag = {}, {}, []
        def want(k, v, reason):
            if str(E(k)) != str(v): s[k] = str(v); why[k] = reason
        tiny = max(sx, sy) < 10                                       # loops too short for scarf / 3-wall sandwich
        fuzzy = str(E("fuzzy_skin") or "none") not in ("none", "")
        # seam
        if r["shape"] == "faceted":
            want("seam_position", "aligned", "corners hide an aligned seam")
            want("seam_slope_type", "none", "seam sits in corners; scarf not needed")
        else:
            want("seam_position", "back", "round/curved sides: put seam on back (rotate part so back = least seen side)")
            if fuzzy:
                flag.append("fuzzy skin on: hides the seam, scarf/wall order skipped")
            elif not tiny:
                want("seam_slope_type", "external", "scarf seam on outer walls hides start/stop on curves")
                want("seam_slope_conditional", "0", "scarf on every outer loop, not only smooth ones")
                want("wall_sequence", "inner-outer-inner wall", "outer wall printed against inner wall: cleaner curved surface")
        # layer height / stair-stepping (limited by nozzle; painted parts keep >= 0.16 on 0.4+ nozzles)
        painted = r["paint"]["paint_color"] > 0
        cur = float(E("layer_height") or 0.2)
        if r["plaque"]:
            any_plaque = True
            print("     keychain/plaque: flat body, %s on top" % ("%d colour part(s)" % r["art"] if r["art"] else "painted art"))
            want("ironing_type", "top", "keychain/plaque: iron the art tops flat (Spurs v4 tops came out rough)")
            flag.append("keychain/plaque: nozzle temp capped (PLA 210 / PETG 240), avoid crossing walls on; dry filament if it strings")
        cupbody = cooler_cup_body(a.name or a.src, name)
        G = lambda k: eff(k, {}, cfg)                                 # profile value (no object override)
        if cur > lh_max:
            want("layer_height", "%g" % min(0.12, lh_max), "%g is above the %s nozzle max %g" % (cur, nozzle, lh_max))
        elif cupbody:
            want("layer_height", G("layer_height"), "Cooler Cup body: keep profile layer (0.12 = 10h vs 6h at 0.16 HQ)")
        elif r["plaque"]:
            if float(nozzle) >= 0.4 and cur < 0.16:
                want("layer_height", "0.16", "keychain/plaque: thin art = few layers; 0.12 only adds colour swaps and ooze")
        elif painted and float(nozzle) >= 0.4:
            if cur < 0.16: want("layer_height", "0.16", "painted: thinner layers multiply colour swaps (purge, time)")
            elif r["shape"] == "round" or r["shallow"] > 0.15:
                flag.append("painted: 0.12 skipped (more colour swaps); offer it to the user as an option")
        elif r["shallow"] > 0.30 and r["h"] < 40:
            want("layer_height", "0.08", "%.0f%% shallow slopes, short part: fine layers cheap" % (100 * r["shallow"]))
        elif r["shallow"] > 0.15 or r["shape"] == "round":
            if cur > 0.12:
                want("layer_height", "0.12", "curved/shallow surfaces: smaller steps")
        if r["shape"] == "round" and r["top_flat"] < 0.02 * r["total"]:
            want("top_surface_pattern", "concentric", "round tops: concentric follows the outline")
        # walls / infill by use
        wl = 4 if a.use == "functional" else 3
        if cupbody:
            want("wall_loops", G("wall_loops"), "Cooler Cup body: profile walls (4 walls + 15% = slow, not needed)")
            want("sparse_infill_density", G("sparse_infill_density"), "Cooler Cup body: profile infill")
        elif int(E("wall_loops") or 2) < wl:
            want("wall_loops", wl, "%s part: stronger/more even walls" % a.use)
        if a.use == "functional" and not cupbody:
            if float(str(E("sparse_infill_density") or "15").rstrip("%")) < 15:
                want("sparse_infill_density", "15%", "functional: keep >=15%")
            want("sparse_infill_pattern", "gyroid", "gyroid: isotropic, quiet")
        # supports
        if r["ov"] > max(25.0, 0.01 * r["total"]):
            want("enable_support", "1", "%.0f mm2 overhang under 30deg" % r["ov"])
            want("support_type", "tree(auto)", "tree: fewer scars on curved parts")
            want("support_threshold_angle", "30", "support only real overhangs")
            if str(E("support_critical_regions_only")) == "1":
                want("support_critical_regions_only", "0", "critical-only leaves big overhangs unsupported (sag)")
            if not r["on_model"]:
                want("support_on_build_plate_only", "1", "overhangs are over the bed: keep supports off the part")
            else:
                flag.append("overhang sits over the part itself: supports will touch the surface; consider reorienting or support blockers")
                ask.append("obj %s '%s': %.0f mm2 overhang over the part itself. Supports ON (scars there) or OFF (may sag)? "
                           "Plan has ON." % (oid, name, r["ov"]))
            if painted or len(exts) > 1:
                body = om.get("extruder", "1")
                want("support_filament", body, "multi-colour plate: supports in the body colour, not the purge colour")
                want("support_interface_filament", body, "same")
                want("flush_into_support", "0", "purge colour in supports smudges the part")
        elif r["weak"]:                                               # small parts never reach the area limit above (GB Girl White, 2026-12-15)
            why_w = "only %.1f mm2 touches the bed: supports carry the rest" % r["foot02"]
            want("enable_support", "1", why_w)
            want("support_type", "tree(auto)", "tree: fewer scars on curved parts")
            want("support_threshold_angle", "30", "support only real overhangs")
        elif str(E("enable_support")) == "1" and r["ov45"] < 10:
            if 0 < r["foot_w"] < 0.5:
                flag.append("bed footprint only %.2f mm wide: first layer vanishes after elephant-foot "
                            "compensation; supports kept on (or thicken the model)" % r["foot_w"])
            else:
                want("enable_support", "0", "no real overhangs")
        # adhesion / tipping
        slender = sz / max(min(sx, sy), 1e-3)
        slinger = "A1" in str(cfg.get("printer_model"))                 # bed slinger (A1 / A1 mini): wider brims
        heavy = not tiny and min(sx, sy) > 1.5 * r["foot_span"]          # part much wider than its foot (top-heavy / leaning)
        if r["contact"] < 1 and not r["weak"]:
            want("brim_type", "outer_only", "curved underside, %.1f mm2 near the bed: brim for footing" % r["foot02"])
            want("brim_width", "3" if max(sx, sy) < 20 else "5", "footing")
        elif r["contact"] < 1:
            flag.append("no flat face on the bed: part starts on supports/an edge; check orientation")
        elif r["contact"] < 30 or slender > 2.5:
            want("brim_type", "outer_only", "small contact (%.0f mm2) / tall ratio %.1f" % (r["contact"], slender))
            bw = "3" if tiny and slender < 4 else ("8" if slender > 4 or r["contact"] < 15 or slinger or heavy else "5")
            want("brim_width", bw, "tip/peel risk")
        elif heavy:
            # Staff TopBall (Ø32 on Ø18 ring foot) popped off the A1 mini with no brim: mass sits wider than the foot
            want("brim_type", "outer_only", "top-heavy: %.0f wide on a %.0f foot" % (min(sx, sy), r["foot_span"]))
            want("brim_width", "8" if slinger else "5", "bed slinger shakes it loose" if slinger else "tip/peel risk")
        # flags (manual)
        if r["top_flat"] > max(100, 2 * r["contact"]):
            flag.append("top flat face %.0f mm2 > bed contact %.0f mm2: consider flipping" % (r["top_flat"], r["contact"]))
        if r["nm"]: flag.append("%d non-manifold edges: re-export clean STL from Blender" % r["nm"])
        if bed[0] and (sx > bed[0] or sy > bed[1] or sz > bed_h): flag.append("larger than printer volume")
        if max(sx, sy, sz) < 20: flag.append("small part: enable 'slow down for better cooling' / keep on plate with others")
        if r["shallow"] > 0.15: flag.append("optional: Variable layer height > Adaptive > Smooth (manual in Bambu Studio)")
        if str(s.get("enable_support", E("enable_support"))) == "1": any_support = True
        for k, v in s.items(): print("     -> %-26s %-24s %s" % (k, v, why[k]))
        for f in flag: print("     !  " + f)
        plan["objects"][oid] = {"name": name, "plate": pn, "set": s, "why": why, "flags": flag}
    # prime tower: one layer height per multi-filament plate
    if len(exts) > 1:
        multi_any = True
        lh = [float(plan["objects"][i]["set"].get("layer_height", eff("layer_height", objs[i]["meta"], cfg)))
              for i in ids if i in plan["objects"]]
        if len(set(lh)) > 1:
            m = min(lh)
            if "painted" in exts and float(nozzle) >= 0.4: m = max(m, 0.16)   # painted plate keeps >= 0.16 (colour swaps)
            m = "%g" % m
            for i in ids:
                if i in plan["objects"]:
                    plan["objects"][i]["set"]["layer_height"] = m
                    plan["objects"][i]["why"]["layer_height"] = "multi-filament plate: prime tower needs one layer height"
            print("  !  plate %d uses several filaments -> all objects set to layer_height %s" % (pn, m))
# globals only when the whole file is in scope
# precise Z gives objects different layer heights -> prime tower grows (Bambu warns): off on multi-color files
if multi_any:
    if str(eff("precise_z_height", {}, cfg)) != "0":
        plan["global"]["precise_z_height"] = "0"
        plan["notes"].append("precise_z_height=0: multi-filament plate, precise Z bloats prime tower")
elif len(pls_sel) == len(pls):
    for k, v, why in (("precise_z_height", "1", "even layer spacing"),):
        if str(eff(k, {}, cfg)) != v: plan["global"][k] = v; plan["notes"].append("%s=%s: %s" % (k, v, why))
else:
    plan["notes"].append("single-plate scope: global settings untouched")
# keychain / plaque art on top: hot nozzle oozes at every colour swap and drags blobs/strings over the raised art
if any_plaque:
    if str(eff("reduce_crossing_wall", {}, cfg)) != "1":
        plan["global"]["reduce_crossing_wall"] = "1"
        plan["notes"].append("reduce_crossing_wall=1: keychain/plaque, travel around raised art instead of over it")
    CAP = {"PLA": 210, "PETG": 240}
    ft = cfg.get("filament_type", []); fid = cfg.get("filament_settings_id", [])
    for k in ("nozzle_temperature", "filament_tower_interface_print_temp"):
        vals = cfg.get(k)
        if not isinstance(vals, list) or not ft or len(vals) % len(ft): continue
        nv = len(vals) // len(ft); new = list(vals)
        for i, t in enumerate(ft):
            cap = CAP.get(t)
            if cap is None or (i < len(fid) and "Silk" in fid[i]): continue      # silk/other types keep their own temps
            for j in range(i * nv, (i + 1) * nv):
                if float(new[j]) > cap: new[j] = str(cap)
        if new != vals:
            plan["global"][k] = new
            plan["notes"].append("%s capped PLA 210 / PETG 240: keychain/plaque, less ooze and stringing" % k)
if any_support and str(eff("support_top_z_distance", {}, cfg)) != "0.275":
    plan["global"]["support_top_z_distance"] = "0.275"
    plan["notes"].append("support_top_z_distance=0.275: user preference, easier support removal")
fan = x2d_fan_off(cfg)    # file-wide printer rule, any scope; user may re-enable with --global "<key>=<pct>"
if fan:
    plan["global"].update(fan)
    plan["notes"].append("X2D aux fan OFF (%s=0): user rule, aux cooling causes issues" % ", ".join(fan))
plan["ask"] = ask
out = a.plan or os.path.join(os.path.dirname(os.path.abspath(__file__)), "plans",
                             os.path.splitext(os.path.basename(a.src))[0] + "_plan.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(plan, open(out, "w", encoding="utf-8"), indent=2)
print("=" * 78)
if ask:
    print("ASK THE USER (then edit the plan if the answer differs):")
    for q in ask: print("  ? " + q)
print("plan ->", out)
