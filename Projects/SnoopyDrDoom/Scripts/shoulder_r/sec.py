# cross sections through arm axis; writes json of segments per object per plane
import bpy, bmesh, numpy as np, json, mathutils
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
u=np.cross(n,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(n,u)
res={'c':c.tolist(),'n':n.tolist(),'u':u.tolist(),'w':w.tolist(),'planes':{}}
for ang in range(0,180,30):
    a=np.radians(ang); e=np.cos(a)*u+np.sin(a)*w; pn=np.cross(n,e)
    pl={}
    for name in ['TMP_UpperBody','_Clean_Arm_R','_Original_DogKnight_Cape','_Original_DogKnight_Hood']:
        o=bpy.data.objects[name]; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        geom=bm.verts[:]+bm.edges[:]+bm.faces[:]
        r=bmesh.ops.bisect_plane(bm,geom=geom,plane_co=mathutils.Vector(c),plane_no=mathutils.Vector(pn))
        segs=[]
        for g in r['geom_cut']:
            if isinstance(g,bmesh.types.BMEdge) and all(abs(np.dot(np.array(v.co)-c,pn))<1e-3 for v in g.verts):
                p=[[float(np.dot(np.array(v.co)-c,e)),float(np.dot(np.array(v.co)-c,n))] for v in g.verts]
                if all(abs(q[0])<35 and -25<q[1]<30 for q in p): segs.append(p)
        pl[name]=segs; bm.free()
    res['planes'][ang]=pl
json.dump(res,open(r'G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\shoulder_r\sec.json','w'))
print('ok')
