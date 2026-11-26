import bpy,bmesh,json,math
from mathutils import Vector
P=json.loads(open(r'G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\brim_extension_picks.json').read())
u=Vector((85.9,33.8,0)).normalized();nf=Vector((u.y,-u.x,0));base=Vector((200.942952,-52.8,0))
o=bpy.data.objects['_SC_Piece'];vs=[o.matrix_world@v.co for v in o.data.vertices]
on=[p for p in vs if abs((p-base).dot(nf))<.003]
fs=[p for p in o.data.polygons if all(abs((vs[i]-base).dot(nf))<.003 for i in p.vertices)]
print('profile points',len(on),'faces',len(fs),'u range',min((p-base).dot(u) for p in on),max((p-base).dot(u) for p in on),'zrange',min(p.z for p in on),max(p.z for p in on))
for p in P:
 p=Vector(p);t=(p-base).dot(u);near=[q.z for q in on if abs((q-base).dot(u)-t)<2]
 print('pick',tuple(round(x,2) for x in p),'back',round(-(p-base).dot(nf),2),'u',round(t,2),'cap z range near u', (round(min(near),2),round(max(near),2)) if near else None)
print('max cap z by u bins')
for t in range(0,140,5):
 n=[q.z for q in on if t<(q-base).dot(u)<t+5]
 if n: print(t,round(min(n),2),round(max(n),2))
