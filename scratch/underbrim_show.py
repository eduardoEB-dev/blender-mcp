import bpy, numpy as np
o=bpy.data.objects['_SC_Rest_Rebuild']; bk=bpy.data.objects['hat_BEFORE_UNDERBRIM_SMOOTH']
print('hat mesh',o.data.name,'verts',len(o.data.vertices),'backup verts',len(bk.data.vertices),'hat visible',o.visible_get())
m=np.array(o.matrix_world); n=len(o.data.vertices); a=np.empty(n*3);o.data.vertices.foreach_get('co',a);W=a.reshape(-1,3)@m[:3,:3].T+m[:3,3]
c=np.array([234.30,2.69]); d=W[:,:2]-c; th=np.degrees(np.arctan2(d[:,1],d[:,0])); r=np.hypot(*d.T); v=W[:,2]-(W[:,0]*0.0196-W[:,1]*0.0021+257.9011)
sel=(th>-107)&(th<3)&(np.abs(v)<0.003)&(r>61)
# corner verts = plane verts on outer edge (max r per small theta)
for x in bpy.context.selected_objects: x.select_set(False)
o.select_set(True); bpy.context.view_layer.objects.active=o
cv=np.zeros(n,bool)
for t0 in np.arange(-107,3,0.2):
    s=np.where(sel&(th>=t0)&(th<t0+0.2))[0]
    if len(s): cv[s[np.argmax(r[s])]]=True
o.data.vertices.foreach_set('select',cv); o.data.edges.foreach_set('select',np.zeros(len(o.data.edges),bool)); o.data.polygons.foreach_set('select',np.zeros(len(o.data.polygons),bool))
print('corner verts selected',cv.sum())
for win in bpy.context.window_manager.windows:
    for area in win.screen.areas:
        if area.type=='VIEW_3D':
            reg=[x for x in area.regions if x.type=='WINDOW'][0]
            with bpy.context.temp_override(window=win,area=area,region=reg):
                bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='VERT')
                bpy.ops.view3d.view_selected()
            print('framed'); break
