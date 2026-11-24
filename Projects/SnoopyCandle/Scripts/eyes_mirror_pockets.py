import bpy,bmesh,numpy as np
from mathutils import Matrix
S=r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\ad985e47-23e9-4c82-9881-99e00647a7d9\scratchpad"
C=242.15
pd=bpy.data.objects['PlushDog']; Mw=pd.matrix_world.copy(); Mi=Mw.inverted(); col=pd.users_collection[0]
MIR=Matrix.Translation((C,0,0))@Matrix.Diagonal((-1,1,1,1))@Matrix.Translation((-C,0,0))
def stats(me):
    q=bmesh.new(); q.from_mesh(me); r=(len(q.verts),sum(1 for e in q.edges if not e.is_manifold),round(q.calc_volume(signed=True)*231.66612**3,1)); q.free(); return r
# pocket cutters
p=np.load(S+r"\pocketR.npz"); Bw,Tw=p['bot'],p['top']; N=len(Bw)
def prism(name,Bw,Tw,mirror=False):
    V=np.vstack([Bw,Tw]); 
    if mirror: V[:,0]=2*C-V[:,0]
    A=np.array(Mi); V=(A[:3,:3]@V.T).T+A[:3,3]
    F=[list(range(N))[::-1],[i+N for i in range(N)]]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F)
    q=bmesh.new(); q.from_mesh(me); bmesh.ops.triangulate(q,faces=q.faces); bmesh.ops.recalc_face_normals(q,faces=q.faces); q.to_mesh(me); q.free()
    o=bpy.data.objects.new(name,me); col.objects.link(o); o.matrix_world=Mw; o.hide_set(True); return o
cR=prism('_pocketR',Bw,Tw); cL=prism('_pocketL',Bw,Tw,True)
print('cutters',stats(cR.data),stats(cL.data))
# head = original - pockets
orig=bpy.data.meshes['_PD_orig']
tmp=bpy.data.objects.new('_hd',orig); col.objects.link(tmp); tmp.matrix_world=Mw
for c in (cR,cL):
    md=tmp.modifiers.new('d','BOOLEAN'); md.operation='DIFFERENCE'; md.object=c; md.solver='MANIFOLD'
dg=bpy.context.evaluated_depsgraph_get(); new=bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
bpy.data.objects.remove(tmp)
print('new head',stats(new))
assert pd.mode=='OBJECT'
old=pd.data; pd.data=new; assert pd.data==new; bpy.data.meshes.remove(old); new.name='PlushDog'
bpy.data.meshes.remove(orig)
for c in (cR,cL): m=c.data; bpy.data.objects.remove(c); bpy.data.meshes.remove(m)
# eyes: R in place, L mirrored in place
for part in ('dome','black'):
    r=bpy.data.objects['EyeR_'+part]; r.matrix_world=Mw
    for o in [o for o in bpy.data.objects if o.name=='EyeL_'+part]:
        m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    me=r.data.copy(); me.name='EyeL_'+part; me.transform(Mi@MIR@Mw)
    q=bmesh.new(); q.from_mesh(me); bmesh.ops.reverse_faces(q,faces=q.faces); q.to_mesh(me); q.free()
    l=bpy.data.objects.new('EyeL_'+part,me); r.users_collection[0].objects.link(l); l.matrix_world=Mw; l.color=r.color
    print('EyeL_'+part,stats(me),'vs R',stats(r.data))
for n in ('EyeL','EyeR'): bpy.data.objects[n].hide_set(True)
