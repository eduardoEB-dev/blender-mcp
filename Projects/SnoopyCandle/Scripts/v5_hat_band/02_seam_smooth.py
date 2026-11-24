import bpy, math, json
CX,CY=234.3+220,2.69; R0=56.0; ZS=287.5
zb=json.load(open(r"C:/Users/eduar/AppData/Local/Temp/zb.json"))
o=bpy.data.objects["V5_Hat_Rebuild"]; mw=o.matrix_world
vg=o.vertex_groups.get("_seam") or o.vertex_groups.new(name="_seam")
W={}
for v in o.data.vertices:
    c=mw@v.co; dx,dy=c.x-CX,c.y-CY; r=math.hypot(dx,dy); t=int(math.floor(math.degrees(math.atan2(dy,dx))))%360
    w=0
    if r>R0-2: w=max(w,1-abs(c.z-zb[t])/1.5)
    if r>R0-2 and zb[t]<c.z<ZS: w=max(w,1-abs(r-R0)/1.5)
    if r<R0+0.5: w=max(w,1-abs(c.z-ZS)/1.5)
    if w>0: W[v.index]=w
for i,w in W.items(): vg.add([i],w,'REPLACE')
m=o.modifiers.new("s","SMOOTH"); m.factor=0.6; m.iterations=10; m.vertex_group="_seam"
dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.remove(m)
old=o.data; o.data=me; assert o.data==me; bpy.data.meshes.remove(old); me.name="V5_Hat_Rebuild"
o.vertex_groups.clear()
for p in me.polygons: p.use_smooth=True
print("seam verts",len(W))
