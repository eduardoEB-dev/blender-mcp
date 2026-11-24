import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
D=bpy.data.objects
src=D['_TMP_Head_HatGap']
hat=D['_TMP_Hat_GreenCurve']
out='_TMP_Head_BackSeat'
dg=bpy.context.evaluated_depsgraph_get()
tree=BVHTree.FromObject(src,dg)
xs=np.linspace(403,515.6,452)
rim=[]
for x in xs:
    hit=tree.ray_cast((x,90,259.615),(0,-1,0),92)[0]
    if not hit: raise ValueError(x)
    rim.append(hit.y)
window=np.arange(-6,7)
weights=np.exp(-.5*(window/2.2)**2);weights/=weights.sum()
rim=np.convolve(np.pad(rim,6,mode='edge'),weights,mode='valid')

xmarks=[403,411,419,427,435,443,451,459,467,475,483,491,499,507,514,515.6]
zmarks=[259.74,259.97,260.29,260.69,261.14,261.64,262.16,262.69,263.20,263.68,264.11,264.47,264.75,264.93,264.98,264.98]
zs=np.interp(xs,xmarks,zmarks)-.095
def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3-2*t)
w=smooth((xs-403)/5)*smooth((515.6-xs)/1.4)
verts=[];faces=[]
# The upper and lower rings are joined into a solid. The lower ring sits
# inside the original head so the union ties into its natural wall.
for x,y,z,factor in zip(xs,rim,zs,w):
    hi=259.56+(z-259.56)*factor
    verts.extend([(x,y-.055,hi),(x,y-5.3,hi),(x,y-8.5,259.50),
                  (x,y-8.5,257.1),(x,y-.12,257.1)])
for i in range(len(xs)-1):
    for k in range(5):
        a=i*5+k;b=i*5+(k+1)%5
        faces.append((a,b,b+5,a+5))
faces.extend([tuple(reversed(range(5))),tuple(range(len(verts)-5,len(verts)))])
def make(name,coords,polys):
    m=bpy.data.meshes.new(name);m.from_pydata(coords,[],polys);m.update()
    ob=bpy.data.objects.new(name,m);src.users_collection[0].objects.link(ob)
    return ob
def boolean(a,b,op,solver):
    m=a.modifiers.new('Back glue surface','BOOLEAN');m.operation=op;m.solver=solver;m.object=b
    try:
        deps=bpy.context.evaluated_depsgraph_get()
        return bpy.data.meshes.new_from_object(a.evaluated_get(deps))
    finally:
        a.modifiers.remove(m)
def mesh_report(mesh,fix=False):
    bm=bmesh.new();bm.from_mesh(mesh)
    if fix:
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh)
    nm=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    print(len(bm.verts),len(bm.faces),'bad',nm,'signed volume',bm.calc_volume(signed=True))
    bm.free()
    return nm
insert=make('_Working_BackSeat',verts,faces)
block=None
try:
    mesh_report(insert.data,True)
    hm=hat.data.copy();hm.transform(__import__('mathutils').Matrix.Translation((0,0,-.075)))
    block=bpy.data.objects.new('_Working_BackSeat_Clearance',hm);src.users_collection[0].objects.link(block)
    trim=boolean(insert,block,'DIFFERENCE','MANIFOLD')
    print('trim');mesh_report(trim)
    old=insert.data;insert.data=trim;bpy.data.meshes.remove(old)
    me=boolean(src,insert,'UNION','MANIFOLD')
    print('result');bad=mesh_report(me)
    if bad: raise RuntimeError('Union verification failed')
    p=D.get(out)
    if p:
        old=p.data;p.data=me
        if not old.users: bpy.data.meshes.remove(old)
    else:
        p=bpy.data.objects.new(out,me);src.users_collection[0].objects.link(p)
    p.hide_set(True)
finally:
    for o in [insert,block]:
        if o:
            m=o.data;bpy.data.objects.remove(o,do_unlink=True)
            if not m.users:bpy.data.meshes.remove(m)
