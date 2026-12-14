"""C2 production construction, mm in the unchanged master frame."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from c2_fasteners import *
import numpy as np
from mathutils import Vector
start()
sc=b.context.scene
src=P/'Blender/Spitfire_Source.blend'
assert src.stat().st_size<10**9 and not b.data.filepath
with b.data.libraries.load(str(src),link=False) as (a,d):
 d.objects=['MASTER_Spitfire_240']
body=d.objects[0];sc.collection.objects.link(body);body.hide_select=False;body.hide_set(False);body.name='B1'
b.context.view_layer.update()
print(body.matrix_world,body.dimensions,flush=True)
assert abs(body.dimensions.y-240)<.001
def clone(o,name):
 q=o.copy();q.data=o.data.copy();q.name=name;sc.collection.objects.link(q);return q
def rect(x1,x2,y1,y2,z1,z2):
 return box(x2-x1,y2-y1,z2-z1,(x1+x2)/2,(y1+y2)/2,z1)
def bore(x,y,z0,z1):
 return prism([(x+1.05*cos(i*pi/24),y+1.05*sin(i*pi/24)) for i in range(48)],z0,z1,2)
def apply(o,t,op='DIFFERENCE'):
 cut(o,t,op)
 print(o.name,op,len(o.data.vertices),flush=True)
 assert len(o.data.vertices)>0
def separate(name,tool):
 o=clone(body,name);apply(o,clone(tool,'extract'),'INTERSECT');apply(body,tool);return o
# Windshield cowl. Protect steering rim and outboard mirror.
glass=rect(-39,39,-37,6,56.5,90)
apply(glass,rect(7,30,-10,7,55,61))
apply(body,glass)
for x in [-16,16]: apply(body,bore(x,-22,53.5,57))
# Detach the cantilevered column on the dash face.
steer=separate('IN4',rect(6.5,29.8,-12,2,40.7,61))
def column_pin():
 return prism([(48+1.05*cos(i*pi/24),18.4+1.05*sin(i*pi/24)) for i in range(48)],-15,-9,1)
for o in (body,steer):apply(o,column_pin())
# Dash plane y=-14, perimeter left clear of column
apply(body,rect(-25,10,-14,-11,43,49))
apply(body,rect(-24,9,-15.5,-13.9,43.5,48.5))
roof=separate('IN6',rect(-41,41,44,67,53.0,90))
for x in [-8,8]:
 for o in (body,roof):apply(o,bore(x,59.5,50,56))
# Back corners inset from rear wheel cavities, no holes through floor
def cockpit(g):
 a=33.5-g;r=27.5-g
 return prism([(-a,-10+g),(a,-10+g),(a,31-g),(r,38-g),(r,43.25-g),(-r,43.25-g),(-r,38-g),(-a,31-g)],18,90,2)
tub=clone(body,'IN1');apply(tub,cockpit(.25),'INTERSECT');apply(body,cockpit(0))
def islands(o):
 active(o);O.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.mesh.separate(type='LOOSE');O.mode_set(mode='OBJECT')
 parts=sorted(b.context.selected_objects,key=lambda q:len(q.data.vertices),reverse=True)
 print(o.name,[(len(q.data.vertices),[round(d,2) for d in q.dimensions]) for q in parts[:10]],flush=True)
for o in [steer,roof,tub,body]:islands(o)
save('Body')

