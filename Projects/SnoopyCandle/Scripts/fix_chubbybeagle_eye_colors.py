"""Correct eye colors without changing any mesh, fitted surface, or unrelated object placement."""
from pathlib import Path
import copy,json,re,uuid,zipfile,hashlib
import numpy as np
import xml.etree.ElementTree as E
ROOT=Path(r'G:\Blender\blender-mcp');W=ROOT/'Projects/SnoopyCandle/Scripts/chubbybeagle_print_work';WORK=W/'eye_color_fix';WORK.mkdir(exist_ok=True)
FINAL=ROOT/'Projects/SnoopyCandle/STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf'
backup=WORK/'ChubbyBeagleCandleHolder_X2D_before_eye_color_fix.3mf'
if not backup.exists():backup.write_bytes(FINAL.read_bytes())
def meta(el,key,value=None):
 found=next((m for m in el.findall('metadata') if m.get('key')==key),None)
 if value is None:return found.get('value') if found is not None else None
 if found is None:found=E.SubElement(el,'metadata',{'key':key})
 found.set('value',str(value));return found

def mat(values):
 v=np.array([float(x) for x in values.split()]);M=np.eye(4);M[:3,:3]=v[:9].reshape(3,3).T;M[:3,3]=v[9:];return M

def fix(p):
 with zipfile.ZipFile(p) as zi:
  main=zi.read('3D/3dmodel.model').decode();ms=E.fromstring(zi.read('Metadata/model_settings.config'));oldmain=main
  assert not any(o.get('id')=='23' for o in ms.findall('object')),'Already corrected'
  new_wrappers=[];new_items=[];new_meta=[];report=[]
  for oldid,newid,domename,cx in [(9,23,'EyeL_dome',100),(10,24,'EyeR_dome',156)]:
   oldmeta=next(o for o in ms.findall('object') if o.get('id')==str(oldid));white=copy.deepcopy(oldmeta);white.set('id',str(newid))
   dome=next(q for q in oldmeta.findall('part') if meta(q,'name')==domename);sub=dome.get('id');white_dome=next(q for q in white.findall('part') if q.get('id')==sub)
   for part in list(white.findall('part')):
    if part is not white_dome:white.remove(part)
   oldmeta.remove(dome)
   meta(white,'name','Eye_Left_Dome_White' if oldid==9 else 'Eye_Right_Dome_White')
   for key in ['extruder','support_filament','support_interface_filament']:meta(white,key,2)
   meta(white_dome,'extruder',2);meta(white,'fuzzy_skin','none');meta(white,'enable_support','0')
   for obj in [oldmeta,white]:
    count=sum(int(q.find('mesh_stat').get('face_count')) for q in obj.findall('part'))
    next(m for m in obj.findall('metadata') if m.get('face_count') is not None).set('face_count',str(count))
   wrapper=re.search(r'<object id="'+str(oldid)+r'"[^>]*>\s*<components>.*?</components></object>',main,re.S)
   assert wrapper,oldid
   component=re.search(r'\s*<component\b[^>]*objectid="'+sub+r'"[^>]*/>',wrapper.group()).group()
   newwrapper=re.sub(r'(<object id=")'+str(oldid)+r'"',r'\g<1>'+str(newid)+'"',wrapper.group(),count=1)
   newwrapper=re.sub(r'(<object[^>]*p:UUID=")[^"]+',lambda m:m.group(1)+str(uuid.uuid5(uuid.NAMESPACE_URL,'ChubbyBeagleWhiteDome/'+domename)),newwrapper,count=1)
   newwrapper=re.sub(r'<components>.*?</components>','<components>'+component+'\n   </components>',newwrapper,flags=re.S)
   main=main[:wrapper.start()]+wrapper.group().replace(component,'')+main[wrapper.end():]
   olditem=re.search(r'<item objectid="'+str(oldid)+r'"[^>]*/>',main).group();tr=re.search(r'transform="([^"]+)"',olditem).group(1);M=mat(tr)
   mesh=re.search(r'<object id="'+sub+r'"[^>]*>.*?</object>',main,re.S).group();v=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',mesh),float)
   current=v@M[:3,:3].T+M[:3,3];c=(current.min(0)+current.max(0))/2
   M[:3,3]+=np.array([307.2+cx-c[0],226-c[1],-current[:,2].min()]);newtr=' '.join(f'{x:.12g}' for x in list(M[:3,:3].T.reshape(-1))+list(M[:3,3]));newitem=olditem.replace('objectid="'+str(oldid)+'"','objectid="'+str(newid)+'"').replace(tr,newtr)
   new_wrappers.append(newwrapper);new_items.append(newitem);new_meta.append(white)
   vprint=v@M[:3,:3].T+M[:3,3];lo=vprint.min(0);hi=vprint.max(0);lo[:2]-=(307.2,0);hi[:2]-=(307.2,0)
   assert lo[0]>=0 and lo[1]>=0 and hi[0]<=256 and hi[1]<=256 and abs(lo[2])<1e-5
   report.append(dict(object=newid,part=domename,filament=2,plate=2,bounds_mm=[lo.tolist(),hi.tolist()]))
  main=main.replace(' </resources>','\n'+'\n'.join(new_wrappers)+'\n </resources>',1).replace(' </build>','\n'+'\n'.join(new_items)+'\n </build>',1)
  insert_at=list(ms).index(ms.find('plate'))
  for ob in new_meta:ms.insert(insert_at,ob);insert_at+=1
  plates=ms.findall('plate');whiteplate=next(p for p in plates if meta(p,'plater_id')=='2');blackplate=next(p for p in plates if meta(p,'plater_id')=='4')
  meta(whiteplate,'plater_name','White feet and smooth eye domes');meta(blackplate,'plater_name','Black ears nose eyes and eyelids')
  for newid in [23,24]:
   ins=E.SubElement(whiteplate,'model_instance')
   for key,value in [('object_id',newid),('instance_id',0),('identify_id',newid)]:meta(ins,key,value)
  xml=E.tostring(ms,encoding='unicode').replace(' />','/>');xml='<?xml version="1.0" encoding="UTF-8"?>\n'+xml
  # Mesh resources and all fuzzy annotations stay byte-identical.
  for part in re.findall(r'<object id="\d+"[^>]*><mesh>.*?</object>',oldmain,re.S):assert part in main
  assert main.count('paint_fuzzy_skin=')==oldmain.count('paint_fuzzy_skin=')==366198
  assert len(ms.findall('object'))==24
  tmp=p.with_suffix('.eye_fix.tmp.3mf')
  with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zo:
   for info in zi.infolist():
    if re.search(r'\.gcode(?:\.md5)?$',info.filename):continue
    data=main.encode() if info.filename=='3D/3dmodel.model' else xml.encode() if info.filename=='Metadata/model_settings.config' else zi.read(info.filename)
    zo.writestr(info.filename,data)
 with zipfile.ZipFile(tmp) as z:assert z.testzip() is None
 tmp.replace(p);return report
reports={}
for p in [FINAL,W/'ChubbyBeagleCandleHolder_X2D_prepared.3mf']:reports[str(p)]=fix(p)
(WORK/'color_fix_report.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports[str(FINAL)],indent=2));print('White domes detached to white plate; black eye/eyelid geometry stays on plate 4.')
