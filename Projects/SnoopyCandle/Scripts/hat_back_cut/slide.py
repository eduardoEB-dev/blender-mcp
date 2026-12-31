import bpy,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); W=bpy.context.scene; C=np.array([454.31,2.69]); b=np.array([-.55194,.83389,0])
def mk(n,f):
    z=np.load(f); m=bpy.data.meshes.new(n); m.from_pydata(z["v"].tolist(),[],z["t"].tolist()); o=bpy.data.objects.new(n,m); W.collection.objects.link(o); return o
H0,C0,H1,C1=mk("h0","ok/Hat.npz"),mk("c0","ok/Cuff.npz"),mk("h1","new/Hat_full.npz"),mk("c1","new/Cuff_full.npz")
def test(h,c,d):
    c.location=d; k=c.modifiers.new("b","BOOLEAN"); k.operation='INTERSECT'; k.object=h; k.solver='MANIFOLD'; bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(c.evaluated_get(bpy.context.evaluated_depsgraph_get())); c.modifiers.clear(); c.location=(0,0,0)
    if not m.vertices: return "0"
    m.calc_loop_triangles(); v=np.array([x.co for x in m.vertices]); t=np.array([x.vertices for x in m.loop_triangles]); p=v[t]; q=np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2]))/6; ce=p.mean(1); az=np.degrees(np.arctan2(ce[:,1]+d[1]*0-C[1],ce[:,0]-C[0]))%360
    a=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2; h,_=np.histogram(az,np.arange(0,361,20),weights=a); return f"{abs(q.sum()):.1f} mm3 | touching area by az: "+" ".join(f"{int(e)}:{x:.0f}" for e,x in zip(np.arange(0,360,20),h) if x>5)
for lab,d in(("down 1",(0,0,-1)),("down 3",(0,0,-3)),("down 10",(0,0,-10)),("back 1",b*1),("back 3",b*3),("back 10",b*10),("diag 1",b*.7+[0,0,-.7]),("diag 3",b*2.1+[0,0,-2.1]),("diag 10",b*7+[0,0,-7])):
    print("[",lab,"\n[   OLD",test(H0,C0,tuple(d)),"\n[   NEW",test(H1,C1,tuple(d)),"\n[   NEW band on OLD hat" if 0 else "",flush=True)
