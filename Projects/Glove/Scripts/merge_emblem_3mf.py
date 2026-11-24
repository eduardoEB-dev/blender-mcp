"""Merge EmblemGold into EmblemBlack as parts of ONE object (plate 2), like SnoopyCandle Head.
Original 3mf untouched. Plate 1 objects + geometry copied byte for byte."""
import re, sys, zipfile
SRC = r'd:\Blender\blender-mcp\Projects\Glove\STL\GloveOrnament.3mf'
DST = r'd:\Blender\blender-mcp\Projects\Glove\STL\GloveOrnament_EmblemMerged.3mf'
GOLD_EXTRUDER = 3            # filament 3 = silk gold
# offset of gold origin from black origin, from STL source offsets (shared coords)
BLACK_Y, BLACK_Z = -0.003467559814453125, 1.0000001192092896
GOLD_Y, GOLD_Z = -0.0034999847412109375, 2.2999999523162842
DY, DZ = GOLD_Y - BLACK_Y, GOLD_Z - BLACK_Z


def sub1(pat, rep, s, flags=re.S):
    out, n = re.subn(pat, rep, s, flags=flags)
    assert n == 1, (pat, n)
    return out


z = zipfile.ZipFile(SRC)
model = z.read('3D/3dmodel.model').decode()
rels = z.read('3D/_rels/3dmodel.model.rels').decode()
cfg = z.read('Metadata/model_settings.config').decode()
cut = z.read('Metadata/cut_information.xml').decode()
black = z.read('3D/Objects/object_3.model').decode()
gold = z.read('3D/Objects/object_4.model').decode()

# geometry: gold mesh joins black's model file, as Bambu writes multi-part objects
gold_obj = re.search(r'<object id="3".*?</object>', gold, re.S).group(0)
gold_obj = gold_obj.replace('00040000-81cb', '00030001-81cb')
black = sub1(r'(</object>\s*)(</resources>)', lambda m: m.group(1).rstrip(' ') + ' ' + gold_obj + '\n ' + m.group(2), black)

# root model: second component on object 2, drop object 4 + its build item
model = sub1(r'(<component p:path="/3D/Objects/object_3\.model" objectid="1"[^\n]*\n)',
             lambda m: m.group(1) + f'    <component p:path="/3D/Objects/object_3.model" objectid="3" '
             f'p:UUID="00030001-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 {DY:.9g} {DZ:.9g}"/>\n', model)
model = sub1(r'[ ]*<object id="4".*?</object>\n', '', model)
model = sub1(r'[ ]*<item objectid="4"[^\n]*\n', '', model)
rels = sub1(r'[ ]*<Relationship Target="/3D/Objects/object_4\.model"[^\n]*\n', '', rels)

# settings: gold part block moves under object 2
gold_block = re.search(r'<object id="4">.*?</object>', cfg, re.S).group(0)
part = re.search(r'[ ]*<part id="3".*?</part>\n', gold_block, re.S).group(0)
part = part.replace('value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"', f'value="1 0 0 0 0 1 0 {DY:.17g} 0 0 1 {DZ:.17g} 0 0 0 1"')
part = sub1(r'(<metadata key="source_offset_z"[^\n]*\n)',
            lambda m: m.group(1) + f'      <metadata key="extruder" value="{GOLD_EXTRUDER}"/>\n', part)
cfg = sub1(r'[ ]*<object id="4">.*?</object>\n', '', cfg)
cfg = sub1(r'(<object id="2">.*?)<metadata key="name" value="EmblemBlack\.stl"/>', r'\1<metadata key="name" value="Emblem"/>', cfg)
cfg = sub1(r'(<object id="2">.*?)<metadata face_count="1284"/>', r'\1<metadata face_count="4116"/>', cfg)
cfg = sub1(r'(<object id="2">.*?</part>\n)', lambda m: m.group(1) + part, cfg)
cfg = sub1(r'[ ]*<model_instance>\s*<metadata key="object_id" value="4"/>.*?</model_instance>\n', '', cfg)
cfg, n = re.subn(r'[ ]*<assemble_item object_id="4"[^\n]*\n', '', cfg)
assert n == 2
cfg = sub1(r'(<assemble_item object_id="2" volume_id="0"[^\n]*\n)',
           lambda m: m.group(1) + f'   <assemble_item object_id="2" volume_id="1" transform="1 0 0 0 1 0 0 0 1 0 {DY:.17g} {DZ:.17g}" />\n', cfg)
last = max(int(i) for i in re.findall(r'<object id="(\d+)">', cut))   # list is 1..N, one object fewer now
cut = sub1(rf'\s*<object id="{last}">.*?</object>', '', cut)

new = {'3D/3dmodel.model': model, '3D/_rels/3dmodel.model.rels': rels, 'Metadata/model_settings.config': cfg,
       'Metadata/cut_information.xml': cut, '3D/Objects/object_3.model': black}
with zipfile.ZipFile(DST, 'w', zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        if i.filename == '3D/Objects/object_4.model':
            continue
        o.writestr(i.filename, new[i.filename].encode() if i.filename in new else z.read(i.filename))
print('wrote', DST, 'dy', DY, 'dz', DZ)
