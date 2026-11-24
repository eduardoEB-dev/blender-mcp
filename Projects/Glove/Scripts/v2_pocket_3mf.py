"""Swap Glove_Pocket mesh + transferred paint into a copy of GloveV2Test.3mf. Source file untouched."""
import re,sys,zipfile,numpy as np
SRC='STL/GloveV2Test.3mf'; DST='STL/GloveV2_Pocket.3mf'; d=np.load(sys.argv[1]); v,t,p=d['v'],d['t'],d['p']
z=zipfile.ZipFile(SRC); M='3D/Objects/object_1.model'; s=z.read(M).decode(); cfg=z.read('Metadata/model_settings.config').decode()
vx=''.join(f'     <vertex x="{a:.9g}" y="{b:.9g}" z="{c:.9g}"/>\n' for a,b,c in v)
tx=''.join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"'+(f' paint_color="{k}"' if k else '')+'/>\n' for (a,b,c),k in zip(t.tolist(),p.tolist()))
s,n=re.subn(r'<vertices>.*</vertices>',lambda m:'<vertices>\n'+vx+'    </vertices>',s,flags=re.S); assert n==1
s,n=re.subn(r'<triangles>.*</triangles>',lambda m:'<triangles>\n'+tx+'    </triangles>',s,flags=re.S); assert n==1
cfg,n=re.subn(r'face_count="95158"',f'face_count="{len(t)}"',cfg); assert n==2
with zipfile.ZipFile(DST,'w',zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        o.writestr(i.filename,s.encode() if i.filename==M else cfg.encode() if i.filename.endswith('model_settings.config') else z.read(i.filename))
print('wrote',DST,len(v),len(t))
