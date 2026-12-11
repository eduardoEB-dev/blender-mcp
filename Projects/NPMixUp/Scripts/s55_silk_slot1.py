"""55 % globes: slot 1 (Neon City) = Bambu PLA Silk (system profile), bed Textured PEI; other slots stay PLA Basic. Copy of nameplate_finish.py for slot 1.
python -I nameplate_finish.py <optimized.3mf> <plan.json> <"@BBL A1M"|"@BBL X2D 0.4 nozzle">  then apply_3mf.py <plan.json> <dst>, check_3mf.py <dst>."""
import sys, os, json, zipfile, glob
SRC, OUT, SUF = sys.argv[1:4]; R = os.path.join(os.environ["APPDATA"], "BambuStudio", "system", "BBL", "filament")
idx = {os.path.basename(p)[:-5]: p for p in glob.glob(R + "/**/*.json", recursive=True)}
def flat(n):
    j = json.load(open(idx[n], encoding="utf-8")); d = flat(j["inherits"]) if j.get("inherits") else {}
    for inc in j.get("include", []) or []: d.update(flat(inc))
    d.update(j); return d
c = json.loads(zipfile.ZipFile(SRC).read("Metadata/project_settings.config")); nf = len(c["filament_colour"]); SK = {"filament_colour", "filament_map", "additional_cooling_fan_speed", "first_x_layer_fan_speed"}   # last two = X2D aux fans, house rule OFF
def slot_vals(prof, k):
    nv = len(c[k]) // nf; v = prof[k] if isinstance(prof[k], list) else [prof[k]]
    return v if len(v) == nv else v * nv if len(v) == 1 else None
def keys(prof): return [k for k in prof if k in c and isinstance(c[k], list) and k not in SK and (k in FK or k.startswith("filament_")) and len(c[k]) and len(c[k]) % nf == 0]
FK = set(json.load(open("G:/Blender/blender-mcp/Projects/Workflows/3MF_Print_Optimize/templates/filament_keys.json")))
basic, silk = flat("Bambu PLA Basic " + SUF), flat("Bambu PLA Silk " + SUF)
bad = [(k, c[k][:len(c[k]) // nf], slot_vals(basic, k)) for k in keys(basic) if slot_vals(basic, k) != c[k][:len(c[k]) // nf]]
print("sanity: PLA Basic profile vs slot 1, differing keys:", bad)
g = {"reduce_crossing_wall": "1", "curr_bed_type": "Textured PEI Plate"}; ch = []
for k in keys(silk):
    v = slot_vals(silk, k); nv = len(c[k]) // nf
    if v is None: print("SKIP length", k, len(silk[k]), nv); continue
    n = list(c[k]); n[:nv] = [str(x) for x in v]
    if n != c[k]: g[k] = n; ch.append((k, c[k][0], v[0]))
nv = len(c["nozzle_temperature"]) // nf; t = g.get("nozzle_temperature", list(c["nozzle_temperature"]))
g["nozzle_temperature"] = t
k = "filament_tower_interface_print_temp"
pass
n = list(c["filament_settings_id"]); n[0] = "Bambu PLA Silk " + SUF; g["filament_settings_id"] = n
if "filament_ids" in c and silk.get("filament_id"): n = list(c["filament_ids"]); n[0] = silk["filament_id"]; g["filament_ids"] = n
print("slot 2 changes:", ch); print({k: g.get(k, c.get(k)) for k in ("nozzle_temperature", "nozzle_temperature_initial_layer", "textured_plate_temp", "filament_settings_id", "filament_ids", "filament_type")})
json.dump({"source": SRC, "use": "decorative", "global": g, "objects": {}}, open(OUT, "w"), indent=1)
