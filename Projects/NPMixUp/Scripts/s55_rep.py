"""Sliced folder (out.3mf + plate_1.gcode + result.json from bambu-studio --slice) -> time, grams, nozzle map, colour changes per nozzle (slot>slot). python Scripts/s55_rep.py <folder>"""
import zipfile,re,json,sys,collections
o=sys.argv[1];s=zipfile.ZipFile(o+'/out.3mf').read('Metadata/slice_info.config').decode()
t=int(re.search(r'prediction" value="(\d+)',s)[1]);print('time',t//3600,t%3600//60,'map',re.search(r'filament_maps" value="([^"]*)',s)[1],'g',re.findall(r'used_g="([\d.]+)',s),re.findall(r'<warning[^>]*>',s))
r=json.load(open(o+'/result.json'));p=r['sliced_plates'][0];print(r['return_code'],r.get('error_string'),p.get('warning_message'),'flush h',p['feature_type_times']['Flush']/3600,'changes',p['filament_change_times'])
mp=re.search(r'filament_maps" value="([^"]*)',s)[1].split();N=[str(i+1) for i in range(9)]
last={};c=collections.Counter();cur=None;xm={};x=0
for l in open(o+'/plate_1.gcode',errors='replace'):
    m=re.match(r'M620 S(\d+)',l)
    if m and int(m[1])<7:
        a=int(m[1]);q=last.get(mp[a])
        if q is not None and q!=a:c[N[q]+'>'+N[a]]+=1
        last[mp[a]]=a;cur=a
    elif l.startswith('G1') and cur is not None and ' E' in l and 'E-' not in l:
        m=re.search(r'X([\d.]+)',l)
        if m: xm[N[cur]]=min(xm.get(N[cur],999),float(m[1]))
    elif l.startswith('; flush_volumes_matrix') or l.startswith('; flush_multiplier ='): print(l[:330].strip())
print('same-nozzle changes',c.most_common());print('min x',xm)
