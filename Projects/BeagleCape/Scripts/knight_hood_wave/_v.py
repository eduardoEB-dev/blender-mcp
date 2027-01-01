import bpy,numpy as np
def W(o):
    V=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',V);M=np.array(o.matrix_world);return V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
og=bpy.data.objects['Original_DogKnight'];wv=bpy.data.objects['TMP_HoodShell_Wave'];fx=bpy.data.objects['TMP_HoodShell_Fixed']
print('SAVED Original',len(og.data.vertices),'diff vs wave-200',np.abs(W(og)+[200,0,0]-W(wv)).max(),'Fixed',len(fx.data.vertices),'preWave' in ''.join(bpy.data.objects.keys()))
