"""Draw true mesh sections with a provisional shared interface."""
import json
from pathlib import Path

folder = Path(__file__).parent
data = json.loads((folder / 'true_sections.json').read_text())
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 725">',
       '<rect width="1000" height="725" fill="white"/>',
       '<g font-family="Arial,sans-serif" fill="#182630">',
       '<text x="30" y="35" font-size="23">ChubbyBeagle neck | vertical sections through uncut meshes</text>',
       '<text x="30" y="62" font-size="14">V5 checkpoint in blue, full reference in gray, provisional interface dashed.</text>']
for index, (angle, label, seam) in enumerate([
        (90,'Front to back  |  front at left', [(-38,186), (49,173)]),
        (30,'Opposing diagonals  |  rear at right', [(-51,169), (52,173)])]):
    top = 104+index*294
    def xy(r,z):
        return f'{500+4*r:.2f},{top+4*(205-z):.2f}'
    svg.append(f'<text x="30" y="{top+13}" font-size="17">{label}</text>')
    for z in (150,160,170,180,190,200):
        y = top+4*(205-z)
        svg.append(f'<path d="M120,{y} H880" stroke="#e3eaee"/><text x="65" y="{y+4}" font-size="12">{z} mm</text>')
    for (name, obj), color in zip(reversed(list(data.items())), ['#88949b','#245883']):
        path = ' '.join(f'M{xy(*p)} L{xy(*q)}' for p,q in obj[str(angle)])
        svg.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.8"/>')
    interface = [seam[0],(-24,174),(24,174),seam[1]]
    points = ' '.join(xy(*point) for point in interface)
    svg.append(f'<polyline points="{points}" fill="none" stroke="#a6472f" stroke-width="2" stroke-dasharray="5 4"/>')
    x,y = xy(0,174).split(',')
    svg.append(f'<path d="M{x},{y} v-52" fill="none" stroke="#a6472f"/><text x="510" y="{float(y)-42}" font-size="12">Head lifts along +Z</text>')
svg.extend(['<text x="30" y="685" font-size="14">Equal axis scales (4 px/mm). Dashed contour and endpoints are design intent; no cut or socket is modeled.</text>',
            '</g></svg>'])
(folder / 'true_sections.svg').write_text('\n'.join(svg), encoding='utf-8')
