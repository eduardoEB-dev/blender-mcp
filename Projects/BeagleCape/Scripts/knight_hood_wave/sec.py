import numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f=np.load('faired.npz');Y=f['Y'];n=int(f['n']);Tm=f['Tm']
d=np.load('shell.npz');W=d['W'];lens=d['lens'];flat=d['flat']
off=np.r_[0,np.cumsum(lens)[:-1]]
X0=np.vstack([W,np.load('patch.npz')['V'][int(np.load('patch.npz')['nb']):]])
def cut(P,faces,ax,c,axis,val):
    segs=[]
    for f in faces:
        Q=P[f];s=Q[:,axis]-val
        pts=[]
        for a in range(len(f)):
            b=(a+1)%len(f)
            if s[a]*s[b]<0: t=s[a]/(s[a]-s[b]);pts.append(Q[a]+t*(Q[b]-Q[a]))
        if len(pts)==2: segs.append(pts)
    return segs
cases=[(0,400,1),(0,388,1),(1,10,0),(1,5,0),(0,375,1),(0,415,1)]
fig,axs=plt.subplots(len(cases),1,figsize=(14,4*len(cases)))
exf=[flat[s:s+l] for s,l in zip(off,lens)]
for ax,(axis,val,hz) in zip(axs,cases):
    oth=1-axis if axis<2 else 0
    sel=[f for f in exf if abs(W[f[0],axis]-val)<3 and 85<W[f[0],2]<106 and -15<W[f[0],1]<40 and 355<W[f[0],0]<440]
    for P,fs,c,lw in [(W,sel,'gray',1.5),(Y[:n],sel,'b',0.8)]:
        for s in cut(P,fs,ax,c,axis,val): s=np.array(s);ax.plot(s[:,hz],s[:,2],c,lw=lw)
    for P,c in [(X0,'orange'),(Y,'r')]:
        for s in cut(P,list(Tm),ax,c,axis,val): s=np.array(s);ax.plot(s[:,hz],s[:,2],c,lw=1)
    ax.set_aspect('equal');ax.set_title(f'{"xyz"[axis]}={val} gray=orig blue=faired existing orange=patch red=faired patch');ax.grid(alpha=.3)
plt.tight_layout();plt.savefig('sec.png',dpi=55)
