import sys,numpy as np
sys.path.insert(0,'m3'); import manifold3d as m3
C=np.array([234.3045,2.6945])
def man(v,f): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(v,np.float32),tri_verts=np.asarray(f,np.uint32)))
h=np.load('hat_cur.npz'); H=man(h['v'],h['f']); d=np.load('PlushDog.npz'); D=man(d['v'],d['f'])
b=np.load('brim_seated.npz')['v']; q=b[:,:2]-C; br=np.hypot(*q.T); ba=np.degrees(np.arctan2(q[:,1],q[:,0]))
A0,A1=-121.0,20.0; angs=np.arange(A0,A1+1e-9,0.5)
# brim top at wall (r 56-66), smoothed, extrapolated at ends
zt=np.array([b[(np.abs(ba-a)<1.5)&(br>56)&(br<66),2].max() if ((np.abs(ba-a)<1.5)&(br>56)&(br<66)).any() else np.nan for a in angs])
ok=np.isfinite(zt); zt=np.interp(angs,angs[ok],zt[ok])
k=np.exp(-0.5*(np.arange(-8,9)/3.0)**2); k/=k.sum(); zt=np.convolve(np.pad(zt,8,mode='edge'),k,'valid')
# head flat-top outline (r at z 265.5)
def rpolar(G,z,a):
    out=np.full(len(a),np.nan); dirs=np.c_[np.cos(np.radians(a)),np.sin(np.radians(a))]
    for p in G.slice(z).to_polygons():
        qq=np.array(p)-C; e=np.roll(qq,-1,0)-qq
        for i,dd in enumerate(dirs):
            den=dd[0]*e[:,1]-dd[1]*e[:,0]
            with np.errstate(all='ignore'):
                s=(qq[:,0]*e[:,1]-qq[:,1]*e[:,0])/den; u=(qq[:,0]*dd[1]-qq[:,1]*dd[0])/den
            okk=(u>=0)&(u<=1)&(s>0)
            if okk.any(): out[i]=np.nanmax([out[i],s[okk].max()])
    return out
rin=rpolar(D,265.5,angs)+0.2
print('brim top z %.2f..%.2f  head r_in %.1f..%.1f'%(zt.min(),zt.max(),np.nanmin(rin),np.nanmax(rin)))
# cutter: swept quad (r_in..120, 250..zt) along theta
ca,sa=np.cos(np.radians(angs)),np.sin(np.radians(angs)); n=len(angs)
P=[]
for i in range(n):
    for (rr,zz) in [(rin[i],250.0),(120.0,250.0),(120.0,zt[i]),(rin[i],zt[i])]:
        P.append([C[0]+rr*ca[i],C[1]+rr*sa[i],zz])
P=np.array(P); F=[]
for i in range(n-1):
    for j in range(4):
        a_=4*i+j; b_=4*i+(j+1)%4; c_=b_+4; d_=a_+4; F+=[[a_,d_,c_],[a_,c_,b_]]
F+=[[0,1,2],[0,2,3]]; l=4*(n-1); F+=[[l,l+2,l+1],[l,l+3,l+2]]
K=man(P,F)
if K.volume()<0: K=man(P,[f[::-1] for f in F])
print('cutter',K.status(),round(K.volume()))
rem=(H^K).volume(); N=H-K
parts=sorted(N.decompose(),key=lambda x:-x.volume()); N=parts[0]
print('removed %.0f mm3, genus %d, crumbs %s, head clash %.3f'%(rem,N.genus(),[round(p.volume(),2) for p in parts[1:4]],(N^D).volume()))
me=N.to_mesh(); np.savez('hat_frontundo.npz',v=np.array(me.vert_properties)[:,:3],f=np.array(me.tri_verts))
