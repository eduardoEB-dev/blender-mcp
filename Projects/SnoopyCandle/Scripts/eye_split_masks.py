# Eye split step 2 (local python): masks + black-piece bottom surface from eye_split_<E>.npz and picks (Parts/Eyes.md).
# white = inside outline loop; black = inside lid+pupil pick outline; Hbase = Laplace fill of top surface under black;
# black bottom = Hbase - DEPTH. Grown (clearance) versions for channels. Writes eye_split_<E>_m.npz + png check.
import numpy as np, re, json, sys
from scipy import ndimage as nd
from matplotlib.path import Path
sys.path.insert(0, r"D:\Blender\blender-mcp\Projects\Workflows\Seam Cut")
import sc_core
D=r"D:\Blender\blender-mcp\Projects\SnoopyCandle"
DEPTH=0.8; CLR=0.12; TH=float(sys.argv[2]) if len(sys.argv)>2 else 0.35
txt=open(D+r"\Parts\Eyes.md").read(); blocks=re.findall(r'\[\[.*?\]\]',txt,re.S)
import tempfile, os
for k,E in enumerate(("L","R")):
    d=dict(np.load(D+rf"\Scripts\eye_split_{E}.npz"))
    O,n,e1,e2,us,vs,H=d["O"],d["n"],d["e1"],d["e2"],d["us"],d["vs"],d["H"]; st=us[1]-us[0]
    UU,VV=np.meshgrid(us,vs); pts=np.c_[UU.ravel(),VV.ravel()]
    white=Path(d["loop_uv"]).contains_points(pts).reshape(H.shape)
    tf=os.path.join(tempfile.gettempdir(),f"eyepk_{E}.md"); open(tf,"w").write(blocks[k])
    r=sc_core.order_picks(tf); Q=r["points"]
    quv=np.c_[(Q-O)@e1,(Q-O)@e2]
    black=Path(quv).contains_points(pts).reshape(H.shape)
    poly=black.copy()
    def hfill(mask):
        Hb=np.where(mask,np.nan,H)
        Hb0=np.where(np.isnan(Hb),np.nanmean(H[nd.binary_dilation(mask,iterations=3)&~mask]),Hb)
        for _ in range(4000):
            A=(np.roll(Hb0,1,0)+np.roll(Hb0,-1,0)+np.roll(Hb0,1,1)+np.roll(Hb0,-1,1))/4
            Hb0[mask]=A[mask]
        return Hb0
    # lid/pupil = raised over smooth base, near the pick outline; 2 passes so base ignores the bumps
    zone=nd.binary_dilation(poly,iterations=6)
    # lid outer-end knob sits past the picks: 2.5 mm disk at the lid/outline crossing (bead loop pt 0 = mid in lid)
    kp=d["loop_uv"][0]
    zone|=(UU-kp[0])**2+(VV-kp[1])**2<2.5**2
    Hb0=hfill(zone)
    black=zone&(H-Hb0>TH)
    lab,nl=nd.label(black); keep=[i for i in range(1,nl+1) if (poly&(lab==i)).sum()>50]
    black=np.isin(lab,keep); black=nd.binary_fill_holes(nd.binary_closing(black,iterations=2))
    # grow 0.35 mm: takes lid/pupil undercut flanks (not in top heightfield) into black
    # grow 0.35 mm sideways+up, not down (-v): takes lid top-side flank; user 2026-11-15 cut the lower-side grow off by hand on L
    GROW=float(os.environ.get("ES_GROW","0.35")); k=int(round(GROW/st))
    if k>0:
        yy,xx=np.mgrid[-k:k+1,-k:k+1]; se=(xx**2+yy**2<=k*k)&(yy>=0)   # half disk: sideways + up, no downward grow
        black=nd.binary_dilation(black,structure=se)
    uf=D+rf"\Scripts\_eye{E}_user_black.npz"
    if os.path.exists(uf):   # user hand-edited outline (L, 2026-11-15) wins
        black=nd.binary_fill_holes(nd.binary_opening(np.load(uf)["F"],iterations=1)); print(E,"using user outline")
    Hb0=hfill(nd.binary_dilation(black,iterations=2))
    bot=Hb0-DEPTH
    clr_cells=max(1,int(round(CLR/st)))
    black_g=nd.binary_dilation(black,iterations=clr_cells)
    white_g=nd.binary_dilation(white,iterations=clr_cells)
    np.savez(D+rf"\Scripts\eye_split_{E}_m.npz",white=white,white_g=white_g,black=black,black_g=black_g,bot=bot,bot_g=bot-CLR,Hbase=Hb0)
    print(E,"gaps",r["gaps"],"white cells",white.sum(),"black cells",black.sum(),"black in white %.0f%%"%(100*(black&white).sum()/black.sum()),
          "lid/pupil height over base max %.2f"%np.nanmax(np.where(black,H-Hb0,np.nan)))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(14,7))
    Hc=np.clip(H,np.nanpercentile(H[white],1),np.nanpercentile(H[white],99))
    ax[0].imshow(Hc,origin='lower',cmap='gray'); ax[0].contour(white,[0.5],colors='r'); ax[0].contour(black,[0.5],colors='c')
    ax[0].plot((quv[:,0]-us[0])/st,(quv[:,1]-vs[0])/st,'y.',ms=3)
    ax[1].imshow(np.where(black,H-Hb0,np.nan),origin='lower'); ax[1].set_title("lid/pupil height over filled base")
    plt.savefig(sys.argv[1]+f"/mask_{E}.png",dpi=70)
    # crease fit: distance from each pick to black-mask edge (mm), + = pick outside mask
    edge=black^nd.binary_erosion(black)
    ey,ex=np.nonzero(edge); EP=np.c_[us[ex],vs[ey]]
    from scipy.spatial import cKDTree
    dd,_=cKDTree(EP).query(quv)
    print(E,"pick->mask edge mm median %.2f p90 %.2f max %.2f"%(np.median(dd),np.percentile(dd,90),dd.max()))
