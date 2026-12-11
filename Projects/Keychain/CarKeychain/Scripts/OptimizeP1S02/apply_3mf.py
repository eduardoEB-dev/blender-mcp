# Apply a settings plan (from analyze_3mf.py, reviewed) to a COPY of a Bambu Studio 3mf.
# python -I apply_3mf.py <plan.json> [<dst.3mf>]
# Per-object overrides -> Metadata/model_settings.config; plan "global" -> project_settings.config.
# Geometry, paint, plates, thumbnails untouched; stale sliced gcode removed. Verifies the result.
import sys, os, re, json, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tmf_common import objects_cfg

ENUMS = {"seam_position": {"aligned", "nearest", "back", "random"},
         "seam_slope_type": {"none", "external", "all"},
         "wall_sequence": {"inner wall/outer wall", "outer wall/inner wall", "inner-outer-inner wall"},
         "support_type": {"normal(auto)", "tree(auto)", "normal(manual)", "tree(manual)"},
         "brim_type": {"auto_brim", "outer_only", "inner_only", "outer_and_inner", "brim_ears", "no_brim"},
         "ironing_type": {"no ironing", "top", "topmost", "solid"},
         "top_surface_pattern": {"monotonic", "monotonicline", "concentric", "zig-zag", "alignedrectilinear",
                                 "hilbertcurve", "archimedeanchords", "octagramspiral"}}
GLOBAL_ONLY = {"precise_z_height", "outer_wall_speed", "outer_wall_acceleration", "print_sequence"}

plan = json.load(open(sys.argv[1], encoding="utf-8"))
src = plan["source"]
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + "_optimized.3mf"
if os.path.abspath(dst) == os.path.abspath(src): sys.exit("refusing to overwrite the source 3mf")

zin = zipfile.ZipFile(src)
cfg = json.loads(zin.read("Metadata/project_settings.config"))
ms = zin.read("Metadata/model_settings.config").decode("utf-8")
err = []
def check(k, v, scope):
    if k not in cfg: err.append("%s: unknown setting '%s'" % (scope, k))
    elif v.startswith("["):                                  # per-filament list (e.g. capped nozzle temps)
        if scope != "global" or not isinstance(cfg[k], list) or len(json.loads(v.replace("'", '"'))) != len(cfg[k]):
            err.append("%s: list value for '%s' must be global and match its length %s" % (scope, k, len(cfg[k]) if isinstance(cfg[k], list) else "-"))
    elif k in ENUMS and v not in ENUMS[k]: err.append("%s: %s='%s' not in %s" % (scope, k, v, sorted(ENUMS[k])))
    elif scope != "global" and (k in GLOBAL_ONLY or isinstance(cfg[k], list)):
        err.append("%s: '%s' is global/per-extruder only - put it in plan['global']" % (scope, k))
for oid, o in plan["objects"].items():
    for k, v in o["set"].items(): check(k, str(v), "object %s" % oid)
for k, v in plan["global"].items(): check(k, str(v), "global")
if err: sys.exit("plan errors:\n  " + "\n  ".join(err))

# ---- per-object overrides ----
for oid, o in plan["objects"].items():
    if not o["set"]: continue
    m = re.search(r'(<object id="%s">)(.*?)(\s*<metadata face_count|\s*<part )' % oid, ms, re.S)
    if not m: sys.exit("object %s not found in model_settings.config" % oid)
    head = m.group(2)
    for k, v in o["set"].items():
        pat = r'(<metadata key="%s" value=")[^"]*("/>)' % re.escape(k)
        if re.search(pat, head): head = re.sub(pat, lambda mm: mm.group(1) + str(v) + mm.group(2), head)
        else: head += '\n    <metadata key="%s" value="%s"/>' % (k, v)
    ms = ms[:m.start(2)] + head + ms[m.end(2):]
# ---- globals ----
nfil = len(cfg.get("filament_type", []))
fil_keys = set()
for k, v in plan["global"].items():
    if isinstance(v, list): cfg[k] = [str(x) for x in v]; fil_keys.add(k)
    else: cfg[k] = [str(v)] * len(cfg[k]) if isinstance(cfg[k], list) else str(v)
d = cfg.get("different_settings_to_system")
if plan["global"] and isinstance(d, list) and d:
    d[0] = ";".join(sorted(set(x for x in d[0].split(";") if x) | (set(plan["global"]) - fil_keys)))
    for i in range(1, min(1 + nfil, len(d))):                 # filament slots: mark per-filament changes there
        if fil_keys: d[i] = ";".join(sorted(set(x for x in d[i].split(";") if x) | fil_keys))

drop = [i.filename for i in zin.infolist() if re.search(r"\.gcode(\.md5)?$|\.md5$", i.filename)]
zout = zipfile.ZipFile(dst, "w")
for it in zin.infolist():
    if it.filename in drop: continue
    data = (ms.encode("utf-8") if it.filename == "Metadata/model_settings.config" else
            json.dumps(cfg, indent=4).encode("utf-8") if it.filename == "Metadata/project_settings.config" and plan["global"]
            else zin.read(it.filename))
    zi = zipfile.ZipInfo(it.filename, it.date_time); zi.external_attr = it.external_attr   # fresh info: source stays readable
    zout.writestr(zi, data, compress_type=it.compress_type)
zout.close()

# ---- verify ----
z2 = zipfile.ZipFile(dst)
bad = z2.testzip()
objs = objects_cfg(z2.read("Metadata/model_settings.config").decode("utf-8"))
cfg2 = json.loads(z2.read("Metadata/project_settings.config"))
miss = [(oid, k) for oid, o in plan["objects"].items() for k, v in o["set"].items()
        if objs.get(oid, {}).get("meta", {}).get(k) != str(v)]
miss += [("global", k) for k, v in plan["global"].items()
         if (cfg2[k] != [str(x) for x in v] if isinstance(v, list) else
             (cfg2[k][0] if isinstance(cfg2[k], list) else cfg2[k]) != str(v))]
same = all(zin.read(n) == z2.read(n) for n in z2.namelist()
           if n not in ("Metadata/model_settings.config", "Metadata/project_settings.config"))
print("written :", dst)
print("zip ok  :", bad is None, "| entries", len(z2.infolist()), "(source", len(zin.infolist()), "- dropped gcode", len(drop), ")")
print("settings:", "all applied" if not miss else "MISSING %s" % miss)
print("geometry/paint/thumbnails unchanged:", same)
for oid, o in plan["objects"].items():
    if o["set"]: print("  [%s] %s: %s" % (oid, o["name"], ", ".join("%s=%s" % kv for kv in o["set"].items())))
if plan["global"]: print("  global:", {k: (sorted(set(v), key=v.index) if isinstance(v, list) else v) for k, v in plan["global"].items()})
