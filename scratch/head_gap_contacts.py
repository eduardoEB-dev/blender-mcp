exec(open('G:/Blender/blender-mcp/scratch/head_gap_verify.py').read().split('for n in names[:2]:')[0])
old=build(names[0])
p,f,new=build(names[1])
contacts=new.overlap(hat)
old_centers=np.array([old[0][old[1][i]].mean(0) for i in {i for i,j in old[2].overlap(hat)}])
for i in sorted({i for i,j in contacts},key=lambda i:p[f[i]].mean(0)[0])[:80:3]:
    xyz=p[f[i]]
    ctr=xyz.mean(0)
    xs=[]
    for pt in [*xyz,ctr]:
        h=hat.ray_cast((pt[0],pt[1],256),(0,0,1),21)[0]
        xs.append(round(h.z-pt[2],4) if h else None)
    print(np.round(ctr,3),np.round(xyz.min(0),3),np.round(xyz.max(0),3),'gap',xs,
          'closest prior tri',round(np.linalg.norm(ctr-old_centers,axis=1).min(),3))
