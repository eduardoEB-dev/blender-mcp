"""Build the approved narrow P and single biscuit using the holder workflow's export and validation."""
import json
import re
import sys
from pathlib import Path

version = Path(__file__).resolve().parents[1]
workflow = version.parents[2] / 'Workflows' / 'SVG Sanitizer Holder'
original = workflow / 'sanitizer_holder.py'
source = original.read_text(encoding='utf-8')
approved = json.loads((version / 'Work' / 'p_only_preview.json').read_text())
reference = json.loads((version / 'Work' / 'Providence_v6_job.json').read_text())
preview_script = (version / 'Work' / 'render_p_only.py').read_text()
factor = float(re.search(r'ob.scale.x=ob.scale.y=([^\n]+)', preview_script)[1])
offset_x = float(re.search(r'ob.location.x=([^\n]+)', preview_script)[1])
offset_y = float(re.search(r'ob.location.y=([^\n]+)', preview_script)[1])
stage = version / 'Work' / 'P-only build'

# V6's approved outline and artwork use the assembly coordinates from the preview.
placement = """
body = max(polys(unary_union([Polygon(triangle) for triangle in approved['body']])), key=lambda p: p.area)
art_mm = {
    color: affine_transform(
        unary_union([Polygon(triangle) for triangle in reference['colors'][color]['tris']]),
        [factor, 0, 0, factor, offset_x, offset_y],
    ).intersection(body)
    for color in ('Navy', 'White')
}
art_mm[OUTLINE] = body
TA, PHI = 90.0, 0.0
TX, TY = 24.0, 25.5
fp_face = translate(FP, TX, TY)
hole_c = Point(24 + (12 - 24) * factor, 56.25)
assert fp_face.distance(hole_c) >= HOLE_R + 1
VIS = SIDE = fp_face.difference(body).area
AW, AH = body.bounds[2] - body.bounds[0], 53.0
ropes_mm = []

def cas2face(x, y):
    return x + TX, y + TY

# Center the single biscuit behind the PROVIDENCE stem.
BISC = [10.0]
PIN_CASE_D = 0.3
pins = [{'local': [-13.0, y - TY], 'face': [11.0, y]} for y in (24.0, 32.0)]
a.joint = 'biscuits'
print(f'casing: cap down, {VIS:.1f} mm2 shows straight on')
print(f'face/casing projected overlap: {body.intersection(fp_face).area:.1f} mm2')
"""
start = source.index('if a.width_mm: SCALE')
end = source.index('# shift so the face min corner')
source = source[:start] + placement + source[end:]
source = source.replace('    for p in mesh["parts"]:', '    bisc.CASE_D = 0.45\n    bisc.BH = bisc.FACE_D + bisc.CASE_D\n    for p in mesh["parts"]:', 1)
source = source.replace('print(f"biscuits: {len(BISC)}', 'json.dump(mesh, open(jp.replace("_job.json", "_final_mesh.json"), "w"))\n    print(f"biscuits: {len(BISC)}', 1)
source = source.replace('# ======================= 7. Blender', 'art_mm.pop(OUTLINE)\n\n# ======================= 7. Blender', 1)
sys.argv = [str(original), str(version / 'Work' / 'Source SVG'), '--name', 'Providence_v6',
            '--out-dir', str(stage), '--outline', 'Pink', '--cap', 'down', '--nozzle', '0.2',
            '--heights', 'Pink=0.3,Navy=0.6,White=1.5', '--force', *sys.argv[1:]]
exec(compile(source, str(original), 'exec'), {**globals(), '__file__': str(original)})
