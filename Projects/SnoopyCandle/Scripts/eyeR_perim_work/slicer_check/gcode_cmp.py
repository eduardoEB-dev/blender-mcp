# Compare Bambu plate-1 gcode (orig vs new head) in socket regions: per-feature extrusion length, tiny wall islands, gap infill, support; toolpath images of sample layers.
import re, math, collections, sys, os
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D=os.path.dirname(os.path.abspath(__file__))
CX,CY,Z0=462.78,-10.92,45.0   # world bbox centre xy, world min z (print = world - c + 128, z - 45)
EYES={'EyeR':(479.07-CX+128,-53.40-CY+128),'EyeL':(446.674-CX+128,-53.40-CY+128)}; ZE=245.14-Z0
R_SOCK=20; R_BAND=28
def region(x,y):
    k,d=min(((k,math.hypot(x-ex,y-ey)) for k,(ex,ey) in EYES.items()),key=lambda q:q[1])
    return k+'_socket' if d<R_SOCK else (k+'_band' if d<R_BAND else None)
def parse(fn):
    layers=collections.OrderedDict(); z=0; feat=None; x=y=0; e_abs=False; cur=None
    stats=collections.defaultdict(collections.Counter); islands=collections.Counter(); paths=collections.defaultdict(list)
    loop=[]  # current wall loop segments (for island size)
    def flush_loop():
        if loop and feat in ('Outer wall','Inner wall'):
            L=sum(s[4] for s in loop); r=region(*loop[0][:2])
            if r and L<3.0 and ZE-28<z<ZE+28: islands[r]+=1
        loop.clear()
    with open(fn,encoding='utf-8',errors='ignore') as f:
        for line in f:
            if line.startswith('; Z_HEIGHT:') or line.startswith(';Z:'):
                z=float(line.split(':')[1]); continue
            if line.startswith('; FEATURE:'): flush_loop(); feat=line.split(':',1)[1].strip(); continue
            if line[:3] in ('G1 ','G0 ','G2 ','G3 '):
                d=dict((m[0],float(m[1:])) for m in line.split(';')[0].split()[1:] if m[0] in 'XYZE' and len(m)>1)
                nx=d.get('X',x); ny=d.get('Y',y)
                if 'Z' in d: z=d['Z'] if d['Z']>0 else z
                if d.get('E',0)>0 and line[:3]!='G0 ':
                    L=math.hypot(nx-x,ny-y)
                    if ZE-28<z<ZE+28:
                        r=region((x+nx)/2,(y+ny)/2)
                        if r: stats[r][feat]+=L
                        if abs(z-ZE)<26: paths[round(z,2)].append((x,y,nx,ny,feat))
                    loop.append((x,y,nx,ny,L))
                else: flush_loop()
                x,y=nx,ny
    return stats,islands,paths
res={t:parse(os.path.join(D,'out_'+t,'plate_1.gcode')) for t in ('orig','new')}
lines=[]
for r in ('EyeL_socket','EyeR_socket','EyeL_band','EyeR_band'):
    a=res['orig'][0][r]; b=res['new'][0][r]
    feats=sorted(set(a)|set(b))
    lines.append('%s: tiny wall islands (<3 mm loop) orig %d new %d'%(r,res['orig'][1][r],res['new'][1][r]))
    for f in feats: lines.append('   %-24s orig %8.1f mm  new %8.1f mm'%(f,a[f],b[f]))
txt='\n'.join(lines); open(os.path.join(D,'gcode_cmp.out'),'w').write(txt); print(txt)
# images: 4 layers through sockets, both eyes window
col={'Outer wall':'#1f77b4','Inner wall':'#9ecae1','Gap infill':'#d62728','Overhang wall':'#ff7f0e','Support':'#2ca02c','Support interface':'#98df8a','Sparse infill':'#dddddd','Internal solid infill':'#bbbbbb','Bridge':'#9467bd','Top surface':'#8c564b','Bottom surface':'#e377c2'}
OUT='G:/Blender/blender-mcp/Projects/SnoopyCandle/Renders/2026-11-24_eyes-slicer/'; os.makedirs(OUT,exist_ok=True)
for dz in (-12,-6,0,6,12):
    fig,axs=plt.subplots(1,2,figsize=(16,7))
    for ax,t in zip(axs,('orig','new')):
        P=res[t][2]; zs=sorted(q for q in P if any(s_[4]=='Outer wall' for s_ in P[q])); zz=min(zs,key=lambda q:abs(q-(ZE+dz)))
        for x0,y0,x1,y1,f in P[zz]:
            ax.plot([x0,x1],[y0,y1],color=col.get(f,'#444444'),lw=0.6)
        ex=[v[0] for v in EYES.values()]; ey=[v[1] for v in EYES.values()]
        ax.set_xlim(min(ex)-24,max(ex)+24); ax.set_ylim(min(ey)-30,min(ey)+22); ax.set_aspect('equal')
        ax.set_title('%s head - plate 1 layer z=%.2f (world z %.1f)'%('ORIGINAL' if t=='orig' else 'NEW',zz,zz+Z0))
    from matplotlib.lines import Line2D
    fig.legend([Line2D([0],[0],color=c) for c in col.values()],list(col),loc='lower center',ncol=6,fontsize=8)
    fig.tight_layout(rect=(0,0.05,1,1)); fig.savefig(OUT+'gcode_layer_world_z%05.1f.png'%(ZE+dz+Z0),dpi=110); plt.close(fig)
print('images ->',OUT)
