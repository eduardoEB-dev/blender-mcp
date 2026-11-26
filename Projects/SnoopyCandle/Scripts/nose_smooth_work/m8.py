import bpy, bmesh, numpy as np
WD=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl=np.load(WD+r"\plane.npy"); n=pl[:3]; d0=pl[3]
cen=np.array([462.955,-73.308,221.626]); cen=cen-(cen@n-d0)*n
u=np.cross(n,[0,0,1.0]); u/=np.linalg.norm(u); w=np.cross(n,u)
o=bpy.data.objects["V5_PlushNose"]; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
def fr(p): p=np.array(p)-cen; return np.array([p@u,p@w,p@n])
for f in bm.faces:
    c=fr(f.calc_center_median())
    if -9<c[0]<9 and -3.5<c[1]<3.8 and c[2]>-6 and (abs(c[0])>1.5):
        nn=np.array(f.normal)
        print("c",c.round(2),"n.n",round(float(nn@n),3),"z",[round(float(fr(v.co)[2]),2) for v in f.verts], "area",round(f.calc_area(),2))
