# half-plane sections through old arm axis at given thetas; ANG list
import bpy, bmesh, numpy as np, json, mathutils
if bpy.context.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
c=np.array([179.18,21.74,70.53]); n=np.array([0.593,0.12,0.796]); n/=np.linalg.norm(n)
u=np.cross(n,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(n,u)
res={'planes':{}}
NAMES=globals().get('NAMES',['TMP_UpperBody','_Clean_Arm_R'])
for ang in ANG:
    a=np.radians(ang); e=np.cos(a)*u+np.sin(a)*w; pn=np.cross(n,e)
    pl={}
    for name in NAMES:
        o=bpy.data.objects[name]; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=mathutils.Vector(c),plane_no=mathutils.Vector(pn))
        segs=[]
        for g in r['geom_cut']:
            if isinstance(g,bmesh.types.BMEdge):
                p=[[float(np.dot(np.array(v.co)-c,e)),float(np.dot(np.array(v.co)-c,n)),float(v.co.z)] for v in g.verts]
                if all(abs(q[0])<35 and -12<q[1]<25 for q in p): segs.append(p)
        pl[name]=segs; bm.free()
    res['planes'][ang]=pl
json.dump(res,open(r'D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\shoulder_r\sec2.json','w'))
print('ok')
