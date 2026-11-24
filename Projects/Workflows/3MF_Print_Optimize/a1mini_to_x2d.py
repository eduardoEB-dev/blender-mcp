# python -I a1mini_to_x2d.py <a1mini.3mf> <x2d template.3mf> <out.3mf> <workflow dir>
# A1 mini -> X2D: printer/process/filament profiles from X2D template (PLA Basic X2D for every slot,
# source colors + flush matrix kept, both nozzle blocks), user's process diffs + precise Z kept,
# object overrides/meshes/paint/custom gcode untouched, plates re-gridded (A1 stride 216 -> X2D 307),
# multi-color plates: parts left, prime tower right.
import sys, json, re, zipfile, math
src, tpl, dst, wf = sys.argv[1:5]
sys.path.insert(0, wf)
import numpy as np, tmf_common as tc

zs = zipfile.ZipFile(src); zt = zipfile.ZipFile(tpl)
b = json.loads(zs.read('Metadata/project_settings.config'))
a = json.loads(zt.read('Metadata/project_settings.config'))
nf_t = len(a['filament_colour']); nf = len(b['filament_colour'])
NV = len(a['filament_extruder_variant']) // nf_t          # variants per filament (6 on X2D)
out = dict(a)
skip = {'wipe_tower_x', 'wipe_tower_y', 'different_settings_to_system', 'flush_volumes_matrix', 'flush_volumes_vector'}
f1, fv = [], []
for k, v in a.items():
    if k in skip or not isinstance(v, list): continue
    if len(v) == nf_t: out[k] = [v[0]] * nf; f1.append(k)
    elif len(v) == nf_t * NV: out[k] = v[:NV] * nf; fv.append(k)
out['filament_colour'] = list(b['filament_colour'])
out['filament_self_index'] = [str(i + 1) for i in range(nf) for _ in range(NV)]
out['filament_map'] = ['1'] * nf
nb = len(a['flush_volumes_matrix']) // (nf_t * nf_t)       # nozzle blocks
out['flush_volumes_matrix'] = list(b['flush_volumes_matrix'][:nf * nf]) * nb
out['flush_volumes_vector'] = ['140'] * (2 * nf)
diff = [k for k in b['different_settings_to_system'][0].split(';') if k] + ['layer_height', 'precise_z_height']
for k in diff:
    if k not in b: continue
    out[k] = ([b[k][0]] * len(a[k]) if isinstance(a.get(k), list) else b[k][0]) if isinstance(b[k], list) else b[k]
out['different_settings_to_system'] = [';'.join(sorted(set(diff)))] + [''] * nf + ['']
print(f'filament keys: {len(f1)} x1, {len(fv)} x{NV} | nozzle flush blocks {nb}')

# layout
ms = zs.read('Metadata/model_settings.config').decode()
plates = tc.plates(ms)
wp = tc.world_parts(zs)
main = zs.read('3D/3dmodel.model').decode()
SA, SX, BED, TW = 180 * 1.2, 256 * 1.2, 256, a.get('prime_tower_width', 60)
TW = float(TW[0] if isinstance(TW, list) else TW)
npl = len(plates); COLS = math.ceil(math.sqrt(npl))  # Bambu plate grid
wx = [str(a['wipe_tower_x'][0])] * npl; wy = [str(a['wipe_tower_y'][0])] * npl
shift = {}
for pn, name, ids in plates:
    i = pn - 1; col, row = i % COLS, i // COLS
    ox, oy = col * SA, -row * SA; nx, ny = col * SX, -row * SX
    pts = np.concatenate([p[1] for oid in ids for p in wp[oid]])[:, :2] - (ox, oy)
    lo, hi = pts.min(0), pts.max(0); w, h = hi - lo
    assert lo.min() > -1 and hi.max() < 181, (pn, lo, hi)     # really on A1 plate pn
    paint = any(p[3]['paint_color'] for oid in ids for p in wp[oid])
    exts = {re.search(r'key="extruder" value="(\d+)"', ms[ms.find(f'<object id="{oid}">'):]).group(1) for oid in ids}
    multi = paint or len(exts) > 1
    if multi:
        x0 = (BED - (w + 25 + TW)) / 2; tx = x0 - lo[0]
        wx[i] = f'{x0 + w + 25:g}'; wy[i] = f'{(BED - 120) / 2:g}'
    else:
        tx = (BED - w) / 2 - lo[0]
    ty = (BED - h) / 2 - lo[1]
    for oid in ids: shift[oid] = (nx + tx, ny + ty, ox, oy)
    print(f'plate {pn} {name!r}: {w:.1f}x{h:.1f} multi={multi} tower=({wx[i]},{wy[i]})')
out['wipe_tower_x'] = wx; out['wipe_tower_y'] = wy

def fix_item(m):
    oid, t = m.group(1), m.group(2)
    v = t.split(); nx, ny, ox, oy = shift[oid]
    v[9] = f'{float(v[9]) - ox + nx:.6f}'; v[10] = f'{float(v[10]) - oy + ny:.6f}'
    return m.group(0).replace(t, ' '.join(v))
main2 = re.sub(r'<item objectid="(\d+)"[^>]*?transform="([^"]+)"', fix_item, main)

rep = {'Metadata/project_settings.config': json.dumps(out, indent=4).encode(), '3D/3dmodel.model': main2.encode()}
with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as zo:
    for it in zs.infolist():
        if re.fullmatch(r'Metadata/plate_\d+\.json|Metadata/plate_\d+\.gcode.*', it.filename): continue  # A1 slice data
        data = rep.get(it.filename, zs.read(it.filename))
        zo.writestr(it.filename, data, compress_type=it.compress_type, compresslevel=9)
print('wrote', dst)
