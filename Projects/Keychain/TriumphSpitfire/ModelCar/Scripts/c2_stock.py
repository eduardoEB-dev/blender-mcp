"""Measure C2 interface stock on the unmodified mesh."""
from pathlib import Path
import sys,numpy as np,json
P=Path(__file__).resolve().parents[1]
sys.argv=[__file__,str(P)]
exec((P/'Scripts/s01_measure.py').read_text().split('def r3')[0])
v,f,h=load()
tri=v[f]
def probe(x,y,z,axis,r=2.25):
 # Ray crossings along coordinate axis
 a,b=(axis+1)%3,(axis+2)%3
 p=[x,y,z]
 m=(tri[:,:,a].min(1)<=p[a]+r)&(tri[:,:,a].max(1)>=p[a]-r)&(tri[:,:,b].min(1)<=p[b]+r)&(tri[:,:,b].max(1)>=p[b]-r)
 t=tri[m];o=t[:,0];u=t[:,1]-o;w=t[:,2]-o
 det=u[:,a]*w[:,b]-u[:,b]*w[:,a]
 hits=[]
 for theta in np.linspace(0,2*np.pi,64,endpoint=False):
  l=p[a]+r*np.cos(theta)-o[:,a];d=p[b]+r*np.sin(theta)-o[:,b]
  with np.errstate(invalid='ignore',divide='ignore'):
   i=(l*w[:,b]-d*w[:,a])/det;j=(d*u[:,a]-l*u[:,b])/det
   k=(i>=0)&(j>=0)&(i+j<1)
   pts=np.sort((o[:,axis]+i*u[:,axis]+j*w[:,axis])[k])
  hits.append(pts)
 return hits
results=[]
for pt,axis in [((-16,-22,56.5),2),((16,-22,56.5),2),((-8,59.5,53),2),((8,59.5,53),2),((18.4,-12,48),1)]:
 hits=probe(*pt,axis,1.05 if axis==2 and pt[2]==53 else 2.25)
 spans=[next(((a,b) for a,b in zip(t[::2],t[1::2]) if a<=pt[axis]<=b),[np.nan,np.nan]) for t in hits]
 results.append(dict(center=pt,axis=axis,common_stock=[np.max(spans,axis=0)[0],np.min(spans,axis=0)[1]]))
print(results)
(P/"Validation/C2_stock.json").write_text(json.dumps(results,indent=2))

