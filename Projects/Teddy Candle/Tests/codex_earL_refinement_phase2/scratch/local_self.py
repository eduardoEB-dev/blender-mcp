from continuous import *
d=dict(np.load(root/'scratch/refined_saved_float32.npz'))
old=json.loads((root/'logs/benchmark_seven_reproduced.json').read_text())
ear=local(j['ev'])
for x in old:
    a=ear[x['cap_ids']]
    b=ear[x['skin_ids']]
    g=Polygon(a[:,:2]).intersection(Polygon(b[:,:2]))
    xy=samples(g) if not g.is_empty else np.empty((0,2))
    delta=coeff(a,xy)@a[:,2]-coeff(b,xy)@b[:,2]
    x['axial_difference_mm']=[float(delta.min()),float(delta.max())] if len(delta) else []
    x['classification']='proper crossing' if len(delta) and delta.min()<-1e-6 and delta.max()>1e-6 else 'tangent or numerical contact'
report={'seven_benchmark_pairs':old}
for side,key in [('ear','e'),('head','h')]:
    sk=s[side]
    if side=='head':
        sk=sk[np.any(np.linalg.norm(v[sk]-c,axis=2)<14,axis=1)]
    report[side]={}
    for label,x in [('before',j),('after',d)]:
        f=np.vstack((sk,x[key+'c']))
        p=events(x[key+'v'],f,x[key+'v'],f,0)
        cs=Counter()
        for i,k,_,_ in p:
            if i>=k or set(f[i])&set(f[k]): continue
            cs['skin / skin' if k<len(sk) else 'skin / cap' if i<len(sk) else 'cap / cap']+=1
        report[side][label]=dict(cs)
(root/'logs/local_self.json').write_text(json.dumps(report,indent=2))
print({k:x for k,x in report.items() if k!='seven_benchmark_pairs'})
print(Counter(x['classification'] for x in old))

