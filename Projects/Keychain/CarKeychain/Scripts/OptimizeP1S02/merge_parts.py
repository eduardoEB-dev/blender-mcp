# Merge single-part objects into a target object as extra parts (e.g. color inlay skins cut from a head -> one multi-part
# object), placed by their STL source offsets (= the shared Blender export frame). Merged objects leave their plates.
# python -I merge_parts.py <src.3mf> <dst.3mf> "<target id>:<id>,<id>;..."   (part keeps its own extruder)
import zipfile, re, sys
src, dst, spec = sys.argv[1], sys.argv[2], sys.argv[3]
z = zipfile.ZipFile(src)
main = z.read("3D/3dmodel.model").decode(); ms = z.read("Metadata/model_settings.config").decode()
rels = z.read("3D/_rels/3dmodel.model.rels").decode()
files, drop = {}, set()
def read(p): return files[p] if p in files else z.read(p).decode()
def meta(blk, k): return re.search(r'<metadata key="%s" value="([^"]*)"/>' % k, blk).group(1)
def off(blk): return [float(meta(blk, "source_offset_" + a)) for a in "xyz"]
for grp in spec.split(";"):
    tid, ids = grp.split(":"); ids = ids.split(",")
    tobj = re.search(r'<object id="%s"[^>]*>\s*<components>.*?</components>\s*</object>' % tid, main, re.S).group(0)
    tpath = re.search(r'p:path="/([^"]+)"', tobj).group(1)
    tblk = re.search(r'<object id="%s">.*?</object>' % tid, ms, re.S).group(0)
    to = off(re.search(r'<part .*?</part>', tblk, re.S).group(0))
    newcomp, newparts, faces = "", "", 0
    for oid in ids:
        obj = re.search(r'<object id="%s"[^>]*>\s*<components>.*?</components>\s*</object>\s*' % oid, main, re.S).group(0)
        path, sub = re.search(r'p:path="/([^"]+)" objectid="(\d+)"', obj).groups()
        x = read(path); subxml = re.search(r'\s*<object id="%s"[^>]*>.*?</object>' % sub, x, re.S).group(0)
        tx = read(tpath); files[tpath] = tx.replace("</resources>", subxml + "\n </resources>", 1)
        drop.add(path); main = main.replace(obj, "")
        main = re.sub(r'\s*<item objectid="%s"[^>]*/>' % oid, "", main)
        blk = re.search(r'\s*<object id="%s">.*?</object>' % oid, ms, re.S).group(0)
        part = re.search(r'<part .*?</part>', blk, re.S).group(0); po = off(part)
        d = [po[i] - to[i] for i in range(3)]
        uuid = re.search(r'<component[^>]*p:UUID="([^"]+)"', obj).group(1)
        newcomp += (f'\n    <component p:path="/{tpath}" objectid="{sub}" p:UUID="{uuid}" '
                    f'transform="1 0 0 0 1 0 0 0 1 {d[0]:.6f} {d[1]:.6f} {d[2]:.6f}"/>')
        part = re.sub(r'(key="matrix" value=")[^"]*', lambda m: m.group(1) + f"1 0 0 {d[0]:.6f} 0 1 0 {d[1]:.6f} 0 0 1 {d[2]:.6f} 0 0 0 1", part)
        part = part.replace('<metadata key="name"', f'<metadata key="extruder" value="{meta(blk, "extruder")}"/>\n      <metadata key="name"', 1)
        newparts += "\n    " + part; faces += int(re.search(r'face_count="(\d+)"', blk).group(1))
        ms = ms.replace(blk, "")
        ms = re.sub(r'\s*<model_instance>\s*<metadata key="object_id" value="%s"/>.*?</model_instance>' % oid, "", ms, flags=re.S)
        ms = re.sub(r'\s*<assemble_item object_id="%s"[^>]*/>' % oid, "", ms)
        rels = re.sub(r'\s*<Relationship Target="/%s"[^>]*/>' % re.escape(path), "", rels)
        print(f"[{oid}] -> part of [{tid}] at {tuple(round(v, 3) for v in d)} (sub {sub}, file {path})")
    main = main.replace(tobj, tobj.replace("\n   </components>", newcomp + "\n   </components>", 1))
    nb = tblk.replace("\n  </object>", newparts + "\n  </object>", 1)
    tf = int(re.search(r'<metadata face_count="(\d+)"/>', nb).group(1))
    nb = nb.replace(f'<metadata face_count="{tf}"/>', f'<metadata face_count="{tf + faces}"/>', 1)
    ms = ms.replace(tblk, nb)
files.update({"3D/3dmodel.model": main, "Metadata/model_settings.config": ms, "3D/_rels/3dmodel.model.rels": rels})
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.filename in drop or i.filename.endswith(".gcode") or i.filename.endswith(".gcode.md5"): continue
        o.writestr(i, files[i.filename].encode() if i.filename in files else z.read(i.filename))
print("written", dst)
