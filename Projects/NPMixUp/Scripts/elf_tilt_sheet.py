from PIL import Image
D='Renders/2026-12-10_elf-tilt/'; s=Image.new('RGB',(2200,2200))
for i,n in enumerate(('c_boy_trophy','c_girl_trophy','c_pipe','g_pipe')): s.paste(Image.open(D+n+'.png').convert('RGB').point(lambda v:min(255,int(v*1.35))),(i%2*1100,i//2*1100))
s.save(D+'sheet_tilt.png')
