from pathlib import Path
p=Path('Projects/SnoopyCandle/Scripts/build_chubbybeagle_print.py');s=p.read_text().replace("'different_settings_to_system'}","'different_settings_to_system','printable_area'}").replace("cfg[k]=[v[0]]*nf","cfg[k]=[v[1]]*nf").replace('cfg[k]=v[:NV]*nf','cfg[k]=v[NV:2*NV]*nf');s=s.replace("cfg['different_settings_to_system'][0]=';'.join(sorted(settings))", "cfg['filament_multi_colour']=list(cfg['filament_colour'])\ncfg['filament_settings_id']=['Bambu PLA Basic @BBL X2D 0.4 nozzle']*nf\ncfg['different_settings_to_system'][0]=';'.join(sorted(settings))")
p.write_text(s)
# Rebuild only the config in the prepared ZIP, using the builder's exact config section.
scope={};src=s[s.index('ROOT='):s.index('objects=[]')];exec(s[:s.index('objects=[]')],scope)
section=s[s.index("z=zipfile.ZipFile(TEMPLATE)"):s.index("header='<?xml")];exec(section,scope)
import zipfile,json
f=scope['DEST'];tmp=f.with_suffix('.tmp.3mf')
with zipfile.ZipFile(f) as zi,zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zo:
 for item in zi.infolist():zo.writestr(item,json.dumps(scope['cfg'],indent=2).encode() if item.filename=='Metadata/project_settings.config' else zi.read(item.filename))
tmp.replace(f)
print('Corrected printer printable area',scope['cfg']['printable_area'],'filament',scope['cfg']['filament_settings_id'])
