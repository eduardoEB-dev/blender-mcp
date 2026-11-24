import bpy,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o=bpy.data.objects['_SC_Rest'];me=o.data
vs=[o.matrix_world@v.co for v in me.vertices];fs=[list(p.vertices) for p in me.polygons];bv=BVHTree.FromPolygons(vs,fs)
for z in [270,275,280,285,290,295,300]:
 pts=[]
 for p in me.polygons:
  ids=list(p.vertices)
  for a,b in zip(ids,ids[1:]+ids[:1]):
   v,w=vs[a],vs[b]
   if (v.z-z)*(w.z-z)<0: pts.append(v+(w-v)*((z-v.z)/(w.z-v.z)))
 if pts: print('section',z,[(round(min(p[i] for p in pts),2),round(max(p[i] for p in pts),2)) for i in range(2)])
for cy in [0,5,10]:
 for r in [45,50,51,53]:
  hits=[bv.ray_cast(Vector((240.714+r*math.cos(t*math.tau/96),cy+r*math.sin(t*math.tau/96),350)),Vector((0,0,-1)))[0] for t in range(96)]
  zs=[p.z for p in hits if p]; print('ring',cy,r,'hits',len(zs),'z', (round(min(zs),2),round(max(zs),2)) if zs else None)
