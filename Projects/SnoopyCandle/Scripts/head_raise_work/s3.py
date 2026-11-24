exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read())
out=[]
P=D['V5_PlushDog_Rebuild']
bm=bmesh.new(); bm.from_mesh(P.data)
bnd=[e for e in bm.edges if e.is_boundary]
r=bmesh.ops.holes_fill(bm,edges=bnd,sides=0); bmesh.ops.triangulate(bm,faces=r['faces'])
bm.to_mesh(P.data); bm.free(); P.data.update()
out.append("head filled "+str(len(r['faces']))+" | "+stats(P))
H=D['V5_HatRest']; out.append(stats(H)); out.append(stats(D['V5_Brim'])); out.append(stats(D['_TMP_BrimSweep']))
sw=D['_TMP_BrimSweep']
s1=shifted(sw,0.05,'_TMP_SweepUp005'); s2=shifted(sw,0.5,'_TMP_SweepUp05')
hn=mk('_TMP_HatNew',boolean(H,s1,'DIFFERENCE')); out.append(stats(hn))
lp=mk('_TMP_Lip',boolean(H,s2,'INTERSECT')); out.append(stats(lp))
print("\n".join(out))
