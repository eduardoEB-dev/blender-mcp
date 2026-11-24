from refine import *
from collections import Counter
from shapely import box as boxes

def events(x,f,y,g,travel):
    a,b=local(x)[f],local(y)[g]
    low,high=a.min(1),a.max(1)
    lo,hi=b.min(1),b.max(1)
    p=boxes(low[:,0]-1e-8,low[:,1]-1e-8,high[:,0]+1e-8,high[:,1]+1e-8)
    q=boxes(lo[:,0],lo[:,1],hi[:,0],hi[:,1])
    i,k=STRtree(q).query(p)
    use=(low[i,2]-travel<=hi[k,2]+1e-8)&(high[i,2]>=lo[k,2]-1e-8)
    i,k=i[use],k[use]
    found=[]
    for start in range(0,len(i),10000):
        rows=i[start:start+10000]; cols=k[start:start+10000]
        aa,bb=a[rows],b[cols]
        ae=np.roll(aa,-1,axis=1)-aa
        be=np.roll(bb,-1,axis=1)-bb
        an=np.cross(ae[:,0],ae[:,1]); bn=np.cross(be[:,0],be[:,1])
        normals=np.concatenate((an[:,None],bn[:,None],
            np.cross(ae[:,:,None],be[:,None]).reshape(-1,9,3),
            np.cross(an[:,None],ae),np.cross(bn[:,None],be)),axis=1)
        m=np.linalg.norm(normals,axis=2)
        normals/=np.where(m>1e-15,m,1)[:,:,None]
        pa=np.einsum('ijk,ilk->ijl',normals,aa)
        pb=np.einsum('ijk,ilk->ijl',normals,bb)
        lower=pb.min(2)-pa.max(2)
        upper=pb.max(2)-pa.min(2)
        dz=-normals[:,:,2]
        moving=abs(dz)>1e-12
        speed=np.where(moving,dz,1)
        t1=lower/speed; t2=upper/speed
        enter=np.maximum(0,np.where(moving,np.minimum(t1,t2),-np.inf).max(1))
        leave=np.minimum(travel,np.where(moving,np.maximum(t1,t2),np.inf).min(1))
        invalid=np.any(~moving&((lower>1e-8)|(upper<-1e-8)),axis=1)
        for use in np.flatnonzero(~invalid & (enter<=leave+1e-8)):
            found.append((int(rows[use]),int(cols[use]),float(enter[use]),float(leave[use])))
    return found

if __name__=='__main__':
    for label,data in [('before',j),('after',dict(np.load(root/'scratch/refined.npz'))),('relief',dict(np.load(root/'scratch/refined_relief.npz'))),('saved',dict(np.load(root/'scratch/refined_saved_float32.npz')))]:
        findings={}
        for k,cap,xyz in [('ear','ec','ev'),('head','hc','hv')]:
            f=data[cap]; sk=skin_near(k)
            findings[k+'_skin_proper_crossings']=len(list(envelope(data[xyz],f[collar(f)],sk,1)))
            # SAT verifies self-intersections even for faces parallel to the axis.
            p=events(data[xyz],f,data[xyz],f,0)
            findings[k+'_cap_nonadjacent_contacts']=sum(i<b and not set(f[i])&set(f[b]) for i,b,_,_ in p)
        ef=np.vstack((s['ear'],data['ec']))
        hf=np.vstack((s['head'],data['hc']))
        ne=len(ef)-len(data["ec"])
        nh=len(hf)-len(data["hc"])
        ev=events(data['ev'],ef,data['hv'],hf,17)
        groups=Counter(); stable=Counter(); depths=[]
        for i,b,t0,t1 in ev:
            cat=('ear skin' if i<ne else 'ear cap')+' / '+('head skin' if b<nh else 'head cap')
            if t1>3e-6 and t1-t0>3e-6:
                groups[cat]+=1; depths.append([i,b,t0,t1,cat])
            if t0<=1e-7 and t1>=-1e-7: stable[cat]+=1
        findings.update(continuous_contacts=groups,seated_contact_pairs=stable,
                        max_nonzero_contact_offset_mm=max((p[3] for p in depths),default=0),
                        contact_intervals=depths,
                        pair_counts_at_offsets={str(x):sum(t0<=x<=t1 for _,_,t0,t1 in ev)
                                                 for x in [.0001,.001,.002,.005,.01,.02,.025,.03,.04,.045,.05,.1,1,3,6,17]})
        print(label,{k:x for k,x in findings.items() if k!='contact_intervals'})
        (root/'logs'/f'continuous_{label}.json').write_text(json.dumps(findings,indent=2))





