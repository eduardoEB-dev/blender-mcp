# python -I build_a1.py <x2d.3mf> <a1 template.3mf> <out.3mf> <workflow dir>
# X2D -> A1 mini: printer/filament profiles from template, 5 PLA Basic slots with source colors,
# user's process diffs kept, plates re-gridded to 180 bed (stride 216), prime tower right of parts.
import sys, json, re, zipfile, math
src, tpl, dst, wf = sys.argv[1:5]
sys.path.insert(0, wf)
import numpy as np, tmf_common as tc

zs = zipfile.ZipFile(src); zt = zipfile.ZipFile(tpl)
b = json.loads(zs.read('Metadata/project_settings.config'))
a = json.loads(zt.read('Metadata/project_settings.config'))
nf_t = len(a['filament_colour']); nf = len(b['filament_colour'])
out = dict(a)
# per-filament lists (len 4 in A1 template, len 5 or 30 in X2D)
fkeys = [k for k, v in a.items() if isinstance(v, list) and len(v) == nf_t and isinstance(b.get(k), list) and len(b[k]) in (nf, nf * 6)]
basic = a['filament_settings_id'].index('Bambu PLA Basic @BBL A1M')
for k in fkeys: out[k] = [a[k][basic]] * nf
out['filament_colour'] = list(b['filament_colour'])
out['filament_self_index'] = [str(i + 1) for i in range(nf)]
out['filament_map'] = ['1'] * nf
if 'flush_volumes_vector' in a: out['flush_volumes_vector'] = ['140'] * (2 * nf)
out['flush_volumes_matrix'] = b['flush_volumes_matrix'][:nf * nf]      # nozzle 1 block of X2D
diff = b['different_settings_to_system'][0].split(';') + ['layer_height']
for k in diff: out[k] = b[k] if not isinstance(b[k], list) else [b[k][0]] * len(a[k]) if isinstance(a[k], list) else b[k][0]
out['different_settings_to_system'] = [';'.join(sorted(set(diff)))] + [''] * nf + ['']
odd = [k for k, v in a.items() if isinstance(v, list) and len(v) == nf_t and k not in fkeys]
print('filament keys', len(fkeys), '| other len-4 lists left as template:', odd)

# layout
ms = zs.read('Metadata/model_settings.config').decode()
plates = tc.plates(ms)
wp = tc.world_parts(zs)
main = zs.read('3D/3dmodel.model').decode()
SX, SA, BED = 256 * 1.2, 180 * 1.2, 180
npl = len(plates); COLS = math.ceil(math.sqrt(npl))  # Bambu plate grid
wx = list(a['wipe_tower_x'])[:1] * npl; wy = list(a['wipe_tower_y'])[:1] * npl
shift = {}
for pn, name, ids in plates:
    i = pn - 1; col, row = i % COLS, i // COLS
    ox, oy = col * SX, -row * SX; nx, ny = col * SA, -row * SA
    pts = np.concatenate([p[1] for oid in ids for p in wp[oid]])[:, :2] - (ox, oy)
    lo, hi = pts.min(0), pts.max(0); w, h = hi - lo
    paint = any(p[3]['paint_color'] for oid in ids for p in wp[oid])
    exts = {re.search(r'key="extruder" value="(\d+)"', ms[ms.find(f'<object id="{oid}">'):]).group(1) for oid in ids}
    multi = paint or len(exts) > 1
    if multi:
        tx = 8 - lo[0]; tower_x = 8 + w + 15
        assert tower_x + 35 <= BED - 3, (pn, w)
        wx[i] = f'{tower_x:g}'; wy[i] = '60'
    else:
        tx = (BED - w) / 2 - lo[0]
    ty = (BED - h) / 2 - lo[1]
    assert w <= BED and h <= BED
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
        data = rep.get(it.filename, zs.read(it.filename))
        zo.writestr(it.filename, data, compress_type=it.compress_type, compresslevel=9)
print('wrote', dst)
