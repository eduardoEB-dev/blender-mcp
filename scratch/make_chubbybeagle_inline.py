from pathlib import Path
import zipfile,re
p=Path('Projects/SnoopyCandle/STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf');tmp=p.with_name('ChubbyBeagleCandleHolder_X2D_inline_test.3mf')
with zipfile.ZipFile(p) as z,zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zo:
 main=z.read('3D/3dmodel.model').decode();meshes=[]
 for n in z.namelist():
  if n.startswith('3D/Objects/') and n.endswith('.model'):
   xml=z.read(n).decode();meshes.extend(re.findall(r'<object\b.*?</object>',xml,re.S))
 main=main.replace('<resources>','<resources>\n'+'\n'.join(meshes),1);main=re.sub(r' p:path="[^"]+"','',main)
 for n in z.namelist():
  if n.startswith('3D/Objects/') or n=='3D/_rels/3dmodel.model.rels':continue
  zo.writestr(n,main.encode() if n=='3D/3dmodel.model' else z.read(n))
print('created inline package',tmp)
s=Path('scratch/slice_chubbybeagle_all.py').read_text().replace('ChubbyBeagleCandleHolder_X2D_optimized.3mf','ChubbyBeagleCandleHolder_X2D_inline_test.3mf').replace("out=root/'slice_all'","out=root/'slice_inline'").replace("'slice_all_python.log'","'slice_inline_python.log'");Path('scratch/slice_chubbybeagle_inline.py').write_text(s)
