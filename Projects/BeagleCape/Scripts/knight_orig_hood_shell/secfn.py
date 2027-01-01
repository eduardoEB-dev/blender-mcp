def sec(axis,val,mask):
    s=V[:,axis]-val; sf=s[F]; m=(sf.min(1)<0)&(sf.max(1)>0); out=[]
    for fi in np.where(m)[0]:
        f=F[fi];pts=[]
        for a,b in((0,1),(1,2),(2,0)):
            sa,sb=s[f[a]],s[f[b]]
            if (sa<0)!=(sb<0): t=sa/(sa-sb); pts.append(V[f[a]]+t*(V[f[b]]-V[f[a]]))
        if len(pts)==2: out.append((pts,mask[fi]))
    return out
