"""Plot measured outer profiles. Dashed lines are concepts, not modeled cuts."""
import json
from pathlib import Path

folder = Path(__file__).parent
data = json.loads((folder / 'neck_profiles.json').read_text())
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="520" viewBox="0 0 960 520">',
       '<rect width="960" height="520" fill="white"/>',
       '<g font-family="Arial,sans-serif" fill="#182630">',
       '<text x="35" y="35" font-size="23">ChubbyBeagle neck | measured radial profiles</text>',
       '<text x="35" y="61" font-size="14">V5 checkpoints shown in blue; full reference in gray. Horizontal and vertical scales are equal.</text>']
for index, (angle, label, z_seam) in enumerate([(90,'Rear',173), (270,'Front',186), (30,'Rear diagonal',173)]):
    left = 36 + index * 309
    def xy(radius, z):
        return f'{left + 3*radius:.2f},{385 - 3*(z-145):.2f}'
    svg.append(f'<text x="{left}" y="122" font-size="18">{label} ({angle}°)</text>')
    for z in (150,160,170,180,190,200):
        y = 385 - 3*(z-145)
        svg.append(f'<path d="M{left},{y} h270" stroke="#e3eaee"/><text x="{left}" y="{y-4}" font-size="11">{z} mm</text>')
    hit = None
    for (name, obj), color in zip(reversed(list(data.items())), ['#88949b','#245883']):
        values = dict(obj['profiles'][angle//2][1])
        points = ' '.join(xy(r,z) for z,r in values.items() if r is not None)
        svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2"/>')
        hit = values[z_seam]
    svg.append(f'<polyline points="{xy(0,174)} {xy(24,174)} {xy(hit,z_seam)}" fill="none" stroke="#a6472f" stroke-width="2" stroke-dasharray="5 4"/>')
    svg.append(f'<circle cx="{xy(hit,z_seam).split(",")[0]}" cy="{xy(hit,z_seam).split(",")[1]}" r="4" fill="#a6472f"/>')
    svg.append(f'<text x="{left}" y="410" font-size="13">Neck axis → exterior</text>')
svg += ['<text x="35" y="447" font-size="14">Dashed line: conceptual transition from a central glue land to the crease. Seam picks are provisional.</text>',
        '<text x="35" y="470" font-size="14">The front profile can switch between outer surfaces. Verify the chin pocket on true mesh sections before cutting.</text>',
        '</g></svg>']
(folder / 'neck_sections.svg').write_text('\n'.join(svg), encoding='utf-8')
