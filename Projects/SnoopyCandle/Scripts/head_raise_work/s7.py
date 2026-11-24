exec(open(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/c34bfba6-1f24-4f81-bd35-447a834e1064/scratchpad/lib.py").read())
out=[]
H=D['_TMP_HeadC']; N=D['_TMP_HatNew']; B=D['V5_Brim']
for nm,x,y in (('head∩hatnew',H,N),('head∩brim',H,B),('hatnew∩brim',N,B)):
    me=boolean(x,y,'INTERSECT'); bm=bmesh.new(); bm.from_mesh(me); v=bm.calc_volume(); bm.free(); bpy.data.meshes.remove(me)
    out.append(f"{nm} overlap vol {v:.3f} mm3")
# exposed downward overhang on head top region
me=H.data; n=len(me.polygons)
Nn=np.empty(n*3); me.polygons.foreach_get('normal',Nn); Nn=Nn.reshape(-1,3)
C=np.empty(n*3); me.polygons.foreach_get('center',C); C=C.reshape(-1,3); A=np.empty(n); me.polygons.foreach_get('area',A)
k=(C[:,2]>264.0)&(Nn[:,2]<-0.7)
out.append(f"head down-facing faces z>264 (overhang): area {A[k].sum():.1f} mm2, z {C[k,2].min() if k.any() else 0:.2f}..{C[k,2].max() if k.any() else 0:.2f}")
print("\n".join(out))
