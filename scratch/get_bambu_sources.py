from urllib.request import urlopen
from pathlib import Path
root=Path('scratch/bambu_source');root.mkdir(exist_ok=True)
for rel in ['src/libslic3r/Format/bbs_3mf.cpp','src/libslic3r/Format/3mf.cpp','src/libslic3r/Model.cpp','src/slic3r/GUI/Gizmos/GLGizmoFuzzySkin.cpp','src/libslic3r/TriangleSelector.cpp','src/libslic3r/PrintObject.cpp']:
 data=urlopen('https://raw.githubusercontent.com/bambulab/BambuStudio/master/'+rel,timeout=30).read();(root/Path(rel).name).write_bytes(data)
print('saved sources')
