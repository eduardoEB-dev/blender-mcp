from PIL import Image
D='Renders/2026-12-09_elf-colours/'
for n,t in (('sheet_close.png',['face','bell','collar','hair','earR','fringe']),('sheet_views.png',['trophy','front','trophy_obl','left','right','top'])):
    s=Image.new('RGB',(3300,2200))
    for i,x in enumerate(t): s.paste(Image.open(D+'c_'+x+'.png').convert('RGB'),(i%3*1100,i//3*1100))
    s.resize((2200,1466)).save(D+n)
