import sys
from pathlib import Path
import json
import bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
root=Path(__file__).resolve().parents[1]
d=np.load(root/'scratch/source_patches.npz')
scale=json.loads((root/'logs/scales.json').read_text())
scene=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=.001
scene.unit_settings.length_unit='MILLIMETERS'
letters={
'A':[[(-1,0),(-.31,1.8),(.31,1.8),(1,0),(.55,0),(.41,.38),(-.41,.38),(-.55,0)],
     [(-.24,.79),(.24,.79),(0,1.39)]],
'B':[[(-.83,0),(.50,0),(.86,.31),(.86,.70),(.64,.92),(.82,1.16),(.82,1.48),(.5,1.8),(-.83,1.8)],
     [(-.36,.37),(.32,.37),(.42,.49),(.42,.60),(.32,.72),(-.36,.72)],
     [(-.36,1.10),(.31,1.10),(.39,1.2),(.39,1.34),(.29,1.44),(-.36,1.44)]],
'C':[[(-.6,0),(.8,0),(.8,.4),(-.4,.4),(-.54,.56),(-.54,1.24),(-.4,1.4),(.8,1.4),(.8,1.8),(-.6,1.8),(-1,1.45),(-1,.35)]]}
arrow=[(-.24,0),(.24,0),(.24,.88),(.67,.88),(0,1.82),(-.67,.88),(-.24,.88)]
foot=np.array([[-11,-8],[11,-8],[11,8.5],[-11,8.5]])
def inside(x,poly):
    y=np.roll(poly,-1,axis=0)
    mask=(poly[:,1]>x[1])!=(y[:,1]>x[1])
    a,b=poly[mask],y[mask]
    return (np.count_nonzero(x[0]<a[:,0]+(x[1]-a[:,1])*(b[:,0]-a[:,0])/(b[:,1]-a[:,1]))%2)==1
def tess(loops, ids, keep):
    points=np.concatenate(loops)
    edges=[]
    n=0
    for loop in loops:
        edges.extend((n+i,n+(i+1)%len(loop)) for i in range(len(loop)))
        n+=len(loop)
    _,_,faces,orig,_,_=delaunay_2d_cdt([Vector(p) for p in points],edges,[],0,1e-7)
    if len(orig)!=len(points) or any(len(x)!=1 for x in orig):
        raise ValueError('Projected constraints created an unexpected vertex')
    lookup=np.concatenate(ids)
    return [lookup[ii].tolist() for face in faces if keep(points[ii:=[orig[i][0] for i in face]].mean(0))]
def coupon(tag,key):
    x=d[key+'v'].copy(); f=d[key+'f'].tolist(); rim=d[key+'rim']
    socket=key=='h'
    if socket:
        x[d['hprofiles'].ravel(),:2]*=scale[tag]['factor']
        x[:,[0,2]]*=-1
    up=6.15 if socket else 4.4
    x[:,2]+=up
    z=up-1.6
    v=x.tolist()
    def add(points):
        ii=np.arange(len(v),len(v)+len(points))
        v.extend(np.asarray(points).tolist())
        return ii
    upper=add(np.column_stack((foot,np.full(4,z))))
    lower=add(np.column_stack((foot,np.zeros(4))))
    f.extend(tess([foot,x[rim,:2]],[upper,rim],lambda q:inside(q,foot) and not inside(q,x[rim,:2])))
    f.extend([lower[[0,1,2]].tolist(),lower[[0,2,3]].tolist()])
    for i in range(1,4):
        k=(i+1)%4
        f.extend([[lower[i],lower[k],upper[k]],[lower[i],upper[k],upper[i]]])
    forwall=np.array([[-11,0],[11,0],[11,z],[-11,z]])
    glyph=[np.array(p)+[-2,.48] for p in letters[tag]]
    ap=np.array(arrow)
    if socket: ap[:,1]=1.82-ap[:,1]
    glyph.append(ap+[2,.48])
    def graphic(q):
        return sum(inside(q,g) for g in glyph)%2==1
    def xyz(q,y):
        return np.column_stack((q[:,0],np.full(len(q),y),q[:,1]))
    entries=[add(xyz(p,-8)) for p in glyph]
    ends=[add(xyz(p,-7.62)) for p in glyph]
    f.extend(tess([forwall,*glyph],[np.r_[lower[:2],upper[[1,0]]],*entries],
                  lambda q:inside(q,forwall) and not graphic(q)))
    f.extend(tess(glyph,ends,graphic))
    for entry,end in zip(entries,ends):
        for i in range(len(entry)):
            k=(i+1)%len(entry)
            f.extend([[entry[i],entry[k],end[k]],[entry[i],end[k],end[i]]])
    name=f'{tag}_'+('Socket' if socket else 'Plug')
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(v,[],f); mesh.update()
    bm=bmesh.new(); bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    bm.to_mesh(mesh); bm.free()
    o=bpy.data.objects.new(name,mesh)
    scene.collection.children[tag].objects.link(o)
    o.location=(13+26*'ABC'.index(tag), 31 if socket else 10, 0)
    o.color=(*[(.35,.62,.80),(.35,.72,.51),(.78,.52,.27)]['ABC'.index(tag)],1)
    o['Minimum nominal target mm']=scale[tag]['target']
    o['Role']='socket' if socket else 'plug'
    return o
objects=[]
for tag in 'ABC':
    scene.collection.children.link(bpy.data.collections.new(tag))
    for key in 'eh': objects.append(coupon(tag,key))
payload={}
for o in objects:
    m=o.data; coords=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',coords)
    m.calc_loop_triangles()
    fs=np.empty(len(m.loop_triangles)*3,np.int32); m.loop_triangles.foreach_get('vertices',fs)
    payload[o.name+'_v']=coords.reshape(-1,3)
    payload[o.name+'_f']=fs.reshape(-1,3)
    payload[o.name+'_offset']=np.array(o.location)
np.savez_compressed(root/'scratch/coupons.npz',**payload)
sys.dont_write_bytecode=True
sys.path.insert(0,r'C:/Users/eduar/.agents/skills/blender-asset-qa/scripts')
import qa_check
qa=qa_check.run(objects=[o.name for o in objects],profile='print')
(root/'logs/asset_qa.json').write_text(json.dumps(qa,default=str,indent=2))
world=bpy.data.worlds.new('Review background'); world.color=(.25,.25,.25); scene.world=world
scene.render.engine='BLENDER_WORKBENCH'
sd=scene.display.shading
sd.light='STUDIO'; sd.color_type='OBJECT'; sd.show_cavity=True; sd.cavity_type='BOTH'; sd.show_shadows=True
data=bpy.data.cameras.new('Review camera')
cam=bpy.data.objects.new('Review camera',data)
scene.collection.objects.link(cam); scene.camera=cam
data.type='ORTHO'; data.ortho_scale=87
aim=Vector((39,21,2.5))
cam.location=aim+Vector((12,-67,75))
cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=1420; scene.render.resolution_y=760; scene.render.resolution_percentage=100
scene.render.filepath='//coupons_side_by_side.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'scratch/coupon_source.blend'))
scene.render.filepath=str(root/'out/coupons_side_by_side.png')
bpy.ops.render.render(write_still=True)

