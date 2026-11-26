"""Read gimp-mcp lace SVGs (M/L/C/Z, evenodd). Returns per-path list of rings in viewBox units; ring_mask rasterizes."""
import re, numpy as np
from PIL import Image, ImageDraw
ROOT='G:/gimp-mcp/Projects/BetterResolution/Glove/SVG/Laces/Final/'
def rings(d,n=6):
    tok=re.findall(r'[MLCZz]|-?\d+\.?\d*(?:e-?\d+)?',d); i=0; out=[]; cur=[]; cmd=None
    while i<len(tok):
        if tok[i] in 'MLCZz': cmd=tok[i]; i+=1
        if cmd in 'Zz':
            if cur: out.append(np.array(cur))
            cur=[]; cmd=None; continue
        if cmd=='M':
            if cur: out.append(np.array(cur))
            cur=[(float(tok[i]),float(tok[i+1]))]; i+=2; cmd='L'
        elif cmd=='L':
            cur.append((float(tok[i]),float(tok[i+1]))); i+=2
        elif cmd=='C':
            p=np.array(cur[-1]); a,b,c=[np.array((float(tok[i+k]),float(tok[i+k+1]))) for k in (0,2,4)]; i+=6
            for t in np.linspace(0,1,n+1)[1:]:
                cur.append(tuple((1-t)**3*p+3*(1-t)**2*t*a+3*(1-t)*t*t*b+t**3*c))
        else: i+=1
    if cur: out.append(np.array(cur))
    return out
def load(view,layer):
    s=open(f'{ROOT}Laces_{view}/Laces_{view}_{layer}.svg').read()
    vb=[float(v) for v in re.search(r'viewBox="([^"]+)"',s).group(1).split()]
    mm=[float(v) for v in re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"',s).groups()]
    return vb,mm,[rings(d) for d in re.findall(r'<path[^>]*\bd="([^"]+)"',s)]
def ring_mask(paths,fn,shape):
    """evenodd raster. fn maps Nx2 svg pts -> pixel xy."""
    a=np.zeros(shape,bool)
    for rs in paths:
        for r in rs:
            im=Image.new('1',(shape[1],shape[0]),0); ImageDraw.Draw(im).polygon([tuple(p) for p in fn(r)],fill=1)
            a^=np.asarray(im)
    return a
if __name__=='__main__':
    for v in ('Front','Back','Left','Right'):
        for l in ('Black','Outline'):
            vb,mm,P=load(v,l); pts=np.vstack([r for rs in P for r in rs])
            print(v,l,'vb',vb,'mm',mm,'paths',len(P),'rings',sum(len(r) for r in P),'bbox',pts.min(0).round(0),pts.max(0).round(0))
