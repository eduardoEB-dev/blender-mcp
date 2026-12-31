import numpy as np
P=dict(Body="V5_Body",Head="V5_Head",NeckPeg="V5_NeckPeg",ArmL="V5_PlushArmL",ArmR="V5_PlushArmR",FootL="V6_FootL",FootR="V6_FootR",Tail="V6_Tail",EarL="_TMP_PREVIEW_EarL_Seated",EarR="V5_PlushEarR",Nose="_TMP_V5_PlushNose_BackSmooth",Tongue="V5_PlushTongue",EyeL="_TMP_V5_EyeL_SmoothJoin",EyeR="_TMP_V5_EyeR_SmoothJoin",DomeL="V5_EyeL_dome",DomeR="V5_EyeR_dome",Hat="_TMP_Hat_GreenCurve",Brim="V5_Brim",Cuff="V5_HatCuff")
def load(k):
    d=np.load("raw_"+P.get(k,k)+".npz"); return d["c"],d["t"]
def wind_z(c,t,q):
    """winding number of points q via +z ray (closed mesh)"""
    v=c[t]; out=np.zeros(len(q))
    lo=v[:,:,:2].min(1); hi=v[:,:,:2].max(1); zh=v[:,:,2].max(1)
    for i,p in enumerate(q):
        m=(lo[:,0]<=p[0])&(hi[:,0]>=p[0])&(lo[:,1]<=p[1])&(hi[:,1]>=p[1])&(zh>=p[2])
        w=v[m]
        if not len(w): continue
        a,b,d=w[:,0],w[:,1],w[:,2]
        f=lambda a,b:(b[:,0]-a[:,0])*(p[1]-a[:,1])-(b[:,1]-a[:,1])*(p[0]-a[:,0])
        e0,e1,e2=f(a,b),f(b,d),f(d,a); s=e0+e1+e2
        ins=((e0>0)&(e1>0)&(e2>0))|((e0<0)&(e1<0)&(e2<0))
        z=(e1*a[:,2]+e2*b[:,2]+e0*d[:,2])[ins]/s[ins]
        out[i]=np.sign(s[ins][z>p[2]]).sum()
    return out
