from refine import *

def split_chords(x,f):
    seam=set(s['ring'])
    boundary={tuple(sorted((a,b))) for a,b in zip(s['ring'],np.roll(s['ring'],-1))}
    old=list(x)
    mid={}
    out=[]
    for tri in f.tolist():
        queue=[tri]
        while queue:
            face=queue.pop()
            for i in range(3):
                a,b,d=[face[(i+k)%3] for k in range(3)]
                key=tuple(sorted((a,b)))
                if a in seam and b in seam and key not in boundary:
                    if key not in mid:
                        mid[key]=len(old)
                        old.append((x[a]+x[b])*.5)
                    m=mid[key]
                    queue.extend(([a,m,d],[m,b,d]))
                    break
            else:
                out.append(face)
    return np.array(old),np.array(out)

def solve(mode, tolerance):
    ex,ef=split_chords(j['ev'],j['ec'])
    hx,hf=split_chords(j['hv'],j['hc'])
    el,hl=local(ex),local(hx)
    ei=collar(ef); hi=collar(hf)
    ep,hp=project(ex,ef[ei]),project(hx,hf[hi])
    es,hs=skin_near('ear'),skin_near('head')
    original=local(v)
    fixed=np.arange(len(v))
    max_shift=.6
    editable=[]
    for x,f,ids in [(ex,ef,ei),(hx,hf,hi)]:
        u=np.unique(f[ids])
        editable.append(u[(u>=len(v)) &
                          ((u<len(v)+363)|(u>=len(v)+363+72*4+1))])
    lookup=[{int(i):n for n,i in enumerate(editable[0])},
            {int(i):n+len(editable[0]) for n,i in enumerate(editable[1])}]
    rr=[]; cc=[]; vv=[]; rhs=[]; impossible=[]; tags=[]
    def add(bound, terms, tag):
        active=[(lookup[k][int(i)],x) for k,ids,w in terms for i,x in zip(ids,w)
                if int(i) in lookup[k] and abs(x)>1e-10]
        if not active:
            if bound<-1e-6: impossible.append((tag,float(bound)))
            return
        for col,x in active:
            rr.append(len(rhs));cc.append(col);vv.append(float(x))
        rhs.append(float(bound))
        tags.append(tag)
    for k,polys,faces,xyz,sk in [(0,ep,ef[ei],el,es),(1,hp,hf[hi],hl,hs)]:
        for i,b,xy in overlaps(polys,project(v,sk)):
            ids=faces[i]; w=coeff(xyz[ids],xy)
            z=coeff(original[sk[b]],xy)@original[sk[b],2]
            diff=w@xyz[ids,2]-z
            sign=1 if k==0 else -1
            for d,row in zip(diff,w):
                # Require strict separation at interior samples, tapering to zero at the rim.
                free=sum(x for node,x in zip(ids,row) if node in lookup[k])
                margin=.004*max(0,free)
                add(sign*d-margin,[(k,ids,-sign*row)],('skin',k,i,b))
    for i,b,xy in overlaps(ep,hp):
        eids,hids=ef[ei[i]],hf[hi[b]]
        ew=coeff(el[eids],xy); hw=coeff(hl[hids],xy)
        diff=hw@hl[hids,2]-ew@el[eids,2]
        for d,u,w in zip(diff,ew,hw):
            add(d+1e-7,[(0,eids,u),(1,hids,-w)],('seat',i,b))
    n=sum(map(len,editable))
    info={'variables':n,'constraints':len(rhs),'fixed_conflicts':impossible[:100],
          'fixed_conflict_count':len(impossible)}
    signbounds=[(0,max_shift)]*n
    mat=coo_matrix((vv,(rr,cc)),shape=(len(rhs),n)).tocsr()
    result=linprog(np.ones(n),A_ub=mat,b_ub=np.asarray(rhs)+tolerance,
                   bounds=signbounds,method='highs')
    info['solver']=result.message
    print(info)
    (root/'logs'/f'collar_solve_{mode}.json').write_text(json.dumps(info,indent=2))
    if not result.success:
        from scipy.sparse import hstack, eye
        soft=linprog(np.r_[np.ones(n),np.full(len(rhs),1000.)],
                     A_ub=hstack([mat,-eye(len(rhs))]),b_ub=np.asarray(rhs)+tolerance,
                     bounds=signbounds+[(0,None)]*len(rhs),method='highs')
        if soft.success:
            bad=np.flatnonzero(soft.x[n:]>2e-6)
            print('soft conflicts',len(bad),[(tags[i],round(soft.x[n+i],7),round(rhs[i],7)) for i in bad[:60]])
    if not result.success or impossible:
        return
    for k,x in enumerate([ex,hx]):
        u=editable[k]
        z=result.x[[lookup[k][i] for i in u]]
        x[u]+=z[:,None]*axis
        info[['ear','head'][k]+'_shift_max_mm']=float(z.max())
        info[['ear','head'][k]+'_changed_vertices']=int(sum(z>1e-6))
    efull,hfull=np.vstack((s['ear'],ef)),np.vstack((s['head'],hf))
    e,fe=compact(ex,efull); h,fh=compact(hx,hfull)
    np.savez_compressed(root/'scratch/refined.npz',ev=ex,ec=ef,hv=hx,hc=hf,e=e,ef=fe,h=h,hf=fh)
    (root/'logs'/f'collar_solve_{mode}.json').write_text(json.dumps(info,indent=2))

if __name__=='__main__':
    solve('second',3e-6)



