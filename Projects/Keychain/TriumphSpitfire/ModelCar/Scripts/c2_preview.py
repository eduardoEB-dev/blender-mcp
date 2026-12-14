from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from c2_doors import *
for folder in ['blender-core','blender-asset-qa']:
 sys.path.insert(0,str(P.parents[3]/'.claude/skills-off'/folder/'scripts'))
import surface_review,self_intersect
body=load_stage(int(sys.argv[-1]));ref=P/'Blender/Spitfire_Body_v003.blend'
assert ref.stat().st_size<10**9
with b.data.libraries.load(str(ref),link=False) as (a,d):d.objects=['B1']
before=d.objects[0]
for s,side in [(1,'L'),(-1,'R')]:
 obs=[]
 for obj in [before,body]:
  v,f=arr(obj);x,y,z=v.T
  f=f[((x*s>40)&(abs(y+28)<10)&(abs(z-45)<6.5))[f].all(1)]
  ids,idx=np.unique(f,return_inverse=True)
  q=b.data.objects.new('Door',mesh('door',v[ids],idx.reshape(-1,3)));b.context.scene.collection.objects.link(q)
  obs.append(q)
  active(q);O.shade_smooth()
 surface_review.DIRS.update(side=(s,0,.08),angle=(s,.55,.26),low=(s,-.4,-.3),three_quarter=(s,-.3,.3))
 surface_review.run([obs[0].name],compare=obs[1].name,out=str(D/('Door'+side+sys.argv[-1])),views=['side','angle','low'],center=(s*43.7,-28,45),radius=8,res=384,offset=(0,0,0))
 result=self_intersect.run([obs[1].name],tol=1e-6,max_list=2)
 (P/'Validation'/('C2_patch_'+side+'.json')).write_text(json.dumps(result,indent=2))

