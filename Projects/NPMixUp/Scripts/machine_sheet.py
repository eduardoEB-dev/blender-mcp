import sys
from PIL import Image
D='Renders/'+(sys.argv[1] if len(sys.argv)>1 else '2026-12-09_machine')+'/'
for n,c,t in (('sheet_views.png',4,['boy_trophy','girl_trophy','boy_trophy_obl','girl_trophy_oblL','front','left','right','top']),('sheet_close.png',5,['globe','gauge','buttons','cloud','chimney','crack','pipe','bolts','puffs','low'])):
    s=Image.new('RGB',(c*700,1400))
    for i,x in enumerate(t): s.paste(Image.open(D+'c_'+x+'.png').convert('RGB').resize((700,700),Image.LANCZOS),(i%c*700,i//c*700))
    s.save(D+n)
