# usage: python -I apply_paint.py <main.3mf> <sel.npy> <code>   (in-place; Bambu-saved 3mf)
import sys, zipfile, re, os, numpy as np
f, selp, code = sys.argv[1:4]
sel = np.load(selp).tolist()
zi = zipfile.ZipFile(f); items = [(it, zi.read(it.filename)) for it in zi.infolist()]; zi.close()
name = '3D/Objects/object_1.model'
m = dict((it.filename, d) for it, d in items)[name].decode()
parts = m.split('<triangle '); head, tris = parts[0], parts[1:]
pat = re.compile(r'\s*paint_color="[^"]*"')
for i in sel:
    tris[i] = re.sub(r'(\s*/>)', r' paint_color="%s"\1' % code, pat.sub('', tris[i], count=1), count=1)
m2 = (head + ''.join('<triangle ' + t for t in tris)).encode()
tmp = f + '.tmp'
with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
    for it, d in items: zo.writestr(it, m2 if it.filename == name else d)
os.replace(tmp, f); print('painted', len(sel), 'tris ->', code)
