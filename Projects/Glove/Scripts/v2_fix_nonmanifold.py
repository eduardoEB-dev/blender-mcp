"""Remove leftover 2-tri flap from glove meshes in a 3mf. Writes a copy, source untouched, other tris + paint unchanged.
Usage: python v2_fix_nonmanifold.py SRC.3mf DST.3mf  (run from Projects/Glove)"""
import re, sys, zipfile, numpy as np
SRC, DST = sys.argv[1:3]
TRI = re.compile(r'[ \t]*<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"[^\n]*\n')
z = zipfile.ZipFile(SRC); new = {}; removed = 0


def bad_edges(T):
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True); return u[c != 2], c[c != 2]


for n in ('3D/Objects/object_1.model', '3D/Objects/object_6.model'):
    s = z.read(n).decode()
    ms = list(TRI.finditer(s)); T = np.array([m.groups() for m in ms], int)
    u, c = bad_edges(T); assert sorted(c) == [1, 1, 3, 3], c
    open_e = {tuple(x) for x in u[c == 1]}
    # flap = tris owning an open edge
    kill = [i for i, t in enumerate(T) if any(tuple(sorted((t[a], t[b]))) in open_e for a, b in ((0, 1), (1, 2), (2, 0)))]
    assert len(kill) == 2 and not any('paint_color' in ms[i].group(0) for i in kill)
    for i in reversed(kill): s = s[:ms[i].start()] + s[ms[i].end():]
    k = np.delete(T, kill, 0); assert len(bad_edges(k)[0]) == 0 and len(k) == len(T) - 2
    assert s.count('paint_color') == z.read(n).decode().count('paint_color')
    new[n] = s.encode(); removed += 2; print(n, 'tris', len(T), '->', len(k), 'paint', s.count('paint_color'))
cfg = z.read('Metadata/model_settings.config').decode()
cfg, c = re.subn(r'face_count="98246"', 'face_count="98244"', cfg); print('cfg counts', c)
new['Metadata/model_settings.config'] = cfg.encode()
with zipfile.ZipFile(DST, 'w', zipfile.ZIP_DEFLATED) as w:
    for i in z.infolist(): w.writestr(i.filename, new.get(i.filename, z.read(i.filename)))
print('wrote', DST)
