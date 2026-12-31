"""cards12: biscuit joint for the split cap halves -> staged Image Clicker. Run once: python -I apply_fix.py [target dir]
Checks every anchor first (exactly 1 match), then backs up and writes. Nothing is written if one anchor is missing."""
import os, shutil, sys
HERE=os.path.dirname(os.path.abspath(__file__))
d=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(HERE),'Image Clicker')
if os.path.exists(d+'/cap_joint.py'): sys.exit('ALREADY APPLIED: nothing changed')
T={}; CR={}
def sub(fn,reps):
    if fn not in T:
        s=open(d+'/'+fn,encoding='utf-8',newline='').read(); CR[fn]='\r\n' in s; T[fn]=s.replace('\r\n','\n')
    for a,b in reps:
        n=T[fn].count(a)
        if n!=1: sys.exit(f'ERROR {fn}: anchor found {n}x (need 1), nothing written: {a[:80]!r}')
        T[fn]=T[fn].replace(a,b)
s=open(d+'/clicker3d.py',encoding='utf-8').read()
i=s.index('    band = _sect(zs - 3.5)\n'); j=s.index('    split_z = float(zs)\n'); old=s[i:j]
ind=''.join('    '+l if l.strip() else l for l in old.splitlines(True))
new='''    if a.split_joint == "biscuits":
        import cap_joint as CJ
        band = _sect(zs - CJ.REACH)
        for k in range(1, 8): band = band.intersection(_sect(zs - CJ.REACH + 2 * CJ.REACH * k / 7))
        if band.is_empty: die(f"--split {a.split}: halves thinner than {CJ.REACH:.1f} mm at z={zs:.1f} mm: no room for biscuits")
        band = C.biggest(band); avoid = None
        if z0 + SW["socket_depth"] > zs - CJ.REACH: avoid = box(c[0] - need, c[1] - need, c[0] + need, c[1] + need)
        bisc, br = CJ.place(band, (band.centroid.x, band.centroid.y), avoid)
        if not bisc: die(f"--split {a.split}: no room for 2 biscuits at z={zs:.1f} mm (try --split-joint pins)")
        pins = []
        print(f"biscuits: 2 ({bisc[0]['len']:g} + {bisc[1]['len']:g} long) x {CJ.BH:.1f} x {CJ.BT:g} mm, slots {CJ.DEPTH + CJ.ROOF:.1f} deep per half at r {br:.1f} mm, different lengths = fits one way only")
    else:
'''
sub('clicker3d.py',[
 ('ap.add_argument("--badge", help=','ap.add_argument("--split-joint", default="biscuits", choices=["biscuits", "pins"], help="split halves joint: 2 printed biscuits (default) or 3 filament pin holes")\nap.add_argument("--badge", help='),
 (old,new+ind),
 ('''bottom half {h2:.1f} mm incl. post), 3 pins d{pin_d:.1f} x {pin_depth:.1f} (filament), superglue")''','''bottom half {h2:.1f} mm incl. post), {'2 biscuits' if a.split_joint == 'biscuits' else f'3 pins d{pin_d:.1f} x {pin_depth:.1f} (filament)'}, superglue")'''),
 ('"pin_d": pin_d, "pin_depth": pin_depth}\n','"pin_d": pin_d, "pin_depth": pin_depth,\n                    "biscuits": bisc if a.split_joint == "biscuits" else None}\n'),
 ('groups = [("Cap",','''if any(p["object"] == "Biscuits" for p in parts):   # biscuits go on plate 2 (one color), in front of the body (-Y)
    cy0 = min(v[1] for p in parts if p["object"] == "Body" for v in p["vertices"])
    by1 = max(v[1] for p in parts if p["object"] == "Biscuits" for v in p["vertices"])
    for p in parts:
        if p["object"] == "Biscuits":
            p["vertices"] = [[x, y + cy0 - 5.0 - by1, z] for x, y, z in p["vertices"]]; p["object"] = "Body"
groups = [("Cap",'''),
 ('"badge": a.badge, "separate": a.separate,','"badge": a.badge, "split_joint": a.split_joint if a.split != "none" else None, "separate": a.separate,'),
])
sub('clicker3d_blender.py',[
 ('    print(f"split: at {z_split:.2f} mm | pins d{pin_d} x {pin_depth}")\n','''    BISC = SPL.get("biscuits") or []
    print(f"split: at {z_split:.2f} mm | " + (f"{len(BISC)} biscuits" if BISC else f"pins d{pin_d} x {pin_depth}"))
'''),
 ('''        B.boolean(top, h, "DIFFERENCE")
    B.clean(bot); B.clean(top)
''','''        B.boolean(top, h, "DIFFERENCE")
    for i, s in enumerate(BISC):                  # biscuit slots: one cutter cuts both halves
        h = mesh_obj("slot%d" % i, *CJ.cutter(s, z_split))
        B.boolean(bot, h, "DIFFERENCE", keep=True)
        B.boolean(top, h, "DIFFERENCE")
    B.clean(bot); B.clean(top)
'''),
 ('    bot.matrix_world = bot_mw; top.matrix_world = top_mw\n','''    for i, s in enumerate(BISC):                  # slot empty, solid over the peak, solid beside the slot (3 spots along it)
        (cx, cy), (ux, uy) = s["c"], s["u"]
        for nm_, o, sg in (("top", top, 1), ("bottom", bot, -1)):
            at = lambda a, b, d: Vector((cx + a * ux - b * uy, cy + a * uy + b * ux, z_split + sg * d))
            es = (-s["len"] / 2, 0.013, s["len"] / 2)
            empty = not any(B.inside(o, at(a, 0.017, 1.0)) for a in es)
            roof = all(B.inside(o, at(a, 0.017, CJ.DEPTH + CJ.ROOF + 0.4)) for a in es)
            side = all(B.inside(o, at(a, b, 1.0)) for a in es for b in (-1.8, 1.8))
            okb = empty and roof and side
            print(f"@@ probe biscuit{i} {nm_}: empty {empty} roof {roof} sides {side} {'OK' if okb else 'FAIL'}")
            ok_bisc = okb and ok_bisc if i or sg < 0 else okb
    if BISC and not ok_bisc: raise RuntimeError("biscuit probe failed")
    bot.matrix_world = bot_mw; top.matrix_world = top_mw
'''),
 ('for o, nm_, col in badge_flat:\n    nm, vol','''if SPL and SPL.get("biscuits"):                       # printed flat, body color, on the body plate
    o = mesh_obj("Biscuits", *CJ.biscuits(SPL["biscuits"])); o.hide_render = True
    nm, vol, sh = B.bm_stats(o); dg = B.degenerate(o)
    print(f"@@ part Biscuits: tris {len(o.data.polygons)} vol {vol:.1f} mm3 shells {sh} nonmanifold {nm} degenerate {dg}")
    recs.append(B.part_record(o, "Biscuits", J["body_color"])); bpy.data.objects.remove(o, do_unlink=True)
for o, nm_, col in badge_flat:
    nm, vol'''),
 ('import clicker_bl as B\n','import clicker_bl as B\nimport cap_joint as CJ\n'),
 ('def srgb(c):','''def mesh_obj(name, verts, faces):
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in verts]
    for f in faces: bm.faces.new([vs[i] for i in f])
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); B.scn.collection.objects.link(o); B.set_mat(o, name, "#888888")
    return o


def srgb(c):'''),
])
# simplify flag
sub('clicker3d_blender.py',[('            ok_bisc = okb and ok_bisc if i or sg < 0 else okb\n    if BISC and not ok_bisc: raise RuntimeError("biscuit probe failed")\n','            if not okb: raise RuntimeError("biscuit probe failed")\n')])
sub('flow_hooks.py',[
 ('    if not fl and split: extra.append("3 short','''    if not fl and split and b.get("split_joint") == "biscuits":
        extra.append("glue the 2 small printed biscuits (one long, one short, next to the stand on plate 2) into the slots of one figure half, then superglue the other half on: it only fits one way")
    elif not fl and split: extra.append("3 short'''),
])
sub('clicker3d_blender.py',[('if f.normal.z < -0.7071 and zc > zs_t + 0.3:','if f.normal.z < -0.72 and zc > zs_t + 0.3:      # 45 deg biscuit roof/chamfer = not an overhang'),
 ('if f.normal.z > 0.7071 and zc < zs_b - 0.3:','if f.normal.z > 0.72 and zc < zs_b - 0.3:')])
KEEP='"^split:",\n    "^biscuits:",\n    "biscuit\\\\d",\n    "@@ part Biscuits",\n    '
sub('steps.json',[('"^badge",\n',KEEP+'"^badge",\n'),('"@@ part Head",\n',KEEP+'"@@ part Head",\n')])
sub('Project.md',[
 ('| `--separate "<object>"` | 3D |','| `--split auto|<mm>` (+ `--split-joint biscuits|pins`) | 3D | cap prints as 2 halves, no supports. Joint = 2 printed biscuits (default, user 2026-12-17: alignment only, shallow; 10 + 6 mm long = fits one way) on the body plate; `pins` = 3 filament pin holes |\n| `--separate "<object>"` | 3D |'),
 ('\n## Log\n','- Split halves joint (user 2026-12-17): filament pins do not hold/locate a round cap. Default = 2 biscuits (`cap_joint.py`, same slot shape as the sanitizer holder: chamfered mouth, peaked roof), long one at the front, short one at the back.\n\n## Log\n')])
names=sorted(T); bak=os.path.join(HERE,'backup'); os.makedirs(bak,exist_ok=True)
for fn in names: shutil.copy2(d+'/'+fn,bak)
for fn in names: open(d+'/'+fn,'w',encoding='utf-8',newline='').write(T[fn].replace('\n','\r\n') if CR[fn] else T[fn])
shutil.copy2(os.path.join(HERE,'cap_joint.py'),d)
print('APPLIED:',', '.join(names),'+ cap_joint.py | backup',bak)
