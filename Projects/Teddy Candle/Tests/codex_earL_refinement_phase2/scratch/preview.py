import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from source import *
def mesh(name,v,f,color):
    unique,ix=np.unique(f,return_inverse=True)
    data=bpy.data.meshes.new(name)
    data.from_pydata(v[unique].tolist(),[],ix.reshape(f.shape).tolist())
    data.update()
    o=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(o)
    o.color=(*color,1)
    return o
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=.001
    scene.unit_settings.length_unit='MILLIMETERS'
    scene.render.engine='BLENDER_WORKBENCH'
    s=scene.display.shading
    s.light='STUDIO'
    s.studiolight_rotate_z=.35
    s.color_type='OBJECT'
    s.show_shadows=True
    s.show_cavity=True
    s.cavity_type='BOTH'
    s.show_specular_highlight=True
    s.background_type='WORLD'
    scene.world=bpy.data.worlds.new("Review world")
    scene.world.color=(.32,.32,.32)
    data=bpy.data.cameras.new('Review')
    camera=bpy.data.objects.new('Review',data)
    bpy.context.collection.objects.link(camera)
    scene.camera=camera
    data.type='ORTHO'
    data.clip_end=1000
    return camera
def shot(camera,point,direction,name,scale=34,res=700):
    scene=bpy.context.scene
    camera.location=Vector(point)+Vector(direction).normalized()*110
    camera.rotation_euler=(Vector(point)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=scale
    scene.render.resolution_x=scene.render.resolution_y=res
    scene.render.resolution_percentage=100
    scene.render.filepath=str(root/'out'/f'{name}.png')
    bpy.ops.render.render(write_still=True)
def seam(v,ring):
    curve=bpy.data.curves.new('Seam marker','CURVE')
    curve.dimensions='3D'; curve.bevel_depth=.085; curve.bevel_resolution=2
    s=curve.splines.new('POLY'); s.points.add(len(ring)-1)
    for p,x in zip(s.points,v[ring]):p.co=(*x,1)
    s.use_cyclic_u=True
    o=bpy.data.objects.new('Crease trace',curve)
    bpy.context.collection.objects.link(o)
    o.color=(.89,.19,.028,1)
    return o
if __name__=='__main__':
    a=np.load(root/'scratch/shells.npz')
    v=a['v']
    camera=setup()
    head=mesh('Remaining original skin',v,a['head'],(.49,.61,.68))
    ear=mesh('Ear.L original skin',v,a['ear'],(.49,.61,.68))
    seam(v,a['ring'])
    for i,d in enumerate([(1,-1,.3),(1,1,.3),(.48,.15,1),(.7,0,-.4)]):
        shot(camera,(27,9,91),d,f'seam_{i+1}')


