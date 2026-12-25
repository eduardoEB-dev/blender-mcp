import zipfile,re
from pathlib import Path
from PIL import Image
W=Path('Projects/SnoopyCandle/Scripts/chubbybeagle_print_work');R=Path('Projects/SnoopyCandle/Renders/2026-11-15_print-optimize')
# Use current part previews in all plates, and ensure root thumbnail relationships resolve.
for p in [W/'ChubbyBeagleCandleHolder_X2D_prepared.3mf',Path('Projects/SnoopyCandle/STL/ChubbyBeagle/ChubbyBeagleCandleHolder_X2D_optimized.3mf')]:
 tmp=p.with_suffix('.tmp.3mf')
 with zipfile.ZipFile(p) as zi,zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zo:
  ms=zi.read('Metadata/model_settings.config').decode()
  ms=re.sub(r'(<metadata key="plater_id" value="(\d+)"/>)',lambda m:m.group(1)+f'\n    <metadata key="thumbnail_file" value="Metadata/plate_{m.group(2)}.png"/>',ms)
  for i in zi.infolist():
   if i.filename.startswith('Metadata/plate_') and i.filename.endswith('.png'):continue
   zo.writestr(i.filename,ms.encode() if i.filename=='Metadata/model_settings.config' else zi.read(i.filename))
  for n in range(1,9):zo.writestr(f'Metadata/plate_{n}.png',(R/f'plate_{n}.png').read_bytes())
  im=Image.open(R/'plate_1.png');im.thumbnail((128,128));import io;b=io.BytesIO();im.save(b,format='PNG');zo.writestr('Metadata/plate_1_small.png',b.getvalue())
 tmp.replace(p)
print('added all thumbnail resources')
