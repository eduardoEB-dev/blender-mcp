import sys,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.ops import polygonize, unary_union
from shapely.geometry import LineString
def load(p,tpl):
    d=np.fromfile(p,dtype=np.uint8); n=int(np.frombuffer(d[80:84],np.uint32)[0])
    T=np.frombuffer(d[84:84+n*50].tobytes(),dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]))['v'].astype(float)
    if tpl: T=np.stack([T[...,0]+93,25.5-T[...,1],13-T[...,2]],-1)
    return T
def sec(T,axis,val):
    a=T[:,:,axis]-val; segs=[]
    for tri,s in zip(T,a):
        pts=[tri[i]+s[i]/(s[i]-s[(i+1)%3])*(tri[(i+1)%3]-tri[i]) for i in range(3) if (s[i]>0)!=(s[(i+1)%3]>0)]
        if len(pts)==2:
            o=[k for k in range(3) if k!=axis]; a0=np.round(pts[0][o],3);a1=np.round(pts[1][o],3)
            if (a0!=a1).any(): segs.append(LineString([a0,a1]))
    return unary_union(list(polygonize(unary_union(segs))))
O=load(sys.argv[1],0); Ts=[(f.split("/")[-1][:-4],load(f,0)) for f in sys.argv[2:]]
fig,ax=plt.subplots(2,3,figsize=(18,10))
for r,(axis,val,xl,yl,t) in enumerate([(2,8,(66,82),(36,53),"top view slice z8 (side wall)"),(0,93,(36,53),(-1,27),"lengthwise slice x93 center")]):
    for c,(nm,T) in enumerate([("ORIGINAL",O)]+Ts):
        g=sec(T,axis,val); a=ax[r][c]
        for p in getattr(g,'geoms',[g]):
            a.fill(*p.exterior.xy,color="#bbb",ec="k")
            for h in p.interiors: a.fill(*h.xy,color="w",ec="k")
        a.set_aspect(1); a.set_xlim(*xl); a.set_ylim(*yl); a.set_title(f"{nm}: {t}")
plt.savefig(sys.argv[0].replace("cmp.py","../compare.png"),dpi=90)
