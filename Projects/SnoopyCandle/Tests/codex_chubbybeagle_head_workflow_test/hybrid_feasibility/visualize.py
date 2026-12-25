"""Illustrate measured seam proposals and build poses from unedited source data."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
import numpy as np
from scipy.ndimage import maximum_filter

folder = Path(__file__).parent
source = np.load(folder/"source_triangles.npz")
data = np.load(folder/"visual_data.npz")
metrics = json.loads((folder/"metrics.json").read_text())
core = source["core"]
gx, gy = data["gx"], data["gy"]
blue = np.array([.35,.62,.72])
sand = np.array([.76,.74,.69])
pink = "#c02770"
amber = np.array([.88,.43,.17])
ink = "#233440"

def camera(direction):
    direction = np.array(direction,dtype=float)
    direction /= np.linalg.norm(direction)
    right = np.cross([0,0,1],direction)
    right /= np.linalg.norm(right)
    up = np.cross(direction,right)
    return np.array([right,up,direction]).T

def light(tris,color):
    normals = np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    normals /= np.maximum(np.linalg.norm(normals,axis=1),1e-20)[:,None]
    fixed_light = np.array([-.32,.56,.76])
    tones = .64+.34*np.maximum(normals@fixed_light,0)
    return np.clip(color * tones[:,None] + .085,0,1)

def surfaces(ax, polys, colors, view):
    projected = polys@view
    depth = projected[:,:,2].mean(axis=1)
    order = np.argsort(depth)
    ax.add_collection(PolyCollection(projected[order,:,:2],closed=True,facecolors=colors[order],
                                     edgecolors="face",linewidths=.07,rasterized=True))
    ax.set_xlim(projected[:,:,0].min()-6,projected[:,:,0].max()+6)
    ax.set_ylim(projected[:,:,1].min()-6,projected[:,:,1].max()+6)
    return projected

def seam(ax, segments, view, surface):
    """Approximate line occlusion using a conservative orthographic depth raster."""
    scale = 2.5
    lo = surface[:,:,:2].min(axis=(0,1))-2
    hi = surface[:,:,:2].max(axis=(0,1))+2
    size = np.ceil((hi-lo)*scale).astype(int)
    depth = np.full(tuple(size),-np.inf)
    samples = np.concatenate([surface.reshape(-1,3),surface.mean(axis=1),
                              ((surface+np.roll(surface,-1,axis=1))*.5).reshape(-1,3)])
    pix = ((samples[:,:2]-lo)*scale).astype(int)
    np.maximum.at(depth,(pix[:,0],pix[:,1]),samples[:,2])
    depth = maximum_filter(depth,size=3)
    line = segments@view
    mid = line.mean(axis=1)
    pix = ((mid[:,:2]-lo)*scale).astype(int)
    visible = mid[:,2]>=depth[pix[:,0],pix[:,1]]-3.0
    ax.add_collection(LineCollection(line[visible,:,:2],colors=pink,linewidths=1.65,zorder=10))

def title(ax, text, detail):
    ax.set_title(text,loc="left",fontweight="bold",color=ink,fontsize=13,pad=12)
    ax.text(0,-.025,detail,transform=ax.transAxes,ha="left",va="top",color=ink,fontsize=9)
    ax.set_aspect("equal")
    ax.axis("off")

def main_header(fig, head, subtitle):
    fig.text(.045,.958,head,fontweight="bold",fontsize=22,color=ink,va="top")
    fig.text(.045,.901,subtitle,fontsize=11,color=ink,va="top")

accessories = ["ear_l","ear_r","nose","eye_l","eye_r","tongue"]
context = np.concatenate([source[k] for k in accessories+["arm_l","arm_r"]])
assembled = np.concatenate([core,context])
case = "B45_34"
fig, axes = plt.subplots(1,3,figsize=(15,7.3),facecolor="#f8fafb")
main_header(fig,"ChubbyBeagle neck seam proposal","Uncut V5 exterior. Pink shows the trial height-field intersection. Gray parts provide assembly context.")
for ax, (heading,direction,detail) in zip(axes,[
        ("Front",(.05,-1,.12),"Front follows the candidate chin crease."),
        ("Side",(1,-.05,.14),"Ramp climbs out of the crease near the side/rear."),
        ("Rear",(.12,1,.1),"The broad bed face moves the seam onto the skull.")]):
    view = camera(direction)
    colors = light(assembled,np.vstack([np.tile(blue,(len(core),1)),np.tile(sand,(len(context),1))]))
    surface = surfaces(ax,assembled,colors,view)
    seam(ax,data[f"{case}_cut_segments"],view,surface)
    title(ax,heading,detail)
fig.subplots_adjust(left=.035,right=.985,bottom=.10,top=.83,wspace=.10)
fig.savefig(folder/"hybrid_seam_overlay.png",dpi=170)
plt.close(fig)

def cap_polys(label):
    z = data[f"{label}_z"]
    mask = data[f"{label}_mask"]
    xyz = np.stack([gx,gy,z],axis=-1)
    cell = mask[:-1,:-1]&mask[1:,:-1]&mask[1:,1:]&mask[:-1,1:]
    v = np.stack([xyz[:-1,:-1][cell],xyz[1:,:-1][cell],xyz[1:,1:][cell],xyz[:-1,1:][cell]],axis=1)
    return np.concatenate([v[:,[0,1,2]], v[:,[0,2,3]]])

def plate(extent):
    x,y = extent
    return np.array([[[-x,-y,0],[x,-y,0],[x,y,0]],[[-x,-y,0],[x,y,0],[-x,y,0]]])

def pose(label, upper):
    r = metrics[label]
    slope = r["slope"]
    n = np.array([0,-slope,1.])
    n /= np.linalg.norm(n)
    transform = np.identity(3) if not upper else np.column_stack([[1,0,0],np.cross(n,[1,0,0]),n])
    bed = ((174-slope*r["anchor"])*n[2] if slope else r["seam_z_range"][0]) if upper else 45
    selected = data[f"{label}_head"]
    if not upper:
        selected = ~selected
    original = core[selected]@transform - [0,0,bed]
    support = data[f"{label}_overhang_" + ("head" if upper else "body")][selected]
    cap = cap_polys(label)@transform - [0,0,bed]
    # Center each part in an indicative plate outline, including the rotated coordinates.
    midpoint = (original[:,:,:2].min(axis=(0,1))+original[:,:,:2].max(axis=(0,1)))/2
    original[:,:,:2] -= midpoint
    cap[:,:,:2] -= midpoint
    return original, support, cap

fig, axes = plt.subplots(2,2,figsize=(14,10),facecolor="#f8fafb")
main_header(fig,"ChubbyBeagle print-orientation feasibility",
            "Core pieces at 1:1. Amber flags steep downward exterior; edge aliasing comes from the concept preview. Pink shows the shared interface. Gray shows the 256 mm bed.")
for ax,(label,upper) in zip(axes.ravel(),[("A",True),(case,True),("A",False),(case,False)]):
    original, risky, cap = pose(label,upper)
    polys = np.concatenate([original,cap])
    colors = np.vstack([
                        light(original,np.where(risky[:,None],amber,blue if upper else sand)),
                        np.tile([.76,.43,.58],(len(cap),1))])
    view = camera((.82,-1 if upper else -.72,.83))
    bed_points = (plate((128,128))@view)[:,:,:2]
    ax.add_collection(PolyCollection(bed_points,facecolors="#d5dfe4",edgecolors="none",zorder=0))
    rendered = surfaces(ax,polys,colors,view)
    extent = np.vstack([bed_points.reshape(-1,2),rendered[:,:,:2].reshape(-1,2)])
    ax.set_xlim(extent[:,0].min()-4,extent[:,0].max()+4)
    ax.set_ylim(extent[:,1].min()-4,extent[:,1].max()+4)
    r = metrics[label]
    dims = r["head_xyz" if upper else "body_xyz"]
    foot = r["head_contact" if upper else "body_contact"]/100
    title(ax,("A · Natural crease" if label=="A" else "B · 45° rear plane") + (" / head" if upper else " / torso"),
          " × ".join(f"{d:.1f}" for d in dims)+f" mm  |  {foot:.1f} cm² nominal bed contact")
fig.subplots_adjust(left=.055,right=.975,bottom=.07,top=.84,wspace=.12,hspace=.26)
fig.savefig(folder/"print_orientations.png",dpi=175)
plt.close(fig)

fig, axes = plt.subplots(1,2,figsize=(12,6.4),facecolor="#f8fafb")
main_header(fig,"Head bed contact","Top view in print coordinates. Blue outline is the projected head; magenta is sampled exact-plane contact.")
for ax,label in zip(axes,["A",case]):
    original, _, _ = pose(label,True)
    r = metrics[label]
    slope = r["slope"]
    norm = np.array([0,-slope,1.])
    norm /= np.linalg.norm(norm)
    transform = np.column_stack([[1,0,0],np.cross(norm,[1,0,0]),norm])
    shaped = core[data[f"{label}_head"]]@transform
    midpoint = (shaped[:,:,:2].min(axis=(0,1))+shaped[:,:,:2].max(axis=(0,1)))/2
    xy = original.reshape(-1,3)[::6,:2]
    ax.scatter(*xy.T,color="#96b7c1",s=.15,alpha=.6,rasterized=True)
    contact = data[f"{label}_contact"][:,:2]-midpoint
    ax.scatter(*contact.T,color=pink,s=.7,alpha=.7,rasterized=True)
    center = np.array(r["centroid_head_print"][:2])-midpoint
    ax.scatter(*center,marker="x",s=95,linewidths=2.3,color=ink)
    ax.set_xlim(-90,90)
    ax.set_ylim(-90,90)
    title(ax,"A · Upright" if label=="A" else "B · Rear plane",
          f"Centroid margin to contact hull: {r['head_com_hull_margin']:+.1f} mm")
fig.subplots_adjust(left=.04,right=.98,bottom=.07,top=.82,wspace=.08)
fig.savefig(folder/"head_bed_contact.png",dpi=170)


fig, axes = plt.subplots(2,3,figsize=(15,8.5),facecolor="#f8fafb")
main_header(fig,"Rear seam and transition close-ups",
            "Matched viewing directions and directional lighting on the uncut source. Pink is the trial seam location.")
columns = [(None,"Source exterior"),("A","A · Contoured"),(case,"B · 45° rear plane")]
colors = light(assembled,np.vstack([np.tile(blue,(len(core),1)),np.tile(sand,(len(context),1))]))
for row,(view_vector,target,desc) in enumerate([
    ((1,.12,.08),(48,19,185),"Side transition"),
    ((.15,1,.08),(0,58,192),"Rear skull")]):
    view = camera(view_vector)
    cx, cy, _ = np.array(target) @ view
    for col,(label,header) in enumerate(columns):
        ax = axes[row,col]
        surface = surfaces(ax,assembled,colors,view)
        if label:
            seam(ax,data[f"{label}_cut_segments"],view,surface)
        ax.set_xlim(cx-72,cx+72)
        ax.set_ylim(cy-32,cy+42)
        title(ax,header if row==0 else "",desc)
fig.subplots_adjust(left=.035,right=.985,bottom=.075,top=.83,wspace=.09,hspace=.16)
fig.savefig(folder/"matched_seam_closeups.png",dpi=170)
plt.close(fig)

sections = json.loads((folder/"true_sections.json").read_text())["_TMP_Head_V5SmoothEyes_UpperFace"]
fig, axes = plt.subplots(1,2,figsize=(12,5.3),facecolor="#f8fafb")
main_header(fig,"Seam section through the head and body",
            "True mesh sections in model coordinates. Sampled curves show trial interfaces and the extended B build plane.")
from matplotlib.lines import Line2D
for ax,angle in zip(axes,(90,30)):
    theta = np.radians(angle)
    ax.add_collection(LineCollection(sections[str(angle)],colors=ink,linewidths=1.5))
    axis = np.linspace(-78,78,280)
    from scipy.interpolate import RegularGridInterpolator
    uv = np.column_stack([axis*np.sin(theta),axis*np.cos(theta)])
    for label,color in (("A","#17738e"),(case,pink)):
        f = RegularGridInterpolator((gy[:,0],gx[0,:]),data[f"{label}_z"])
        m = RegularGridInterpolator((gy[:,0],gx[0,:]),data[f"{label}_mask"].astype(float))
        heights = f(uv)
        heights[m(uv)<.65] = np.nan
        ax.plot(axis,heights,color=color,lw=2)
    ax.plot(axis,140+axis*np.sin(theta),color=pink,lw=1,ls=":")
    ax.set_title("Front to back" if angle==90 else "Diagonal at 30°",loc="left",fontweight="bold",color=ink)
    ax.set_xlim(-80,80)
    ax.set_ylim(145,224)
    ax.set_aspect("equal")
    ax.set_xlabel("Signed distance from neck axis (mm)")
    ax.set_ylabel("Model Z (mm)")
    ax.grid(alpha=.2)
fig.legend([Line2D([0],[0],color=c,lw=2) for c in [ink,"#17738e",pink]],
           ["Source section","A · Contoured interface","B · Hybrid interface"],loc="lower center",ncol=3,frameon=False)
fig.subplots_adjust(left=.08,right=.96,bottom=.19,top=.82,wspace=.24)
fig.savefig(folder/"hybrid_sections.png",dpi=170)
plt.close(fig)

