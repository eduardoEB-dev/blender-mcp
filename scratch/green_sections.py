import numpy as np
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection
def section(tris,y):
    sign = tris[:,:,1] > y
    tri = tris[(sign.sum(1)>0)&(sign.sum(1)<3)]
    ends=np.roll(tri,-1,axis=1)
    ia,ib=np.nonzero((tri[:,:,1]>y)!=(ends[:,:,1]>y))
    a=tri[ia,ib]; b=ends[ia,ib]
    co=a+(b-a)*((y-a[:,1])/(b[:,1]-a[:,1]))[:,None]
    return co[:,[0,2]].reshape(-1,2,2)
from scipy.interpolate import PchipInterpolator
# Trace the green side-view curve, calibrated to the two picked groups.
px=np.array([497,535,570,590,620,650,682,708,732,755,775,791,803,809])
py=np.array([591,587,579,576,565,553,539,524,509,485,458,425,391,332])
y0=-41.55; y1=-51.75
curve=PchipInterpolator((px-px[0])/(px[-1]-px[0])*(y0-y1), 260.62+(py[0]-py)/(py[0]-py[-1])*(269.25-260.62))
if __name__=='__main__':
    fig,axs=plt.subplots(3,4,figsize=(17,10),sharex=True,sharey=True)
    for name,color in [('_TMP_HatFS3','tab:blue'),('V5_HatRest_BEFORE_FRONTSLOPE','tab:red'),('V5_PlushDog_Rebuild','tab:pink')]:
        ts=np.load('scratch/green_'+name+'.npy')
        for y,ax in zip([-40,-41.55,-43,-44,-45,-46,-47,-48,-49,-50,-51,-51.75],axs.flat):
            ax.add_collection(LineCollection(section(ts,y),colors=color,linewidths=1.0,alpha=.78))
            if y1<=y<=y0: ax.axhline(curve(y0-y),color='green',lw=0.8)
            ax.set_title(str(y)); ax.set_xlim(406,428); ax.set_ylim(258,274); ax.grid(alpha=.15)
    fig.tight_layout()
    fig.savefig('scratch/green_sections.png')
