"""Build the full-size X2D print project from verified current STLs and joint masks."""
from pathlib import Path
import numpy as np,json,zipfile,uuid,math,sys,re
from xml.sax.saxutils import escape
ROOT=Path(r'G:\Blender\blender-mcp');W=ROOT/'Projects/SnoopyCandle/Scripts/chubbybeagle_print_work';DEST=W/'ChubbyBeagleCandleHolder_X2D_prepared.3mf'
TEMPLATE=ROOT/'Projects/SnoopyCandle/STL/ChubbyBeagle/ChubbyBeagleCandleHolder.3mf'
X2D=ROOT/'Projects/SnoopyCandle/STL/Final -Etsy/Beagle Dog Bowl Candle Holder X2D - Final.3mf'
CACHE=W/'reduced_cache' if (W/'reduced_cache').exists() else W
meshes={p.stem:{k:v for k,v in np.load(p).items()} for p in CACHE.glob('*.npz')}
def to_down(n):
 n=np.array(n,float);n/=np.linalg.norm(n);d=np.array([0.,0,-1]);ax=np.cross(n,d);s=np.linalg.norm(ax);c=n@d
 if s<.0001:return np.eye(3) if c>0 else np.diag([1.,-1,-1])
 k=ax/s;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
 return np.eye(3)+s*K+(1-c)*K@K
# label, parts, filament, bed-facing outward normal, plate, supports
spec=[('Body',['PlushDog'],2,(0,0,-1),1,True),('Feet',['PlushFeet'],2,(0,0,1),2,False),
 ('Arm_Left',['PlushArmL'],2,(0,0,1),3,True),('Arm_Right',['PlushArmR'],2,(0,0,1),3,True),
 ('Tail',['PlushTail'],2,(0,-.9805807,.1961161),3,True),
 ('Ear_Left',['PlushEarL'],4,(.91165,.36181,-.19489),4,True),('Ear_Right',['PlushEarR'],4,(-.9749,-.00192,-.22262),4,True),
 ('Nose',['PlushNose'],4,(.01191,.91359,-.40647),4,False),
 ('Eye_Left',['EyeL_black'],4,(.25256,.91693,-.30897),4,False),('Eye_Right',['EyeR_black'],4,(-.25256,.91693,-.30897),4,False),
 ('Hat_Brown',['Hat'],1,(0,0,-1),5,True),('Hat_Brim_Brown',['HatBrim'],1,(.1215,-.0584,.9909),6,True),
 ('Hat_Band_Beige',['HatCuff'],5,(0,0,-1),7,True),('Tongue_Red',['PlushTongue'],3,(0,1,.5),8,True)]
for n in ['PlushBiscuit1','PlushBiscuit2','PlushBiscuit3','PlushBiscuit4']:
 spec.append((n,[n],2,(0,0,-1),3,False))
for n in ['GlueKey12','GlueKey13','GlueKey14','GlueKey15']:
 # Largest real face down, so the rectangular keys print lying on a broad side.
 z=meshes[n];q=z['v'][z['t']].astype(float);cr=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);ar=np.linalg.norm(cr,axis=1);nrm=cr[np.argmax(ar)];nrm/=np.linalg.norm(nrm)
 spec.append((n,[n],2,nrm,3,False))
spec.extend([('Eye_Left_Dome_White',['EyeL_dome'],2,(.25256,.91693,-.30897),2,False),('Eye_Right_Dome_White',['EyeR_dome'],2,(-.25256,.91693,-.30897),2,False)])
objects=[]
for oid,(label,names,color,normal,plate,support) in enumerate(spec,1):
 V=np.concatenate([meshes[n]['v'] for n in names]);center=(V.min(0)+V.max(0))/2;R=to_down(normal);local=(V-center)@R.T
 # In-plane rotation minimizes each object's bounding rectangle (for packing).
 if plate in [2,3,4]:
  cand=[]
  for deg in [0,90]:
   a=math.radians(deg);Z=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]);Q=local@Z.T;dim=np.ptp(Q,0);cand.append((dim[1],Z))
  Z=min(cand,key=lambda p:p[0])[1];R=Z@R;local=(V-center)@R.T
 lo,hi=local.min(0),local.max(0);dim=hi-lo
 objects.append(dict(id=oid,label=label,names=names,color=color,plate=plate,support=support,center=center,R=R,lo=lo,hi=hi,size=dim))
# BBox packing with 15 mm gaps for supports, centered on each X2D plate.
for plate in range(1,9):
 obs=[o for o in objects if o['plate']==plate]
 if plate==2:
  for o in obs:
   cx=100 if o['label']=='Eye_Left_Dome_White' else 156
   target=np.array([128,128]) if o['label']=='Feet' else np.array([cx,226])
   o['xy']=target-(o['lo'][:2]+o['hi'][:2])/2
 elif len(obs)==1:
  o=obs[0];o['xy']=np.array([128,128])-(o['lo'][:2]+o['hi'][:2])/2
 else:
  # Shelf pack ordered by height. Reserve 12 mm around the plate boundary.
  x=y=12.;rowh=0
  for o in sorted(obs,key=lambda p:-p['size'][1]):
   w,h=o['size'][:2]
   if x+w>244:x=12.;y+=rowh+15.;rowh=0
   assert y+h<=244,(plate,o['label'],o['size'],y)
   o['xy']=np.array([x,y])-o['lo'][:2];x+=w+15;rowh=max(rowh,h)
  bounds=np.array([o['xy']+o['lo'][:2] for o in obs]);tops=np.array([o['xy']+o['hi'][:2] for o in obs]);shift=np.array([128,128])-(bounds.min(0)+tops.max(0))/2
  for o in obs:o['xy']+=shift
for o in objects:
 assert max(o['size'][:2])<250 and o['size'][2]<261,(o['label'],o['size'])
 print(o['id'],o['label'],'plate',o['plate'],'dims',o['size'].round(2))
# Five PLA Basic colors, preserving the verified X2D printer and six filament variants.
z=zipfile.ZipFile(TEMPLATE);xt=zipfile.ZipFile(X2D);cfg=json.loads(xt.read('Metadata/project_settings.config'));nf0=len(cfg['filament_colour']);nf=5;NV=len(cfg['filament_extruder_variant'])//nf0
skip={'wipe_tower_x','wipe_tower_y','flush_volumes_matrix','flush_volumes_vector','different_settings_to_system','printable_area'}
for k,v in list(cfg.items()):
 if k in skip or not isinstance(v,list):continue
 if len(v)==nf0:cfg[k]=[v[1]]*nf
 elif len(v)==nf0*NV:cfg[k]=v[NV:2*NV]*nf
cfg.update(filament_colour=['#8B5A2B','#FFFFFF','#C12E1F','#000000','#D8C3A5'],filament_self_index=[str(i+1) for i in range(nf) for _ in range(NV)],filament_map=['1']*nf,
 flush_volumes_matrix=['0' if i==j else '500' for i in range(nf) for j in range(nf)]*2,flush_volumes_vector=['140']*(2*nf),wipe_tower_x=['200']*8,wipe_tower_y=['10']*8,
 different_settings_to_system=['']*(nf+2))
settings={'layer_height':'0.16','initial_layer_print_height':'0.2','wall_loops':'4','sparse_infill_density':'15%','sparse_infill_pattern':'gyroid',
 'top_shell_layers':'5','bottom_shell_layers':'5','precise_z_height':'1','outer_wall_speed':'40','outer_wall_acceleration':'1000','print_sequence':'by layer',
 'fuzzy_skin':'none','fuzzy_skin_thickness':'0.2','fuzzy_skin_point_distance':'0.6','fuzzy_skin_first_layer':'0',
 'enable_prime_tower':'0','flush_into_support':'0','support_filament':'0','support_interface_filament':'0','support_top_z_distance':'0.275',
 'support_bottom_z_distance':'0.2','support_critical_regions_only':'0','support_type':'tree(auto)','support_style':'tree_slim','support_threshold_angle':'30',
 'support_on_build_plate_only':'1','curr_bed_type':'Supertack Plate','seam_position':'back','seam_slope_type':'none','brim_object_gap':'0.15',
 'enable_support':'0','brim_type':'no_brim','brim_width':'5'}
for k,v in settings.items():
 assert k in cfg,k
 cfg[k]=[v]*len(cfg[k]) if isinstance(cfg[k],list) else v
cfg['filament_multi_colour']=list(cfg['filament_colour'])
cfg['filament_settings_id']=['Bambu PLA Basic @BBL X2D 0.4 nozzle']*nf
cfg['different_settings_to_system'][0]=';'.join(sorted(settings))
for k in ['additional_cooling_fan_speed','first_x_layer_fan_speed','close_additional_fan_first_x_layers']:
 if k in cfg:cfg[k]=['0']*len(cfg[k])
header='<?xml version="1.0" encoding="UTF-8"?>\n'
ns='unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
metadata='<metadata name="Application">BambuStudio-02.08.04.57</metadata>\n<metadata name="BambuStudio:3mfVersion">1</metadata>\n<metadata name="Title">ChubbyBeagle Candle Holder - full-size X2D</metadata>\n'
main=[header+'<model '+ns+'>\n'+metadata+' <resources>\n'];ms=[header+'<config>\n'];rels=[];files={};report=[];subid=1000
for o in objects:
 oid=o['id'];parts=[];comps=[];path=f'3D/Objects/object_{oid}.model';meshxml=[header+'<model '+ns+'>\n <resources>\n'];totalfaces=0
 for name in o['names']:
  subid+=1;V=meshes[name]['v'].astype(float)-o['center'];T=meshes[name]['t'];maskfile=CACHE/(name+'_fuzzy.npy');mask=np.load(maskfile) if maskfile.exists() else None
  meshxml.append(f'  <object id="{subid}" type="model"><mesh><vertices>\n')
  meshxml.extend(f'   <vertex x="{x:.9g}" y="{y:.9g}" z="{zz:.9g}"/>\n' for x,y,zz in V)
  meshxml.append('  </vertices><triangles>\n')
  for i,(a,b,c) in enumerate(T):
   fuzzy=f' paint_fuzzy_skin="{"4" if mask[i] else "8"}"' if mask is not None else ''
   meshxml.append(f'   <triangle v1="{a}" v2="{b}" v3="{c}"{fuzzy}/>\n')
  meshxml.append('  </triangles></mesh></object>\n');totalfaces+=len(T)
  uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'ChubbyBeagleCandleHolder/'+name))
  comps.append(f'    <component p:path="/{path}" objectid="{subid}" p:UUID="{uid}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n')
  partmeta={'name':name,'extruder':str(o['color']),'matrix':'1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1','source_file':name+'.stl','source_object_id':'0','source_volume_id':'0',**{f'source_offset_{axis}':f'{value:.9g}' for axis,value in zip('xyz',o['center'])}}
  parts.append(f'    <part id="{subid}" subtype="normal_part" uuid="{uid}">\n'+''.join(f'      <metadata key="{k}" value="{escape(v)}"/>\n' for k,v in partmeta.items())+f'      <mesh_stat face_count="{len(T)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n')
 meshxml.append(' </resources>\n <build/>\n</model>');files[path]=''.join(meshxml).encode();del meshxml
 main.append(f'  <object id="{oid}" p:UUID="{uuid.uuid5(uuid.NAMESPACE_URL,o["label"])}" type="model"><components>\n'+''.join(comps)+'   </components></object>\n')
 rels.append(f' <Relationship Target="/{path}" Id="rel-{oid}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n')
 fuzzy=any(n in ['PlushDog','PlushArmL','PlushArmR','PlushFeet'] for n in o['names'])
 overrides={'name':o['label'],'extruder':str(o['color']),'layer_height':'0.16' if fuzzy or o['label']=='Tail' else '0.12','wall_loops':'4','sparse_infill_density':'15%','sparse_infill_pattern':'gyroid','fuzzy_skin':'none','enable_support':'1' if o['support'] else '0','seam_position':'back','seam_slope_type':'none' if fuzzy or o['plate']==3 else 'external','seam_slope_conditional':'0','wall_sequence':'inner wall/outer wall' if fuzzy else 'inner-outer-inner wall','flush_into_support':'0','support_filament':str(o['color']),'support_interface_filament':str(o['color']),'brim_type':'outer_only' if o['support'] else 'no_brim','brim_width':'5','support_top_z_distance':'0.275','support_critical_regions_only':'0'}
 if o['plate']==3:overrides['layer_height']='0.16'
 if o['label'].startswith('GlueKey') or o['label'].startswith('PlushBiscuit'):overrides.update(sparse_infill_density='100%',brim_type='outer_only',brim_width='3',seam_slope_type='none')
 if o['label']=='Feet':overrides.update(enable_support='0',brim_type='no_brim')
 if o['label']=='Body':overrides['support_on_build_plate_only']='0'
 if o['label'].startswith('Eye_') or o['label']=='Nose':overrides.update(top_surface_pattern='concentric')
 ms.append(f'  <object id="{oid}">\n'+''.join(f'    <metadata key="{k}" value="{escape(v)}"/>\n' for k,v in overrides.items())+f'    <metadata face_count="{totalfaces}"/>\n'+''.join(parts)+'  </object>\n')
 report.append({'id':oid,'name':o['label'],'parts':o['names'],'plate':o['plate'],'filament':o['color'],'dimensions_mm':o['size'].round(4).tolist(),'bed_facing_normal':np.asarray(spec[oid-1][3]).tolist(),'supports':o['support'],'fuzzy':fuzzy})
main.append(' </resources>\n <build>\n');COLS=3;STRIDE=307.2
for o in objects:
 i=o['plate']-1;xy=o['xy']+np.array([(i%COLS)*STRIDE,-(i//COLS)*STRIDE]);tr=list(o['R'].T.reshape(-1))+[xy[0],xy[1],-o['lo'][2]]
 main.append(f'  <item objectid="{o["id"]}" transform="'+ ' '.join(f'{x:.10g}' for x in tr)+'" printable="1"/>\n')
main.append(' </build>\n</model>')
plate_names=['White body','White feet and smooth eye domes','White arms tail and connectors','Black ears nose eyes and eyelids','Brown hat','Brown brim','Beige hat band','Red tongue']
for pn,label in enumerate(plate_names,1):
 ms.append('  <plate>\n'+''.join(f'    <metadata key="{k}" value="{v}"/>\n' for k,v in {'plater_id':str(pn),'plater_name':label,'locked':'false','filament_map_mode':'Auto For Flush'}.items()))
 for o in objects:
  if o['plate']==pn:ms.append('    <model_instance>\n'+f'      <metadata key="object_id" value="{o["id"]}"/>\n      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="'+str(o['id'])+'"/>\n    </model_instance>\n')
 ms.append('  </plate>\n')
ms.append('  <assemble/>\n</config>')
files.update({'3D/3dmodel.model':''.join(main).encode(),'3D/_rels/3dmodel.model.rels':(header+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'+''.join(rels)+'</Relationships>').encode(),'Metadata/model_settings.config':''.join(ms).encode(),'Metadata/project_settings.config':json.dumps(cfg,indent=2).encode()})
for name in ['[Content_Types].xml','_rels/.rels']:files[name]=z.read(name)
# Every referenced thumbnail must exist for Bambu's importer.
for name in z.namelist():
 if name.endswith('.png'):files[name]=z.read(name)
# Keep mesh resources inline: Bambu's external-resource importer crashes on
# this hand-built package; the equivalent standard core resources slice correctly.
mesh_resources=[]
for path in list(files):
 if path.startswith('3D/Objects/'):
  mesh_resources.extend(re.findall(r'<object\b.*?</object>',files.pop(path).decode(),re.S))
main_text=files['3D/3dmodel.model'].decode().replace('<resources>','<resources>\n'+'\n'.join(mesh_resources),1)
main_text=re.sub(r' p:path="[^"]+"','',main_text)
files['3D/3dmodel.model']=main_text.encode()
files.pop('3D/_rels/3dmodel.model.rels',None)
with zipfile.ZipFile(DEST,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zo:
 for name,data in files.items():zo.writestr(name,data)
(W/'print_layout.json').write_text(json.dumps(report,indent=2));print('BUILT',DEST,DEST.stat().st_size)
