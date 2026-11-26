import bpy, bmesh, json, math, mathutils
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
assert bpy.data.filepath.endswith('Glove.blend')
R='G:/Blender/blender-mcp/Projects/Glove/'
J=json.load(open(R+'Scripts/emblem.json')); FL=J['floor']; PC=(2.2,36.2); TB,TG=2.0,.6
def solid(polys,z0,z1,name,mat):
    bm=bmesh.new()
    for rings in polys:
        P=[];E=[]
        for r in rings:
            b=len(P); P+=[Vector(p) for p in r]; E+=[(b+i,b+(i+1)%len(r)) for i in range(len(r))]
        v,e,f,_,_,_=delaunay_2d_cdt(P,E,[],1,1e-5)
        def inside(c):
            n=0
            for r in rings:
                for i in range(len(r)):
                    a,b=r[i],r[(i+1)%len(r)]
                    if (a[1]>c.y)!=(b[1]>c.y) and c.x<(b[0]-a[0])*(c.y-a[1])/(b[1]-a[1])+a[0]: n+=1
            return n%2==1
        f=[t for t in f if inside((v[t[0]]+v[t[1]]+v[t[2]])/3)]
        used=sorted({i for t in f for i in t}); mp={o_:n_ for n_,o_ in enumerate(used)}
        v=[v[i] for i in used]; f=[[mp[i] for i in t] for t in f]
        T=[bm.verts.new((p.x,p.y,z1)) for p in v]; L=[bm.verts.new((p.x,p.y,z0)) for p in v]
        for t in f:
            bm.faces.new([T[i] for i in t]); bm.faces.new([L[i] for i in reversed(t)])
        bm.verts.ensure_lookup_table(); ed={}
        for t in f:
            for i in range(3):
                a,b=t[i],t[(i+1)%3]; k=(min(a,b),max(a,b)); ed.setdefault(k,[]).append((a,b))
        for k,l in ed.items():
            if len(l)==1:
                a,b=l[0]; bm.faces.new((T[b],T[a],L[a],L[b]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    nm=sum(1 for e in bm.edges if not e.is_manifold); vol=bm.calc_volume()
    me=bpy.data.meshes.get(name) or bpy.data.meshes.new(name); 
    o=bpy.data.objects.get(name)
    if o: bpy.data.objects.remove(o)
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me)
    bpy.data.collections['Glove_Build'].objects.link(o); me.materials.clear(); me.materials.append(mat)
    # seat: svg x->X, svg y down->-Z, z up->-Y from pocket floor
    o.matrix_world=mathutils.Matrix(((1,0,0,PC[0]-16.5),(0,0,-1,-FL),(0,-1,0,PC[1]+19),(0,0,0,1)))
    print(name,len(me.polygons),'nm',nm,'vol',round(vol,1),[round(x,2) for x in o.dimensions]); return o
def mat(n,c,met=0):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=c; m.metallic=met; return m
b=solid([J['outline']],0,TB,'EmblemBlack',mat('Black',(.01,.01,.01,1)))
g=solid(J['gold'],TB,TB+TG,'EmblemGold',mat('SilkGold',(.83,.55,.10,1),.6))
bpy.context.view_layer.update()
print(b.matrix_world.determinant())

for n in ('EmblemBlack','EmblemGold'):
    o=bpy.data.objects[n]; m=o.matrix_world.copy()
    o.data.transform(m); o.data.flip_normals(); o.matrix_world=mathutils.Matrix.Identity(4); o.data.update()
    bm=bmesh.new(); bm.from_mesh(o.data); print(n,'vol',round(bm.calc_volume(signed=True),1),'nm',sum(1 for e in bm.edges if not e.is_manifold)); bm.free()
