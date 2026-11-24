from pathlib import Path
import json
p=Path(__file__).parent
root=Path("C:/Program Files/Bambu Studio/resources/profiles/BBL")
def get(kind,name):
    j=json.loads((root/kind/(name+".json")).read_text(encoding="utf-8-sig"))
    parent=j.pop("inherits",None)
    return (get(kind,parent) if parent else {})|j
for k,n in [('machine','Bambu Lab X2D 0.4 nozzle'),('process','0.16mm Standard @BBL X2D'),('filament','Generic PETG @BBL X2D 0.4 nozzle')]:
    j=get(k,n)
    if k=='process':
        j.update(enable_support='1',support_type='tree(auto)',support_threshold_angle='45',support_on_build_plate_only='0')
    (p/(k+'.json')).write_text(json.dumps(j,indent=2))
# Known closed cube as a CLI control.
verts=[(120,120,0),(140,120,0),(140,140,0),(120,140,0),(120,120,20),(140,120,20),(140,140,20),(120,140,20)]
faces=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
with (p/'cli_control.stl').open('w') as f:
    f.write('solid control\n')
    for ids in faces:
        f.write('facet normal 0 0 0\nouter loop\n')
        for i in ids: f.write('vertex %g %g %g\n'%verts[i])
        f.write('endloop\nendfacet\n')
    f.write('endsolid control\n')
