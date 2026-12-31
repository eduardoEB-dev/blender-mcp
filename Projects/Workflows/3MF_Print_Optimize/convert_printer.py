# Switch a Bambu Studio 3mf to another printer / nozzle (the ONLY supported way to change printer).
# python -I convert_printer.py <src.3mf> <dst.3mf> --printer X2D|A1mini|A1|P1S|P2S [--nozzle 0.4]
#
# Printer, process and filament settings come from templates/<printer>_<nozzle>.json (a real file saved by
# Bambu Studio on that printer: correct start/end gcode, bed, extruders, variant lists). From the source it keeps:
# filament colours + matching filament type per slot, the user's changed process keys, per-filament user
# changes, all objects / meshes / paint / per-object overrides. Plates are re-gridded to the new bed and
# each plate's parts are centered as a group (arrangement kept); multi-colour plates get the prime tower
# beside the parts. Sliced gcode is dropped. Prints WARN lines to report to the user; exits 1 on FAIL.
import sys, os, re, json, math, zipfile, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np, tmf_common as tc

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--printer", required=True, help="X2D | A1mini | A1 | P1S | P2S")
ap.add_argument("--nozzle", default="", help="default: same as the source file")
ap.add_argument("--manual-swap", action="store_true", help="1 colour over the AMS = pause + manual swap (user said so)")
ap.add_argument("--repack", action="store_true", help="plates too big for the new bed: pack their parts onto more plates (ASK first)")
a = ap.parse_args()
if os.path.abspath(a.src) == os.path.abspath(a.dst): sys.exit("FAIL refusing to overwrite the source 3mf")

zs = zipfile.ZipFile(a.src)
b = json.loads(zs.read("Metadata/project_settings.config"))
src_noz = (b.get("nozzle_diameter") or ["0.4"])[0]
noz = a.nozzle or src_noz
name = "%s_%s" % (a.printer.replace(" ", ""), noz)
tp = os.path.join(HERE, "templates", name + ".json")
if not os.path.exists(tp):
    have = sorted(f[:-5] for f in os.listdir(os.path.join(HERE, "templates")) if f.endswith(".json") and "_" in f and f[0].isupper())
    sys.exit("FAIL no template %s (have %s). ASK the user for a 3mf saved in Bambu Studio on that printer/nozzle, then:\n"
             "  python -I templates/make_template.py <that.3mf> %s" % (name, have, name))
T = json.load(open(tp, encoding="utf-8")); t = T["settings"]
FK = set(json.load(open(os.path.join(HERE, "templates", "filament_keys.json"))))
warn, fail = [], []

nf_t = len(t["filament_colour"]); nf = len(b["filament_colour"])
NV = len(t["filament_extruder_variant"]) // nf_t          # variants per filament (X2D 6, P2S 3, P1S 2, A1/A1 mini 1)
NVs = max(1, len(b.get("filament_extruder_variant", [])) // nf)
SPECIAL = {"filament_colour", "filament_self_index", "filament_map", "filament_map_mode", "filament_volume_map",
           "filament_nozzle_map", "filament_colour_type", "filament_multi_colour", "filament_ids", "filament_notes",
           "flush_volumes_matrix", "flush_volumes_vector", "wipe_tower_x", "wipe_tower_y", "different_settings_to_system"}
FROM_SRC = ["filament_colour", "filament_colour_type", "filament_multi_colour"]    # colours always from the source

def base(fid):     # 'Bambu PLA Basic @BBL P1S 0.4 nozzle - copy' -> 'Bambu PLA Basic'
    return re.split(r" @| - |\(", str(fid))[0].strip()
tnames = [base(x) for x in t["filament_settings_id"]]
slot = []
for i in range(nf):
    sid = b["filament_settings_id"][i] if i < len(b.get("filament_settings_id", [])) else ""
    want = base(sid)
    if want in tnames: j = tnames.index(want)
    else:
        j = tnames.index("Bambu PLA Basic") if "Bambu PLA Basic" in tnames else 0
        st = (b.get("filament_type") or ["PLA"] * nf)[i]
        msg = "filament %d '%s' (%s) not in template -> %s" % (i + 1, sid, st, t["filament_settings_id"][j])
        (warn if st == t["filament_type"][j] else fail).append(msg + ("" if st == t["filament_type"][j] else
                                                                     ": different material, ASK user / add a template slot"))
    slot.append(j)

out = dict(t)
for k, v in t.items():
    if not isinstance(v, list) or k in SPECIAL: continue
    if not (k in FK or k.startswith("filament_")): continue
    if len(v) == nf_t * NV and NV > 1: out[k] = [x for j in slot for x in v[j * NV:(j + 1) * NV]]
    elif len(v) == nf_t: out[k] = [v[j] for j in slot]
    elif len(v) == nf_t * NV: out[k] = [x for j in slot for x in v[j * NV:(j + 1) * NV]]
for k in FROM_SRC:
    if isinstance(b.get(k), list) and len(b[k]) == nf and k in t: out[k] = list(b[k])
out["filament_self_index"] = [str(i + 1) for i in range(nf) for _ in range(NV)]
for k in ("filament_map", "filament_volume_map", "filament_nozzle_map"):
    if k in t: out[k] = [t[k][0] if t[k] else "1"] * nf
for k in ("filament_ids", "filament_notes"):
    if isinstance(t.get(k), list) and len(t[k]) == nf_t: out[k] = [t[k][j] for j in slot]

# flush volumes: source matrix (first nozzle block) repeated for each nozzle block of the target
nb = max(1, len(t["flush_volumes_matrix"]) // (nf_t * nf_t))
fm = b.get("flush_volumes_matrix", [])
out["flush_volumes_matrix"] = (list(fm[:nf * nf]) if len(fm) >= nf * nf else ["0" if r == c else "280" for r in range(nf) for c in range(nf)]) * nb
out["flush_volumes_vector"] = [t["flush_volumes_vector"][0]] * (len(t["flush_volumes_vector"]) // nf_t * nf if len(t["flush_volumes_vector"]) % nf_t == 0 else 2 * nf)

# user's process changes (+ a few keys Bambu does not list as diffs)
d = b.get("different_settings_to_system") or [""]
proc = [k for k in (d[0] if d else "").split(";") if k] + ["layer_height", "precise_z_height"]
skip_noz = noz != src_noz
copied = []
for k in dict.fromkeys(proc):
    if k not in b or k not in t: continue
    if skip_noz and ("line_width" in k or k in ("layer_height", "initial_layer_print_height")):
        warn.append("nozzle %s -> %s: not copying %s=%s (template value kept)" % (src_noz, noz, k, b[k])); continue
    sv = b[k]; sv = sv[0] if isinstance(sv, list) and sv else sv
    if k == "layer_height":
        mx = t.get("max_layer_height", ["9"]); mx = float(mx[0] if isinstance(mx, list) else mx)
        if float(sv) > mx:
            warn.append("layer_height %s > %s max for %s nozzle: using template %s" % (sv, mx, noz, t[k])); continue
    out[k] = [sv] * len(t[k]) if isinstance(t[k], list) else sv; copied.append(k)
# per-filament user changes
fdiff = [""] * nf
for i in range(nf):
    keys = [k for k in (d[1 + i] if len(d) > 1 + i else "").split(";") if k]
    for k in keys:
        if k not in t or not isinstance(t[k], list) or not isinstance(b.get(k), list): continue
        sv = b[k][i * NVs] if len(b[k]) == nf * NVs else b[k][i] if len(b[k]) == nf else None
        if sv is None: continue
        if len(t[k]) == nf_t * NV: out[k][i * NV:(i + 1) * NV] = [sv] * NV
        elif len(t[k]) == nf_t: out[k][i] = sv
    fdiff[i] = ";".join(keys)
out["different_settings_to_system"] = [";".join(sorted(set(copied) - {"layer_height", "precise_z_height"}))] + fdiff + [""]

# ---- layout ----
def bed_of(c):
    pts = [tuple(map(float, s.split("x"))) for s in c["printable_area"]]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return max(xs) - min(xs), max(ys) - min(ys)
def rects(c):
    ex = c.get("bed_exclude_area") or []
    if not ex: return []
    pts = [tuple(map(float, s.split("x"))) for s in ex]
    return [(min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))]
BWs, BHs = bed_of(b); BW, BH = bed_of(t)
EXC = rects(t)
# X2D: the right nozzle (extruder 2) cannot reach x < 20.5; keep parts inside the area every extruder reaches
XMIN = 0.0
for s in t.get("extruder_printable_area", []):
    XMIN = max(XMIN, min(float(p.split("x")[0]) for p in s.split(",")))
TW = float(t.get("prime_tower_width", 35)); TD = TW            # tower footprint approx (square)
GAP, MARGIN = 15.0, 2.0
ms = zs.read("Metadata/model_settings.config").decode("utf-8")
plates = tc.plates(ms); wp = tc.world_parts(zs); objs = tc.objects_cfg(ms)
main = zs.read("3D/3dmodel.model").decode("utf-8")
def plate_exts(ids):
    e = set()
    for oid in ids:
        o = objs.get(oid, {"meta": {}, "parts": []})
        e.add(o["meta"].get("extruder", "1")); e |= {p["meta"]["extruder"] for p in o["parts"] if "extruder" in p["meta"]}
        if any(p[3]["paint_color"] for p in wp.get(oid, [])): e.add("painted")
    return e
box = {}
for oid in wp:
    V = np.vstack([p[1] for p in wp[oid]])[:, :2]; box[oid] = (V.min(0), V.max(0))
usable_w, usable_h = BW - XMIN - 2 * MARGIN, BH - 2 * MARGIN
PACK_GAP = 10.0

def shelf_pack(ids, W, H):
    """Pack object bboxes into bins W x H (rows, tallest first). Returns [(w, h, {oid: (x, y)})] or None."""
    bins, cur, x, y, rowh = [], {}, 0.0, 0.0, 0.0
    for oid in sorted(ids, key=lambda o: -(box[o][1] - box[o][0])[1]):
        w, h = box[oid][1] - box[oid][0]
        if w > W or h > H: return None
        if x > 0 and x + w > W: x, y, rowh = 0.0, y + rowh + PACK_GAP, 0.0
        if y + h > H: bins.append(cur); cur, x, y, rowh = {}, 0.0, 0.0, 0.0
        cur[oid] = (x, y); x += w + PACK_GAP; rowh = max(rowh, h)
    bins.append(cur)
    res = []
    for bn in bins:
        bw = max(px + (box[o][1] - box[o][0])[0] for o, (px, _) in bn.items())
        bh = max(py + (box[o][1] - box[o][0])[1] for o, (_, py) in bn.items())
        res.append((bw, bh, bn))
    return res

# new plates: (name, {oid: (rel x, rel y)}, w, h, multi)
newp, repacked = [], False
for pn, pname, ids in plates:
    ids = [o for o in ids if o in wp]
    if not ids: continue
    lo = np.min([box[o][0] for o in ids], 0); hi = np.max([box[o][1] for o in ids], 0); w, h = hi - lo
    multi = len(plate_exts(ids)) > 1
    if w <= usable_w and h <= usable_h:
        newp.append((pname, {o: tuple(box[o][0] - lo) for o in ids}, w, h, multi)); continue
    if not a.repack:
        fail.append("plate %d: parts %.0fx%.0f mm do not fit the %s bed (%.0fx%.0f usable): ASK the user, then add --repack "
                    "(packs the parts onto more plates)" % (pn, w, h, a.printer, usable_w, usable_h)); continue
    W = usable_w - ((TW + GAP) if multi else 0)
    bins = shelf_pack(ids, W, usable_h)
    if bins is None:
        fail.append("plate %d: a part is bigger than the %s bed: ASK the user (cut or scale)" % (pn, a.printer)); continue
    repacked = True
    for k, (bw, bh, bn) in enumerate(bins):
        newp.append(("%s%s" % (pname, " %d of %d" % (k + 1, len(bins)) if pname and len(bins) > 1 else ""), bn, bw, bh, multi))
    print("plate %d: %.0fx%.0f mm too big -> repacked onto %d plate(s)" % (pn, w, h, len(bins)))

# AMS limit: filaments a plate really uses (object/part filament + painted colours) must fit the printer's AMS.
# Never drop or remap colours here: stop and ASK (merge colours in Bambu Studio, or use a printer with more slots).
AMS_MAX = {"A1mini": 4, "A1": 4, "X2D": 8}
amax = AMS_MAX.get(a.printer.replace(" ", ""))
if amax:
    pp = tc.painted_parts(zs); over = []; alluse = set()
    for pn, pname, ids in plates:
        used = set()
        for oid in ids:
            o = objs.get(oid, {"meta": {}, "parts": []}); own = int(o["meta"].get("extruder", "1")); used.add(own)
            used |= {int(q["meta"]["extruder"]) for q in o["parts"] if "extruder" in q["meta"]}
            for _, _, codes in pp.get(oid, []):
                for code in set(codes):
                    if code: used |= {own if s_ == 0 else s_ for s_ in tc.paint_states(code)}
        alluse |= used
        if len(used) > amax: over.append((pn, sorted(used)))
    col = lambda i: "%d %s" % (i, b["filament_colour"][i - 1] if i <= nf else "?")
    for pn, u in over:
        if a.manual_swap and len(u) == amax + 1:
            warn.append("plate %d uses %d filaments (%s), %s AMS holds %d: manual swap (user rule): pause at the layer where the extra colour starts and swap the spool by hand"
                        % (pn, len(u), ", ".join(col(i) for i in u), a.printer, amax)); continue
        fail.append("plate %d uses %d filaments (%s) but the %s AMS holds %d: ASK the user which colours to merge "
                    "(merge in Bambu Studio, save a new 3mf, plan that file) or print on X2D. Do not drop or remap colours."
                    % (pn, len(u), ", ".join(col(i) for i in u), a.printer, amax))
    if not over and len(alluse) > amax:
        warn.append("file uses %d filaments in total (%s); each plate fits the %d-slot AMS: load the right spools per plate"
                    % (len(alluse), ", ".join(col(i) for i in sorted(alluse)), amax))
    elif not over and max(alluse) > amax:
        warn.append("filament slot(s) %s are above %d: map them to AMS slots when sending the print"
                    % (",".join(str(i) for i in sorted(alluse) if i > amax), amax))

npl = len(newp); COLS = math.ceil(math.sqrt(npl))
wx = [str(t["wipe_tower_x"][0])] * npl; wy = [str(t["wipe_tower_y"][0])] * npl
delta = {}
for i, (pname, rel, w, h, multi) in enumerate(newp):
    col, row = i % COLS, i // COLS; nx, ny = col * BW * 1.2, -row * BH * 1.2
    x0, y0 = XMIN + (BW - XMIN - w) / 2, (BH - h) / 2              # centered group
    if multi and w + GAP + TW <= usable_w:                          # tower right of the parts
        x0 = XMIN + (BW - XMIN - (w + GAP + TW)) / 2
        wx[i] = "%g" % round(x0 + w + GAP, 2); wy[i] = "%g" % round((BH - TD) / 2, 2)
    elif multi and h + GAP + TD <= usable_h:                        # tower behind the parts
        y0 = (BH - (h + GAP + TD)) / 2
        wx[i] = "%g" % round(XMIN + (BW - XMIN - TW) / 2, 2); wy[i] = "%g" % round(y0 + h + GAP, 2)
    elif multi:
        warn.append("plate %d: no room for the prime tower beside the parts; place it by hand in Bambu" % (i + 1))
    for (ex0, ey0, ex1, ey1) in EXC:                                # P1S front-left exclusion zone
        if x0 < ex1 + MARGIN and y0 < ey1 + MARGIN: x0 = max(x0, ex1 + MARGIN)
    for oid, (rx, ry) in rel.items():
        delta[oid] = (nx + x0 + rx - box[oid][0][0], ny + y0 + ry - box[oid][0][1])
    print("plate %d: %.0fx%.0f mm, %d part(s) %s-> x %.0f..%.0f y %.0f..%.0f%s" % (
        i + 1, w, h, len(rel), "multi-colour " if multi else "", x0, x0 + w, y0, y0 + h,
        " | tower (%s,%s)" % (wx[i], wy[i]) if multi else ""))
out["wipe_tower_x"] = wx; out["wipe_tower_y"] = wy

def fix_item(m):
    oid, tr = m.group(1), m.group(2)
    if oid not in delta: return m.group(0)
    v = tr.split(); dx, dy = delta[oid]
    v[9] = "%.6f" % (float(v[9]) + dx); v[10] = "%.6f" % (float(v[10]) + dy)
    return m.group(0).replace(tr, " ".join(v))
main2 = re.sub(r'<item objectid="(\d+)"[^>]*?transform="([^"]+)"', fix_item, main)

# plate blocks: per-plate filament maps must match the new filament count / extruder count
tmulti = len(t.get("nozzle_diameter", [])) > 1
fmaps = '<metadata key="filament_maps" value="%s"/>' % " ".join(["1"] * nf)
if not repacked:
    def fix_plate(m):
        blk = re.sub(r'\s*<metadata key="filament_(maps|volume_maps)" value="[^"]*"/>', "", m.group(0))
        return blk.replace('<metadata key="locked"', fmaps + '\n    <metadata key="locked"', 1) if tmulti else blk
    ms2 = re.sub(r"<plate>.*?</plate>", fix_plate, ms, flags=re.S)
else:      # rebuild every plate block; old thumbnails no longer match (Bambu redraws them on save)
    inst = {re.search(r'key="object_id" value="(\d+)"', mi).group(1): mi
            for mi in re.findall(r"<model_instance>.*?</model_instance>", ms, flags=re.S)}
    blocks = []
    for i, (pname, rel, w, h, multi) in enumerate(newp):
        blocks.append('<plate>\n    <metadata key="plater_id" value="%d"/>\n    <metadata key="plater_name" value="%s"/>\n'
                      '    <metadata key="locked" value="false"/>\n    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
                      % (i + 1, pname) + ("    " + fmaps + "\n" if tmulti else "")
                      + "".join("    " + inst[o] + "\n" for o in rel) + "  </plate>")
    first = ms.index("<plate>"); last = ms.rindex("</plate>") + len("</plate>")
    ms2 = ms[:first] + "\n  ".join(blocks) + ms[last:]

if fail:
    print("\n".join("FAIL " + f for f in fail)); print("\n".join("WARN " + w for w in warn)); sys.exit(1)
rep = {"Metadata/project_settings.config": json.dumps(out, indent=4).encode("utf-8"),
       "3D/3dmodel.model": main2.encode("utf-8"), "Metadata/model_settings.config": ms2.encode("utf-8")}
with zipfile.ZipFile(a.dst, "w", zipfile.ZIP_DEFLATED) as zo:
    for it in zs.infolist():
        if re.search(r"\.gcode(\.md5)?$|\.md5$|^Metadata/plate_\d+\.json$|^Metadata/slice_info\.config$", it.filename): continue
        if repacked and re.search(r"^Metadata/(plate|plate_no_light|top|pick)_\d+(_small)?\.png$", it.filename): continue
        zo.writestr(it.filename, rep.get(it.filename, zs.read(it.filename)))
print("source  : %s | nozzle %s | %d filaments" % (b.get("printer_settings_id"), src_noz, nf))
print("target  : %s | %s | bed %s (template %s)" % (t["printer_settings_id"], t["print_settings_id"], t.get("curr_bed_type"), os.path.basename(T["source"])))
print("filament: " + ", ".join("%d %s %s" % (i + 1, out["filament_settings_id"][i], out["filament_colour"][i]) for i in range(nf)))
print("kept process changes:", ", ".join(copied) or "-")
import collections
grp = collections.OrderedDict()
for w in warn:
    m = re.match(r"filament (\d+) (.*)", w)
    key = re.sub(r"filament \d+ ", "filament N ", w) if m else w
    grp.setdefault(re.sub(r"'[^']*' ", "", key), []).append(m.group(1) if m else "")
for k, ids in grp.items(): print("WARN " + (k.replace("filament N", "filaments " + ",".join(ids)) if ids[0] else k))
print("wrote", a.dst)
