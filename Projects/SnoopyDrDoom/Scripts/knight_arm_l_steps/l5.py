import time,numpy as np,json
SC='G:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/'
PICK_KEY='arm_l_circle'
exec(open(SC+'knight_arm_circle.py').read())
t0=time.time()
RA,V0,BD=9.0,0.0,8.0
for x in [o for o in bpy.data.objects if o.name.startswith('_') and o.name!='_S']: bpy.data.objects.remove(x,do_unlink=True)
lc=bpy.context.view_layer.layer_collection.children['Work'];lc.hide_viewport=False
S=bpy.data.objects['_S']
print([(o.name,o.mode) for o in bpy.data.objects if o.mode!='OBJECT'],health(S))
def repair(o):
    bm=bmesh.new();bm.from_mesh(o.data)
    for it in range(8):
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
def clean(o):
    isl=islands(o)
    if len(isl)>1:
        b=bmesh.new();b.from_mesh(o.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for ids in isl[1:] for i in ids],context='VERTS');b.to_mesh(o.data);b.free();o.data.update()
repair(S);print('S',health(S))
cw,R,r=circle_frame();M=to_world_mat(cw,R)
P2=np.array(json.load(open(SCRIPTS+'knight_cut_picks.json'))['arm_l_seam']);c2=P2.mean(0);n2=np.linalg.svd(P2-c2)[2][2];n2=n2 if n2@(-c2*[1,1,0])>0 else -n2
u2=np.cross(n2,[0,0,1.]);u2/=np.linalg.norm(u2);R2=np.stack([u2,np.cross(n2,u2),n2])
Ca=c2+R2.T@np.array([-.2,-.8,0]);M2=to_world_mat(Ca,R2)
# point cloud: cylinder rings + half disc rings, clipped to seam plane by construction
pts=[]
seg=96
for h in (-3.0,):
    pts+=[M2@Vector((RA*math.cos(2*math.pi*i/seg),RA*math.sin(2*math.pi*i/seg),h)) for i in range(seg)]
for i in range(seg):                 # cylinder meets seam plane: walk each generator to plane
    t=2*math.pi*i/seg;p=np.array(M2@Vector((RA*math.cos(t),RA*math.sin(t),0)))
    d=-(p-cw)@R[2]/(n2@R[2]);q=p+n2*d;pts.append(Vector(q))
angs=[math.pi*i/seg for i in range(seg+1)]
for h in (0.0,-BD):
    pts+=[M@Vector((r*math.cos(t),r*math.sin(t),h)) for t in angs]
bm=bmesh.new();vv=[bm.verts.new(p) for p in pts]
ret=bmesh.ops.convex_hull(bm,input=vv)
bmesh.ops.delete(bm,geom=[g for g in ret['geom_interior']+ret['geom_unused']],context='VERTS') if False else None
for f in [f for f in bm.faces]: pass
bad=[v for v in bm.verts if not v.link_faces];bmesh.ops.delete(bm,geom=bad,context='VERTS')
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
T=mesh_obj('_T',bm,'Work');print('T',len(T.data.vertices),health(T))
big=box('_big',M,160.0,0.0,70.0);bpy.context.view_layer.update()
bool_apply(T,big,'DIFFERENCE');print('T clipped',health(T),bbox(T))
B=copy_obj(S,'_B','Work');A=copy_obj(S,'_A','Work');bpy.context.view_layer.update()
bool_apply(B,T,'DIFFERENCE');bool_apply(A,T,'INTERSECT')
repair(A);repair(B);print(len(A.data.vertices),len(B.data.vertices),health(A),health(B))
ib=islands(B);print('B',[len(i) for i in ib][:8]);ia=islands(A);print('A',[len(i) for i in ia][:8])
tp=extract(B,[i for ids in ib[1:] if len(ids)>100 for i in ids],'_tp');repair(tp);clean(B);clean(A);repair(A)
bpy.context.view_layer.update();bool_apply(A,tp,'UNION');print('union',health(A),[len(i) for i in islands(A)][:5]);clean(A);repair(A)
print(health(A),health(B),[round(x,1) for x in A.dimensions],bbox(A))
for o in (A,B):
    b=bmesh.new();b.from_mesh(o.data);print(o.name,'vol',round(b.calc_volume(signed=True)));b.free()
# key centre: arm axis hits seam plane
d=-(Ca-cw)@R[2]/(n2@R[2]);pa=(Ca+n2*d-cw)@R.T;print('axis on plane',pa.round(2))
np.save(SP+'/pa.npy',pa)
# wall check for key placements (6mm, 4.5 off) using closest point
nv=Vector(n2)
def wall(o,cu_,cv_,ang,psz,off,sg):
    w=9
    Rz=Matrix.Rotation(ang,3,'Z');Mr=M.to_3x3()
    for s_ in (-1,1):
        cc=Vector((cu_+s_*off*math.cos(ang),cv_+s_*off*math.sin(ang),0))
        for a in (-psz/2,psz/2):
            for b in (-psz/2,psz/2):
                for k in np.linspace(.8,3.2,4):
                    p=(M@(Vector((cc.x,cc.y,0))+(Rz@Vector((a,b,0)))))+nv*(sg*k)
                    hit,co,no,idx=o.closest_point_on_mesh(p)
                    w=min(w,(co-p).length)
    return round(w,2)
res=[]
for ang_d in range(0,180,15):
    for dx in (-2,-1,0,1,2):
        for dy in (-2,-1,0,1,2):
            ang=math.radians(ang_d);x=pa[0]+dx;y=pa[1]+dy
            res.append((min(wall(A,x,y,ang,6,4.5,-1),wall(B,x,y,ang,6,4.5,1)),ang_d,dx,dy))
res.sort(reverse=True);print(res[:6]);json.dump(res[:6],open(SP+'/lkey.json','w'))
A.color=COL['silver'];B.color=COL['green']
PREVIEW_NAME='al2';PREVIEW_TARGET=(30,-8,85);PREVIEW_DIST=300;PREVIEW_ORTHO=70;PREVIEW_VIEWS={};PREVIEW_ONLY='_B'
exec(open(SC+'preview.py').read())
sc=bpy.context.scene
def shot(nm,az,el,tgt,ortho,vis):
    for ob in bpy.data.objects:
        if ob.type=='MESH': ob.hide_render= ob not in vis
    cam.data.ortho_scale=ortho;a2,e2=math.radians(az),math.radians(el);t=Vector(tgt)
    cam.location=t+300*Vector((math.sin(a2)*math.cos(e2),-math.cos(a2)*math.cos(e2),math.sin(e2)))
    cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(OUT,f"al2_{nm}.png");bpy.ops.render.render(write_still=True)
shot('body_fr',35,5,(25,-5,82),60,(B,));shot('body_top',55,45,(25,-5,85),60,(B,));shot('arm_b',170,15,(40,-20,88),80,(A,));shot('arm_c',100,-20,(30,-10,85),70,(A,))
for ob in bpy.data.objects:
    if ob.type=='MESH': ob.hide_render=False
lc.hide_viewport=True;print(time.time()-t0)
