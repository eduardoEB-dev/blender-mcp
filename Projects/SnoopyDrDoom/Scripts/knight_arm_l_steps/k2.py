import time,numpy as np,json
SC='D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/'
PICK_KEY='arm_l_circle'
exec(open(SC+'knight_arm_circle.py').read())
t0=time.time()
lc=bpy.context.view_layer.layer_collection.children['Work'];lc.hide_viewport=False
K=bpy.data.objects['_K0'];kw=bpy.data.objects['Knight_Work'];ref=bpy.data.objects['Ref_DogKnight'];s=ref.scale[0]
print('K0 scale',K.scale[0],K.matrix_world.to_translation())
def repair(o):
    bm=bmesh.new();bm.from_mesh(o.data)
    for it in range(10):
        bad=[e for e in bm.edges if not e.is_manifold]
        if not bad: break
        vs={v for e in bad for v in e.verts};fs={f for v in vs for f in v.link_faces}
        bmesh.ops.delete(bm,geom=list(fs),context='FACES')
        w=[e for e in bm.edges if e.is_wire]
        if w: bmesh.ops.delete(bm,geom=w,context='EDGES')
        bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(o.data);bm.free();o.data.update()
repair(K);print('K repaired',health(K),len(K.data.vertices),[len(i) for i in islands(K)][:5])
isl=islands(K)
if len(isl)>1:
    b=bmesh.new();b.from_mesh(K.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for ids in isl[1:] for i in ids],context='VERTS');b.to_mesh(K.data);b.free();K.data.update()
me=ref.data.copy();me.name='_Bm'
V=np.zeros(len(me.vertices)*3);me.vertices.foreach_get('co',V);me.vertices.foreach_set('co',V*s);me.update()
Bm=bpy.data.objects.new('_Bm',me);bpy.context.scene.collection.objects.link(Bm);link(Bm,'Work')
cw,R,r=circle_frame();M=to_world_mat(cw,R)
P2=np.array(json.load(open(SCRIPTS+'knight_cut_picks.json'))['arm_l_seam']);c2=P2.mean(0);n2=np.linalg.svd(P2-c2)[2][2];n2=n2 if n2@(-c2*[1,1,0])>0 else -n2
u2=np.cross(n2,[0,0,1.]);u2/=np.linalg.norm(u2);R2=np.stack([u2,np.cross(n2,u2),n2]);Ca=c2+R2.T@np.array([-.2,-.8,0]);M2=to_world_mat(Ca,R2)
RA,BD=9.0,8.0;seg=96;pts=[M2@Vector((RA*math.cos(2*math.pi*i/seg),RA*math.sin(2*math.pi*i/seg),-3.0)) for i in range(seg)]
for i in range(seg):
    t=2*math.pi*i/seg;p=np.array(M2@Vector((RA*math.cos(t),RA*math.sin(t),0)));d=-(p-cw)@R[2]/(n2@R[2]);pts.append(Vector(p+n2*d))
for h in (0.0,-BD): pts+=[M@Vector((r*math.cos(math.pi*i/seg),r*math.sin(math.pi*i/seg),h)) for i in range(seg+1)]
bm=bmesh.new();vv=[bm.verts.new(p) for p in pts];bmesh.ops.convex_hull(bm,input=vv)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
T=mesh_obj('_T',bm,'Work');big=box('_big',M,160.0,0.0,70.0);bpy.context.view_layer.update();bool_apply(T,big,'DIFFERENCE')
oldp=prism('_op',M,r+.15,-30.0,0.05);W=copy_obj(Bm,'_Wc','Work');bpy.context.view_layer.update();bool_apply(W,oldp,'INTERSECT')
isl=islands(W);print('W',[len(i) for i in isl][:4])
if len(isl)>1:
    b=bmesh.new();b.from_mesh(W.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for ids in isl[1:] for i in ids],context='VERTS');b.to_mesh(W.data);b.free();W.data.update()
repair(W);bpy.context.view_layer.update()
bool_apply(K,W,'UNION');print('union',len(K.data.vertices),health(K),[len(i) for i in islands(K)][:5])
isl=islands(K)
if len(isl)>1:
    b=bmesh.new();b.from_mesh(K.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for ids in isl[1:] for i in ids],context='VERTS');b.to_mesh(K.data);b.free();K.data.update()
repair(K);bpy.context.view_layer.update()
bool_apply(K,T,'DIFFERENCE');print('diff',len(K.data.vertices),health(K),[len(i) for i in islands(K)][:5])
repair(K)
pa=np.load(SP+'/pa.npy');x0=pa[0]+1;y0=pa[1]-1;ang=math.radians(150);POCK,OFF=4.0,3.5
dirw=R.T@np.array([math.cos(ang),math.sin(ang),0]);xk=dirw-n2*(dirw@n2);xk/=np.linalg.norm(xk);yk=np.cross(n2,xk)
Rk=Matrix(np.stack([xk,yk,n2]).T.tolist()).to_4x4()
for i,s_ in enumerate((-1,1)):
    pw=M@Vector((x0+s_*OFF*math.cos(ang),y0+s_*OFF*math.sin(ang),0))
    c3=box(f'_cb{i}',Matrix.Translation(pw)@Rk,POCK,-2.0,DEPTH);bpy.context.view_layer.update();bool_apply(K,c3,'DIFFERENCE')
isl=islands(K);print('final',len(K.data.vertices),health(K),[len(i) for i in isl][:6],time.time()-t0)
for ids in isl[:5]:
    Q=np.array([list(K.data.vertices[i].co) for i in ids])*K.scale[0];print(' ',len(ids),Q.min(0).round(1),Q.max(0).round(1))
lc.hide_viewport=True
