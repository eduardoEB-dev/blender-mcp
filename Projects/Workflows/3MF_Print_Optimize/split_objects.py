# Replace single-part objects in a Bambu 3mf with several new STL objects (e.g. a part cut in halves).
# New objects copy the old object's per-object settings; placed at given plate XY (z = half height). Model step: ASK first.
# python -I split_objects.py <src.3mf> <dst.3mf> <stl dir> "Old.stl=New1.stl@x,y+New2.stl@x,y;Old2.stl=..."
import zipfile, re, sys, struct, uuid, numpy as np
src, dst, stldir, spec = sys.argv[1:5]
z = zipfile.ZipFile(src)
main = z.read("3D/3dmodel.model").decode(); ms = z.read("Metadata/model_settings.config").decode()
rels = z.read("3D/_rels/3dmodel.model.rels").decode()

def stl(p):
    b = open(p, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3).astype(float)
    v, t = np.unique(a.round(5), axis=0, return_inverse=True)
    return v, t.reshape(-1, 3)

ids = [int(i) for i in re.findall(r'<object id="(\d+)"', main)]
nxt = max(ids) + 1; files = {}; drop = set()
obj_xml = re.search(r'<object id="1"[^>]*>', z.read(re.search(r'p:path="/([^"]+)"', main).group(1)).decode()).group(0)
for job in spec.split(";"):
    old, news = job.split("=")
    oid = re.search(r'<object id="(\d+)">\s*<metadata key="name" value="%s"/>' % re.escape(old), ms).group(1)
    blk = re.search(r'\n\s*<object id="%s">.*?</object>' % oid, ms, re.S).group(0)
    res = re.search(r'\n\s*<object id="%s" [^>]*>.*?</object>' % oid, main, re.S).group(0)
    path = re.search(r'p:path="/([^"]+)"', res).group(1); drop.add(path)
    rels = re.sub(r'\s*<Relationship Target="/%s"[^>]*/>' % re.escape(path), "", rels)   # before new ones (names may repeat)
    item = re.search(r'\n\s*<item objectid="%s"[^>]*/>' % oid, main).group(0)
    inst = re.search(r'\n\s*<model_instance>\s*<metadata key="object_id" value="%s"/>.*?</model_instance>' % oid, ms, re.S).group(0)
    new_blk, new_res, new_item, new_inst = "", "", "", ""
    for k, nw in enumerate(news.split("+")):
        fn, xy = nw.split("@"); x, y = map(float, xy.split(","))
        v, t = stl(f"{stldir}/{fn}")
        lo, hi = v.min(0), v.max(0); v = v - (lo + hi) / 2; h = hi[2] - lo[2]
        o_id, m_id = nxt, nxt + 1; nxt += 2
        mpath = f"3D/Objects/object_{m_id}.model"
        vx = "".join(f'     <vertex x="{p[0]:.6f}" y="{p[1]:.6f}" z="{p[2]:.6f}"/>\n' for p in v)
        tx = "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in t)
        files[mpath] = (z.read(path).decode().split("<resources>")[0] + "<resources>\n  " +
                        obj_xml.replace('id="1"', f'id="{m_id}"', 1).replace(re.search(r'p:UUID="([^"]+)"', obj_xml).group(1), str(uuid.uuid4())) +
                        f"\n   <mesh>\n    <vertices>\n{vx}    </vertices>\n    <triangles>\n{tx}    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n").encode()
        rels = rels.replace("</Relationships>", f' <Relationship Target="/{mpath}" Id="rel-{m_id}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>')
        r = re.sub(r'<object id="%s" p:UUID="[^"]+"' % oid, f'<object id="{o_id}" p:UUID="{uuid.uuid4()}"', res)
        r = re.sub(r'p:path="/[^"]+" objectid="\d+" p:UUID="[^"]+"', f'p:path="/{mpath}" objectid="{m_id}" p:UUID="{uuid.uuid4()}"', r)
        new_res += r
        it = re.sub(r'objectid="%s" p:UUID="[^"]+"' % oid, f'objectid="{o_id}" p:UUID="{uuid.uuid4()}"', item)
        new_item += re.sub(r'transform="([^"]+)"', f'transform="1 0 0 0 1 0 0 0 1 {x} {y} {h / 2:.6f}"', it)
        b = blk.replace(f'<object id="{oid}">', f'<object id="{o_id}">').replace(old, fn)
        b = re.sub(r'face_count="\d+"', f'face_count="{len(t)}"', b)
        b = re.sub(r'<part id="\d+"', f'<part id="{m_id}"', b); b = re.sub(r'uuid="[^"]+"', f'uuid="{uuid.uuid4()}"', b)
        b = re.sub(r'(source_offset_z" value=")[^"]+', lambda m_: m_.group(1) + f"{h / 2:.6f}", b)
        new_blk += b
        new_inst += re.sub(r'(object_id" value=")%s"' % oid, f'\\g<1>{o_id}"', inst).replace(
            re.search(r'identify_id" value="(\d+)"', inst).group(0), f'identify_id" value="{1000 + o_id}"')
        print(f"{old} -> [{o_id}] {fn}: {len(t)} tris, {tuple((hi - lo).round(1))} at ({x}, {y})")
    main = main.replace(res, new_res).replace(item, new_item)
    ms = ms.replace(blk, new_blk).replace(inst, new_inst)
    ms = re.sub(r'\s*<assemble_item object_id="%s" [^>]*/>' % oid, "", ms)
oids = re.findall(r'<object id="(\d+)" p:UUID', main)
cut = '<?xml version="1.0" encoding="utf-8"?>\n<objects>\n' + "".join(
    f' <object id="{i + 1}">\n  <cut_id id="0" check_sum="1" connectors_cnt="0"/>\n </object>\n' for i in range(len(oids))) + '</objects>\n'
files.update({"3D/3dmodel.model": main.encode(), "Metadata/model_settings.config": ms.encode(),
              "3D/_rels/3dmodel.model.rels": rels.encode(), "Metadata/cut_information.xml": cut.encode()})
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if (i.filename in drop and i.filename not in files) or i.filename.endswith(".gcode") or i.filename.endswith(".gcode.md5"): continue
        o.writestr(i.filename, files.pop(i.filename, None) or z.read(i.filename), zipfile.ZIP_DEFLATED)
    for fn, data in files.items(): o.writestr(fn, data, zipfile.ZIP_DEFLATED)
print("written", dst)
