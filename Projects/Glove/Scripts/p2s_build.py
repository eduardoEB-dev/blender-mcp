"""GloveV2_Pocket.3mf -> P2S file with emblem as one 2-color object on plate 2.
Project settings: single-extruder 3-filament template (GloveOrnament_EmblemMerged) + flattened P2S system profiles.
Glove mesh + paint copied byte for byte. Sources untouched. Run from Projects/Glove."""
import json, re, sys, zipfile
P = r'C:/Program Files/Bambu Studio/resources/profiles/BBL/'
SRC = 'STL/GloveV2_Pocket.3mf'; OLD = 'STL/GloveOrnament_EmblemMerged.3mf'; DST = sys.argv[1]
MACHINE = 'Bambu Lab P2S 0.4 nozzle'; PROCESS = '0.20mm Standard @BBL P2S'
FIL = ['Bambu PLA Matte @BBL P2S', 'Bambu PLA Basic @BBL P2S', 'Bambu PLA Silk @BBL P2S']


def flat(kind, name):
    d = json.load(open(P + f'{kind}/{name}.json', encoding='utf8')); i = d.get('inherits')
    if i:
        b = flat(kind, i); b.update(d); return b
    return d


SKIP = {'type', 'name', 'from', 'inherits', 'setting_id', 'instantiation', 'version', 'description', 'filament_id',
        'compatible_printers', 'compatible_printers_condition', 'compatible_prints', 'compatible_prints_condition',
        'filament_settings_id', 'print_settings_id', 'printer_settings_id'}
z = zipfile.ZipFile(SRC); o = zipfile.ZipFile(OLD)
c = json.loads(o.read('Metadata/project_settings.config'))
TPL = dict(c); VAR2 = {k for k, v in c.items() if isinstance(v, list) and len(v) == 2 and 'variant' not in k and not k.startswith('wipe_tower')}
log = []


def put(k, v):
    if k not in c: log.append('new ' + k)
    c[k] = v


m = flat('machine', MACHINE); pr = flat('process', PROCESS); fs = [flat('filament', f) for f in FIL]
FKEYS = set(fs[0])
for k, v in m.items():
    if k not in SKIP: put(k, v)
for k, v in pr.items():
    if k not in SKIP: put(k, v)
for k in fs[0]:
    if k in SKIP: continue
    vals = [f.get(k) for f in fs]
    if any(x is None for x in vals): log.append('fil partial ' + k); continue
    if not isinstance(vals[0], list): put(k, vals[0]); continue
    L = {len(v) for v in vals}
    if L <= {1, 3} and (3 in L or len(TPL.get(k, [])) == 6):   # per nozzle variant: 3 per filament
        put(k, [x for v in vals for x in (v * 3 if len(v) == 1 else v)])
    elif L == {1}: put(k, [v[0] for v in vals])
    else: log.append(f'fil kept template {k} {[len(v) for v in vals]}')
# template stored 2 nozzle variants, P2S has 3. Keep every list in step with that
for k, v in c.items():
    if k in FKEYS or not isinstance(v, list) or not isinstance(TPL.get(k), list) or c[k] is not TPL[k]: continue
    if len(v) == 6: c[k] = [v[0], v[1], v[1], v[2], v[3], v[3], v[4], v[5], v[5]]
    elif len(v) == 2 and k in VAR2: c[k] = v + [v[1]]
V = m['printer_extruder_variant']
c['filament_extruder_variant'] = V * 3; c['filament_self_index'] = [str(i) for i in (1, 2, 3) for _ in V]
c['printer_settings_id'] = MACHINE; c['print_settings_id'] = PROCESS; c['filament_settings_id'] = FIL
c['printer_model'] = m.get('printer_model'); c['print_compatible_printers'] = pr.get('compatible_printers', [MACHINE])
c['filament_colour'] = ['#AE835B', '#000000', '#E5B03D']; c['filament_ids'] = [f.get('filament_id') for f in fs]
c['curr_bed_type'] = json.loads(z.read('Metadata/project_settings.config'))['curr_bed_type']
print('\n'.join(log))
print({k: c.get(k) for k in ('printer_model', 'printable_area', 'printable_height', 'bed_exclude_area', 'nozzle_diameter',
                             'filament_type', 'filament_ids', 'wipe_tower_x', 'wipe_tower_y', 'filament_map', 'wall_loops', 'outer_wall_speed')})
main = z.read('3D/3dmodel.model').decode(); rels = z.read('3D/_rels/3dmodel.model.rels').decode()
cfg = z.read('Metadata/model_settings.config').decode(); cut = z.read('Metadata/cut_information.xml').decode()
seq = json.loads(z.read('Metadata/filament_sequence.json'))
em = o.read('3D/Objects/object_3.model').decode()
# black mesh id 1->3, gold 3->4
em, n = re.subn(r'<object id="3"', '<object id="4"', em); assert n == 1
em, n = re.subn(r'<object id="1"', '<object id="3"', em); assert n == 1
ocfg = o.read('Metadata/model_settings.config').decode()
oe = re.search(r'<object id="2">.*?</object>', ocfg, re.S).group(0).replace('<object id="2">', '<object id="5">')
ROOT = """  <object id="5" p:UUID="00000005-61cb-4c03-9d28-80fed5dfa1dc" type="model">
   <components>
    <component p:path="/3D/Objects/object_3.model" objectid="3" p:UUID="00030000-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>
    <component p:path="/3D/Objects/object_3.model" objectid="4" p:UUID="00030001-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 -3.24249268e-05 1.29999983"/>
   </components>
  </object>
"""
PL2 = """  <plate>
    <metadata key="plater_id" value="2"/>
    <metadata key="plater_name" value=""/>
    <metadata key="locked" value="false"/>
    <metadata key="filament_map_mode" value="Auto For Flush"/>
    <metadata key="bed_type" value="Textured PEI Plate"/>
    <metadata key="thumbnail_file" value="Metadata/plate_2.png"/>
    <metadata key="thumbnail_no_light_file" value="Metadata/plate_no_light_2.png"/>
    <metadata key="top_file" value="Metadata/top_2.png"/>
    <metadata key="pick_file" value="Metadata/pick_2.png"/>
    <model_instance>
      <metadata key="object_id" value="5"/>
      <metadata key="instance_id" value="0"/>
      <metadata key="identify_id" value="154"/>
    </model_instance>
  </plate>"""
ASM = """
   <assemble_item object_id="5" instance_id="0" transform="1 0 0 0 1 0 0 0 1 173.90005493164062 0 1.0000032186508179" offset="0 0 0" />
   <assemble_item object_id="5" volume_id="0" transform="1 0 0 0 1 0 0 0 1 0 0 0" />
   <assemble_item object_id="5" volume_id="1" transform="1 0 0 0 1 0 0 0 1 0 -3.24249267578125e-05 1.2999998331069946" />"""


def sub1(p, r, s):
    s, n = re.subn(p, r, s, flags=re.S); assert n == 1, p; return s


main = sub1(r'( </resources>)', lambda g: ROOT + g.group(1), main)
main = sub1(r'(\n </build>)', lambda g: '\n  <item objectid="5" p:UUID="00000005-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 435.2 128 1.00000322" printable="1"/>' + g.group(1), main)
rels = sub1(r'(</Relationships>)', lambda g: ' <Relationship Target="/3D/Objects/object_3.model" Id="rel-2" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n' + g.group(1), rels)
cfg = sub1(r'(\n\s*<plate>)', lambda g: '\n  ' + oe + g.group(1), cfg)
cfg = sub1(r'(\s*<assemble>)', lambda g: '\n' + PL2 + g.group(1), cfg)
cfg = sub1(r'(\s*</assemble>)', lambda g: ASM + g.group(1), cfg)
cut = sub1(r'(</objects>)', lambda g: ' <object id="2">\n  <cut_id id="0" check_sum="1" connectors_cnt="0"/>\n </object>\n' + g.group(1), cut)
seq['plate_2'] = {"nozzle_sequence": [], "optimal_assignment": [], "sequence": []}
new = {'3D/3dmodel.model': main, '3D/_rels/3dmodel.model.rels': rels, 'Metadata/model_settings.config': cfg,
       'Metadata/cut_information.xml': cut, 'Metadata/project_settings.config': json.dumps(c, indent=4),
       'Metadata/filament_sequence.json': json.dumps(seq)}
with zipfile.ZipFile(DST, 'w', zipfile.ZIP_DEFLATED) as w:
    for i in z.infolist():
        w.writestr(i.filename, new[i.filename].encode() if i.filename in new else z.read(i.filename))
    w.writestr('3D/Objects/object_3.model', em)
    for n in ('plate_2.png', 'plate_2_small.png', 'plate_no_light_2.png', 'top_2.png', 'pick_2.png'):
        w.writestr('Metadata/' + n, o.read('Metadata/' + n))
import collections
print('list lens', sorted(collections.Counter(len(v) for v in c.values() if isinstance(v, list)).items()))
print('len2 left', [k for k, v in c.items() if isinstance(v, list) and len(v) == 2][:30])
print('len6 left', [k for k, v in c.items() if isinstance(v, list) and len(v) == 6][:30])
print('wrote', DST)
