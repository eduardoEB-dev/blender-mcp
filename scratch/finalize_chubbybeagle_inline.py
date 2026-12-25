from pathlib import Path
p=Path('Projects/SnoopyCandle/Scripts/build_chubbybeagle_print.py');s=p.read_text().replace('import numpy as np,json,zipfile,uuid,math,sys','import numpy as np,json,zipfile,uuid,math,sys,re')
needle="with zipfile.ZipFile(DEST,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zo:"
insert="""# Keep mesh resources inline: Bambu's external-resource importer crashes on
# this hand-built package; the equivalent standard core resources slice correctly.
mesh_resources=[]
for path in list(files):
 if path.startswith('3D/Objects/'):
  mesh_resources.extend(re.findall(r'<object\\b.*?</object>',files.pop(path).decode(),re.S))
main_text=files['3D/3dmodel.model'].decode().replace('<resources>','<resources>\\n'+'\\n'.join(mesh_resources),1)
main_text=re.sub(r' p:path=\"[^\"]+\"','',main_text)
files['3D/3dmodel.model']=main_text.encode()
files.pop('3D/_rels/3dmodel.model.rels',None)
"""
assert needle in s;s=s.replace(needle,insert+needle);p.write_text(s)
# Convert the prepared and optimized packages to the same verified inline resource layout.
import zipfile,re
for f in [Path('Projects/SnoopyCandle/Scripts/chubbybeagle_print_work/ChubbyBeagleCandleHolder_X2D_prepared.3mf'),Path('Projects/SnoopyCandle/STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf')]:
 tmp=f.with_suffix('.inline.tmp.3mf')
 with zipfile.ZipFile(f) as zi,zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zo:
  main=zi.read('3D/3dmodel.model').decode();parts=[]
  for n in zi.namelist():
   if n.startswith('3D/Objects/'):parts.extend(re.findall(r'<object\b.*?</object>',zi.read(n).decode(),re.S))
  main=main.replace('<resources>','<resources>\n'+'\n'.join(parts),1);main=re.sub(r' p:path="[^"]+"','',main)
  for n in zi.namelist():
   if n.startswith('3D/Objects/') or n=='3D/_rels/3dmodel.model.rels':continue
   zo.writestr(n,main.encode() if n=='3D/3dmodel.model' else zi.read(n))
 tmp.replace(f)
print('Final package uses validated inline resources')
