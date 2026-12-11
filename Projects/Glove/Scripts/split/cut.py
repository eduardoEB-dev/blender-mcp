import numpy as np
from collections import defaultdict
def section_loops(V,T,axis,c):
    """returns list of loops; each loop = list of edge keys (i,j) with i<j; point = interp on edge"""
    d=V[:,axis]-c
    d=np.where(np.abs(d)<1e-6,1e-6,d)   # nudge verts off plane
    s=np.sign(d)
    adj=defaultdict(list)
    for t in T:
        es=[]
        for k in range(3):
            i,j=t[k],t[(k+1)%3]
            if s[i]!=s[j]: es.append((min(i,j),max(i,j)))
        if len(es)==2: adj[es[0]].append(es[1]); adj[es[1]].append(es[0])
    seen=set(); loops=[]
    for st in adj:
        if st in seen: continue
        lp=[st]; seen.add(st); prev=None; cur=st
        while True:
            nx=[e for e in adj[cur] if e!=prev]
            nx=nx[0] if nx else None
            if nx is None or nx==st: break
            if nx in seen: break
            lp.append(nx); seen.add(nx); prev,cur=cur,nx
        loops.append(lp)
    return loops,d
def edge_pt(V,d,e):
    i,j=e; t=d[i]/(d[i]-d[j]); return V[i]+t*(V[j]-V[i])
