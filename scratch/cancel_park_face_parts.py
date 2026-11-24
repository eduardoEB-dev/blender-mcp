import bpy,json
names=['EyeL_dome','EyeL_black','EyeR_dome','EyeR_black','PlushNose']
report=[]
for name in names:
 o=bpy.data.objects[name];key='face_seat_original_world_matrix'
 if key in o:
  src=list(o[key]);err=max(abs(o.matrix_world[r][c]-src[4*r+c]) for r in range(4) for c in range(4))
  assert err<0.0001,'Unexpected position change; leave for inspection'
  del o[key]
 if 'face_seat_park_offset' in o:del o['face_seat_park_offset']
 report.append({'object':name,'position_unchanged':True})
print(json.dumps(report))
