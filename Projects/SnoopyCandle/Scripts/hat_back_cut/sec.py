import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M={k:(lambda z:(z["v"],z["t"]))(np.load("ok/"+k+".npz")) for k in("Hat","Cuff","Brim","Head","EarL","EarR")}
for k,(v,t) in M.items(): print(k,v.min(0).round(2),v.max(0).round(2),len(t))
C=dict(Hat="saddlebrown",Cuff="tab:orange",Brim="tab:green",Head="tab:blue",EarL="k",EarR="k")
def sec(v,t,p,n):
    d=(v-p)@n; q=d[t]; s=q>0; m=(s.any(1))&(~s.all(1)); out=[]
    for tri,dd in zip(t[m],q[m]):
        P=[]
        for a,b in((0,1),(1,2),(2,0)):
            if (dd[a]>0)!=(dd[b]>0): f=dd[a]/(dd[a]-dd[b]); P.append(v[tri[a]]*(1-f)+v[tri[b]]*f)
        out.append(P)
    return np.array(out)
def draw(ax,p,n,i,j,ks=C):
    from matplotlib.collections import LineCollection
    for k in ks:
        s=sec(*M[k],np.array(p,float),np.array(n,float))
        if len(s): ax.add_collection(LineCollection(s[:,:,[i,j]],colors=C[k],lw=1))
    ax.set_aspect("equal"); ax.autoscale(); ax.grid(alpha=.4); ax.minorticks_on()
if __name__=="__main__":
    f,a=plt.subplots(2,1,figsize=(16,16))
    draw(a[0],(456,0,0),(1,0,0),1,2); a[0].set_xlim(-110,95); a[0].set_ylim(235,325); a[0].set_title("side section x=456 (y: neg=front?)")
    draw(a[1],(0,5,0),(0,1,0),0,2); a[1].set_xlim(360,560); a[1].set_ylim(235,325); a[1].set_title("front section y=5"); plt.tight_layout(); plt.savefig("s1.png",dpi=70)
    f,a=plt.subplots(2,3,figsize=(24,16))
    for x,z in zip(a.flat,(263,268,275,285,295,302)): draw(x,(0,0,z),(0,0,1),0,1); x.set_title(f"z={z}")
    plt.tight_layout(); plt.savefig("s2.png",dpi=60)
