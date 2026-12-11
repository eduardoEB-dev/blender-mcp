# 3-way per-triangle merge: tris where theirs != base -> take theirs into main (in place).
# usage: merge3.py <main.3mf> <theirs.3mf> <base.3mf> [base_sel.npy:code ...]  (base patched in memory)
import sys, zipfile, re, os, numpy as np
name='3D/Objects/object_1.model'
def tris(f):
    m=zipfile.ZipFile(f).read(name).decode().split('<triangle '); return m[0], m[1:]
pc=re.compile(r'paint_color="([^"]*)"')
def col(t): r=pc.search(t); return r.group(1) if r else ''
main, theirs, base = sys.argv[1:4]
_, T=tris(theirs); _, B=tris(base); bc=[col(t) for t in B]
for arg in sys.argv[4:]:
    p,code=arg.split(':')
    for i in np.load(p).tolist(): bc[i]=code
zi=zipfile.ZipFile(main); items=[(it,zi.read(it.filename)) for it in zi.infolist()]; zi.close()
m=dict((it.filename,d) for it,d in items)[name].decode().split('<triangle '); head,M=m[0],m[1:]
assert len(M)==len(T)==len(B)
n=0; conflict=0
for i in range(len(M)):
    tc=col(T[i])
    if tc!=bc[i]:
        if col(M[i])!=bc[i] and col(M[i])!=tc: conflict+=1
        M[i]=re.sub(r'(\s*/>)',(r' paint_color="%s"\1'%tc) if tc else r'\1',re.sub(r'\s*paint_color="[^"]*"','',M[i],count=1),count=1); n+=1
out=(head+''.join('<triangle '+t for t in M)).encode()
with zipfile.ZipFile(main+'.tmp','w',zipfile.ZIP_DEFLATED) as zo:
    for it,d in items: zo.writestr(it, out if it.filename==name else d)
os.replace(main+'.tmp',main); print('merged',n,'tris; conflicts (both edited, theirs won):',conflict)
