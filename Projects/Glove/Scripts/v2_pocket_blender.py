"""GloveV2: fill old pocket, recut plumb from emblem outline + 0.15, seat emblem. Run in GloveV2.blend.
Glove_Low + original kept. Base mesh = painted 3MF mesh (face order kept in glove_pocket.npz via nearest face)."""
import bpy,bmesh,numpy as np,struct,time
from mathutils import Vector
assert bpy.data.filepath.endswith('GloveV2.blend')
W=r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/6a01ea2b-0d28-4725-b87c-ff69bb2d39d8/scratchpad/"
R='D:/Blender/blender-mcp/Projects/Glove/'
OFF=np.array([0.0021762847900390625,0.00159454345703125,50.802504511550069]); DEPTH=2.5
m=np.load(W+'mf.npz'); p=np.load(W+'plan.npz')
a,b,c=p['co']; Cx,Cz=p['C']
L=(a*a+b*b+1)**.5; n=Vector((a,-1,b))/L
ex=(Vector((1,0,0))-n*n.x).normalized(); ez=n.cross(ex).normalized()
C3=Vector((Cx,a*Cx+b*Cz+c,Cz))-n*DEPTH
coll=bpy.data.collections['Collection']
def new(name,v,f,mat=None):
    o=bpy.data.objects.get(name)
    if o: bpy.data.objects.remove(o)
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],[tuple(int(i) for i in t) for t in f]); me.update()
    o=bpy.data.objects.new(name,me); coll.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def mat(nm,col,met=0):
    q=bpy.data.materials.get(nm) or bpy.data.materials.new(nm); q.diffuse_color=col; q.metallic=met; return q
# base
base=new('_base',m['v']+OFF,m['t'])
# collar: height-field prism over mask, top H, bottom y=2
gx,gz,H,M=p['gx'],p['gz'],p['H'],p['M']; J,I=H.shape
ci=np.zeros((J-1,I-1),bool); ci=M[:-1,:-1]&M[1:,:-1]&M[:-1,1:]&M[1:,1:]
ids={};V=[];F=[]
def vid(j,i,bot):
    k=(j,i,bot)
    if k not in ids:
        ids[k]=len(V); V.append((gx[i],2.0 if bot else H[j,i],gz[j]))
    return ids[k]
for j,i in zip(*np.where(ci)):
    q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
    F.append([vid(*x,0) for x in q]); F.append([vid(*x,1) for x in q[::-1]])
    for (dj,di),e in zip(((0,-1),(1,0),(0,1),(-1,0)),((q[0],q[1]),(q[1],q[2]),(q[2],q[3]),(q[3],q[0]))):
        jj,ii=j+dj,i+di
        if not(0<=jj<J-1 and 0<=ii<I-1 and ci[jj,ii]):
            s,t=e; F.append([vid(*t,0),vid(*s,0),vid(*s,1),vid(*t,1)])
col=new('_collar',V,F)
bm=bmesh.new(); bm.from_mesh(col.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); print('collar',len(bm.faces),'nm',sum(not e.is_manifold for e in bm.edges),'vol',round(bm.calc_volume(),1)); bm.to_mesh(col.data); bm.free()
# cutter along n
cut=p['cut'][:-1]-p['C']; bv=[];tv=[]
for u,v in cut:
    q=C3+ex*u+ez*v; bv.append(q); tv.append(q+n*9)
N=len(cut); F2=[list(range(N)),list(range(2*N-1,N-1,-1))]+[[i,(i+1)%N,N+(i+1)%N,N+i] for i in range(N)]
ct=new('_cutter',bv+tv,F2)
bm=bmesh.new(); bm.from_mesh(ct.data); bmesh.ops.triangulate(bm,faces=bm.faces,quad_method='BEAUTY',ngon_method='BEAUTY'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ct.data); bm.free()
t=time.time()
dg=bpy.context.evaluated_depsgraph_get()
def boolean(o,oth,op):
    md=o.modifiers.new('B','BOOLEAN'); md.operation=op; md.object=oth; md.solver='EXACT'
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg)
    me=bpy.data.meshes.new_from_object(e); o.modifiers.remove(md); old=o.data; o.data=me; bpy.data.meshes.remove(old)
    print(op,len(me.polygons),round(time.time()-t,1))
boolean(base,col,'UNION'); boolean(base,ct,'DIFFERENCE')
bm=bmesh.new(); bm.from_mesh(base.data); bmesh.ops.triangulate(bm,faces=bm.faces)
ne=[e for e in bm.edges if not e.is_manifold]; print('result tris',len(bm.faces),'nm edges',len(ne),'loose',sum(not v.link_faces for v in bm.verts),'vol',round(bm.calc_volume(),1))
print('nm xz',[(round(e.verts[0].co.x,1),round(e.verts[0].co.y,1),round(e.verts[0].co.z,1)) for e in ne[:24]])
bm.to_mesh(base.data); bm.free()
g=bpy.data.objects.get('Glove_Pocket')
if g: bpy.data.objects.remove(g)
base.name='Glove_Pocket'; base.data.name='Glove_Pocket'
for q in (col,ct): 
    me=q.data; bpy.data.objects.remove(q); bpy.data.meshes.remove(me)
bpy.data.objects['Glove_Low'].hide_set(True)
base.data.materials.append(mat('Tan',(.72,.42,.16,1)))
# emblem
def stl(f):
    B=open(f,'rb').read(); k=struct.unpack('<I',B[80:84])[0]
    return np.frombuffer(B,dtype=np.dtype([('n','<3f4'),('v','<9f4'),('c','<u2')]),count=k,offset=84)['v'].reshape(-1,3).astype(float)
for nm,col_,met in (('EmblemBlack',(.01,.01,.01,1),0),('EmblemGold',(.83,.55,.10,1),.6)):
    A=stl(R+'STL/'+nm+'.stl'); C0=np.array(C3); w=C0+A[:,[0]]*np.array(ex)+A[:,[1]]*np.array(ez)+A[:,[2]]*np.array(n)
    o=new(nm,w,np.arange(len(w)).reshape(-1,3),mat('Black' if met==0 else 'SilkGold',col_,met))
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); print(nm,len(bm.faces),'nm',sum(not e.is_manifold for e in bm.edges),'vol',round(bm.calc_volume(signed=True),1)); bm.to_mesh(o.data); bm.free()
np.savez(W+'seat.npz',C3=np.array(C3),n=np.array(n),ex=np.array(ex),ez=np.array(ez))
print('C3',C3,'n',n)
