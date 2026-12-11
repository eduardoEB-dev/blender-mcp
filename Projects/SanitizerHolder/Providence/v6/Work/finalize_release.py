import ast
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

version = Path(__file__).resolve().parents[1]
workflows = version.parents[2] / 'Workflows'
release = version / 'Release'
release.mkdir(exist_ok=True)
stage = version / 'Work' / 'Final release validated'
stage.mkdir(exist_ok=True)
title = 'Big Letter P Hand Sanitizer Holder Keychain'
base = 'Providence_v6 Sanitizer Holder'
variants = {
    'X2D': (' - Optimized X2D 0.4 nozzle', '0.4'),
    'A1 mini': (' - Optimized A1mini', '0.4'),
    'X2D 0.2 nozzle': (' - Optimized', '0.2'),
    'A1 mini 0.2 nozzle': (' - Optimized A1mini 0.2 nozzle', '0.2'),
}
legacy = Path('G:/gimp-mcp/Scripts/release_holder.py')
links = next(ast.literal_eval(node.value) for node in ast.parse(legacy.read_text(encoding='utf8')).body
             if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'LINKS' for t in node.targets))
description = release / 'description.html'
description.write_text(f'''<p><strong>{title}</strong></p>
<p>A two-piece keychain holder for a standard 1 fl oz (29 mL) pocket hand sanitizer bottle. A raised three-color letter P sits on the front of the visible pink casing. Slide the bottle in from the bottom, cap down. Finger scoops and a thumb hole help with removal.</p>
<p>Print the face on plate 1 and the casing and single 10 mm alignment biscuit on plate 2. Glue the biscuit into the casing slot, then glue on the face with the matching slot behind the lettering. The files include 0.4 mm and 0.2 mm profiles for X2D and A1 mini. The 0.2 mm profiles preserve more of the fine lettering.</p>
{links}''', encoding='utf8')
images = [version / 'Images' / f'preview_{name}.png' for name in ('product', 'front', 'back')]
clean = Path('G:/gimp-mcp/Projects/Workflow/3MF_Release/clean_3mf.py')
for variant, (suffix, nozzle) in variants.items():
    src = version / f'{base}{suffix}.3mf'
    dst = stage / f'{title} {variant}.3mf'
    run = subprocess.run([sys.executable, '-X', 'utf8', '-I', str(clean), str(src), str(dst),
                          title, str(description), *map(str, images)], capture_output=True, text=True, check=True)
    assert re.search(r'DISCREPANCIES:\s*none', run.stdout), run.stdout
    with zipfile.ZipFile(dst) as archive:
        entries = [(member, archive.read(member)) for member in archive.infolist()]
    swap = dst.with_suffix('.tmp')
    with zipfile.ZipFile(swap, 'w', zipfile.ZIP_DEFLATED) as archive:
        for member, data in entries:
            if member.filename.endswith(('.config','.model','.xml','.rels')):
                data = data.replace(f'{base} - '.encode(), b'').replace(base.encode(), title.encode())
                data = data.replace(b'Providence_v6 ', b'').replace(b'Providence_v6', b'')
            archive.writestr(member, data)
    swap.replace(dst)
    with zipfile.ZipFile(dst) as archive:
        model = archive.read('3D/3dmodel.model')
        assert b'TryCatch Designs' in model and b'etsy.com' in model
        assert len([n for n in archive.namelist() if n.startswith('Auxiliaries/.thumbnails/')]) >= 3
        cfg = json.loads(archive.read('Metadata/project_settings.config'))
        assert set(cfg['nozzle_diameter']) == {nozzle}
        settings = ET.fromstring(archive.read('Metadata/model_settings.config'))
        assert len(settings.findall('plate')) == 2
        assert sum(m.get('value') == 'Biscuits' for m in settings.iter('metadata')) == 1
        assert any(m.get('key') == 'ironing_type' and m.get('value') == 'top' for m in settings.iter('metadata'))
    for script in ('3MF_Print_Optimize/check_3mf.py', 'SVG Can Opener/validate_3mf.py'):
        output = subprocess.check_output([sys.executable, '-X', 'utf8', '-I', str(workflows / script), str(dst)], text=True)
        print(output.strip().splitlines()[-1])
    print(dst.name, 'ready for slicing', flush=True)

