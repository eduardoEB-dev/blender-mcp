from pathlib import Path
import zipfile,re
root=Path('Projects/SnoopyCandle/Scripts/chubbybeagle_print_work');z=zipfile.ZipFile('Projects/SnoopyCandle/STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf')
for id,label,pn in [(1,'body',1),(2,'feet',2),(11,'hat',5)]:
 main=z.read('3D/3dmodel.model').decode();ms=z.read('Metadata/model_settings.config').decode();ob=re.search(r'<object id="'+str(id)+r'"[^>]*>.*?</object>',main,re.S).group();item=re.search(r'<item objectid="'+str(id)+r'"[^>]*/>',main).group();a=re.search(r'transform="([^"]+)"',item).group(1).split();i=pn-1;a[9]=str(float(a[9])-(i%3)*307.2);a[10]=str(float(a[10])+(i//3)*307.2);item=re.sub('transform="[^"]+"','transform="'+' '.join(a)+'"',item);main=re.sub(r'<resources>.*?</resources>','<resources>'+ob+'</resources>',main,flags=re.S);main=re.sub('<build>.*?</build>','<build>'+item+'</build>',main,flags=re.S)
 obj=re.search('<object id="'+str(id)+'">.*?</object>',ms,re.S).group();plate=re.findall('<plate>.*?</plate>',ms,re.S)[pn-1];plate=plate.replace('key="plater_id" value="'+str(pn)+'"','key="plater_id" value="1"');ms='<?xml version="1.0" encoding="UTF-8"?><config>'+obj+plate+'<assemble/></config>'
 with zipfile.ZipFile(root/f'test_{label}_only.3mf','w',zipfile.ZIP_DEFLATED) as zo:
  for entry in z.infolist():
   if entry.filename.startswith('3D/Objects/') and entry.filename!=f'3D/Objects/object_{id}.model':continue
   data=z.read(entry.filename)
   if entry.filename=='3D/3dmodel.model':data=main.encode()
   if entry.filename=='Metadata/model_settings.config':data=ms.encode()
   if entry.filename=='3D/_rels/3dmodel.model.rels':data=('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/Objects/object_'+str(id)+'.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>').encode()
   zo.writestr(entry.filename,data)
print('built isolated tests')
p=Path('scratch/slice_chubbybeagle_minimal.py');s=p.read_text().replace('test_tongue_only.3mf','test_body_only.3mf').replace("out=root/'slice_tongue'","out=root/'slice_body'").replace("'slice_tongue_python.log'","'slice_body_python.log'");Path('scratch/slice_chubbybeagle_body.py').write_text(s)
