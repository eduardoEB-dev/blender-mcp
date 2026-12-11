import numpy as np, sys
from shapely.ops import polygonize, unary_union
from shapely.geometry import LineString
p=sys.argv[1]
d=np.fromfile(p,dtype=np.uint8)
n=int(np.frombuffer(d[80:84],np.uint32)[0])
rec=np.frombuffer(d[84:84+n*50].tobytes(),dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]))
T=rec['v'].astype(float)
def section(axis,val):
    a=T[:,:,axis]-val
    segs=[]
    for tri,s in zip(T,a):
        pts=[]
        for i in range(3):
            j=(i+1)%3
            if (s[i]>0)!=(s[j]>0):
                t=s[i]/(s[i]-s[j]); pts.append(tri[i]+t*(tri[j]-tri[i]))
        if len(pts)==2:
            o=[k for k in range(3) if k!=axis]
            a0=np.round(pts[0][o],3);a1=np.round(pts[1][o],3)
            if (a0!=a1).any(): segs.append(LineString([a0,a1]))
    return unary_union(list(polygonize(unary_union(segs))))
for y in [-25.4,-24,-22,-19,-15,-10,0,10,18,24,25.3]:
    g=section(1,y)
    # g in (x,z). report inner cavity: at z=0 find x extents of empty space
    from shapely.geometry import LineString as L
    out=[]
    for z in [-12,-8,-4,0,4,8,11]:
        line=L([(-30,z),(30,z)]); inter=line.intersection(g)
        segs=[ (round(s.coords[0][0],2),round(s.coords[-1][0],2)) for s in getattr(inter,'geoms',[inter]) if not s.is_empty]
        out.append((z,sorted(segs)))
    print("Y",y,"area",round(g.area,1)); 
    for o in out: print("   z",o[0],o[1])
