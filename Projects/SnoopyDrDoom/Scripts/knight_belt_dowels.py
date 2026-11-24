# 2 through dowels: Belt holes, 5 deep into Body_Lower + top body. Globals: CHECK_ONLY. Ref_DogKnight, Knight_Work get same holes.
import bpy, bmesh, json, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D=json.load(open(r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_belt.json"))
st,sb=D['top'],D['bot']; sc=bpy.context.scene; DEPTH=5.0
DOWELS=[('Dowel_Belt1',(-6.0,8.0),6.0),('Dowel_Belt2',(11.0,1.0),5.0)]
ptop=lambda x,y:x*st[0]+y*st[1]+st[2]; pbot=lambda x,y:x*sb[0]+y*sb[1]+sb[2]
nt=Vector((-st[0],-st[1],1)).normalized(); nb=Vector((-sb[0],-sb[1],1)).normalized(); n=(nt+nb).normalized()
hit=lambda p,s:(s[0]*p.x+s[1]*p.y+s[2]-p.z)/(n.z-s[0]*n.x-s[1]*n.y)
B,L,ref,kw=[bpy.data.objects[x] for x in ('Belt','Body_Lower','Ref_DogKnight','Knight_Work')]
def tree(o):
    m=o.data; m.calc_loop_triangles(); M=o.matrix_world
    return BVHTree.FromPolygons([M@v.co for v in m.vertices],[t.vertices[:] for t in m.loop_triangles])
T={o.name:tree(o) for o in (B,L,ref)}
ax=[]
for nm,xy,dia in DOWELS:
    p=Vector((xy[0],xy[1],(ptop(*xy)+pbot(*xy))/2)); a=p+n*(hit(p,sb)-DEPTH); b=p+n*(hit(p,st)+DEPTH)
    ax.append((nm,dia,a,b)); e1=n.orthogonal().normalized(); e2=n.cross(e1); ln=(b-a).length
    t_b=hit(p,sb); t_t=hit(p,st)
    for o,t0,t1 in ((L,t_b-DEPTH,t_b),(B,t_b,t_t),(ref,t_t,t_t+DEPTH)):
        w=99; bad=0
        for i in range(24):
            for k in range(9):
                t=t0+(t1-t0)*(k+.0)/8; th=2*math.pi*i/24
                q=p+n*t+(e1*math.cos(th)+e2*math.sin(th))*(dia/2+.15)
                co,nor,_,d=T[o.name].find_nearest(q)
                # flat cut faces at dowel ends don't count
                if (o is L and k>=7) or (o is ref and k<=1) or (o is B and k in(0,1,7,8)): continue
                w=min(w,d); bad+= (q-co).dot(nor)>0
        print(nm,o.name,'min wall',round(w,2),'outside samples',bad)
if not CHECK_ONLY:
    def apply(o,cutter):
        m=o.modifiers.new('b','BOOLEAN'); m.operation='DIFFERENCE'; m.object=cutter; m.solver='MANIFOLD'
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(e); o.modifiers.remove(m); o.data=me
    Parts=bpy.data.collections['Parts']
    for nm,dia,a,b in ax:
        mid=(a+b)/2; ln=(b-a).length; R=Matrix.Translation(mid)@n.to_track_quat('Z','Y').to_matrix().to_4x4()
        seg=48; bm=bmesh.new(); r=dia/2+.15
        A=[bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),-ln/2)) for i in range(seg)]
        C=[bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),ln/2)) for i in range(seg)]
        for i in range(seg):
            j=(i+1)%seg; bm.faces.new((A[i],A[j],C[j],C[i]))
        bm.faces.new(A[::-1]); bm.faces.new(C)
        me=bpy.data.meshes.new('_h'); bm.to_mesh(me); bm.free(); me.transform(R)
        c=bpy.data.objects.new('_h',me); sc.collection.objects.link(c); bpy.context.view_layer.update()
        for o in (B,L,ref,kw): apply(o,c)
        bpy.data.objects.remove(c,do_unlink=True)
        o=bpy.data.objects.get(nm)
        if o: bpy.data.objects.remove(o,do_unlink=True)
        h=ln-.4; ch=.4; r=dia/2; bm=bmesh.new()
        Rg=[[bm.verts.new((rr*math.cos(2*math.pi*i/seg),rr*math.sin(2*math.pi*i/seg),z)) for i in range(seg)] for rr,z in ((r-ch,-h/2),(r,-h/2+ch),(r,h/2-ch),(r-ch,h/2))]
        for j in range(3):
            for i in range(seg):
                k=(i+1)%seg; bm.faces.new((Rg[j][i],Rg[j][k],Rg[j+1][k],Rg[j+1][i]))
        bm.faces.new(Rg[0][::-1]); bm.faces.new(Rg[3])
        me=bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free(); me.transform(R)
        d=bpy.data.objects.new(nm,me); Parts.objects.link(d); d.color=(.8,.8,.8,1); print(nm,'dia',dia,'len',round(h,2))
    for o in (B,L,ref,kw):
        bm=bmesh.new(); bm.from_mesh(o.data); Z=[(o.matrix_world@v.co) for v in bm.verts]
        print(o.name,len(bm.verts),len(bm.faces),'nm',sum(not e.is_manifold for e in bm.edges),'x',round(min(p.x for p in Z),1),round(max(p.x for p in Z),1),'y',round(min(p.y for p in Z),1),round(max(p.y for p in Z),1),'z',round(min(p.z for p in Z),1),round(max(p.z for p in Z),1)); bm.free()
