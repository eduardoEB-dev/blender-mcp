import bpy, numpy as np
o=bpy.data.objects["V5_PlushNose"]; mw=o.matrix_world
V=np.array([mw@v.co for v in o.data.vertices])
n=np.array([0.012,0.914,-0.406]); n/=np.linalg.norm(n); d0=-151.635
dv=V@n
fl=np.abs(dv-d0)<0.01
cen=V[fl].mean(0); cen=cen-((cen@n)-d0)*n
u=np.cross(n,[0,0,1.0]); u/=np.linalg.norm(u); w=np.cross(n,u)
P=V-cen; x=P@u; y=P@w; z=dv-d0  # z<=0 toward front
rho=np.hypot(x,y); th=np.degrees(np.arctan2(y,x))
print("cen",cen.round(3),"u",u.round(3),"w",w.round(3), "flat verts",fl.sum())
np.save(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work\frame.npy",np.r_[cen,u,w,n,[d0]])
for a in range(-180,180,20):
    m=(th>=a)&(th<a+20)
    row=[f"{a:5d}"]
    row.append(f"flat {rho[m&fl].max():.2f}" if (m&fl).any() else "flat -")
    for zz in [0,-0.25,-0.5,-1,-1.5,-2,-3,-4,-6]:
        s=m&(np.abs(z-zz)<0.12)&~fl
        row.append(f"{zz}:{rho[s].max():.2f}" if s.any() else f"{zz}:-")
    print(" ".join(row))
