# Build test copies of the print 3mf with plate-1 Body mesh replaced by orig/new V5 head (centered, on bed, paint stripped). Originals untouched.
import numpy as np, re, shutil, os, zipfile, sys
D=os.path.dirname(os.path.abspath(__file__)); X=os.path.join(D,'x')
for tag in ('orig','new'):
    z=np.load(os.path.join(D,tag+'.npz')); V=z['V'].copy(); T=z['T']
    c=(V.min(0)+V.max(0))/2; V-=c; h=V[:,2].max()-V[:,2].min()
    out=os.path.join(D,'test_'+tag); shutil.rmtree(out,ignore_errors=True); shutil.copytree(X,out)
    o=open(os.path.join(out,'3D/Objects/object_1.model'),encoding='utf-8').read()
    head=o[:o.index('<mesh>')]; tail=o[o.index('</mesh>')+len('</mesh>'):]
    vs='\n'.join('     <vertex x="%.6f" y="%.6f" z="%.6f"/>'%tuple(p) for p in V)
    ts='\n'.join('     <triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in T)
    open(os.path.join(out,'3D/Objects/object_1.model'),'w',encoding='utf-8').write(head+'<mesh>\n    <vertices>\n'+vs+'\n    </vertices>\n    <triangles>\n'+ts+'\n    </triangles>\n   </mesh>'+tail)
    m=open(os.path.join(out,'3D/3dmodel.model'),encoding='utf-8').read()
    m=re.sub(r'(<item objectid="2" [^>]*transform="1 0 0 0 1 0 0 0 1 )([\d.\-e]+) ([\d.\-e]+) ([\d.\-e]+)"',lambda g:g.group(1)+'%s %s %.6f"'%(g.group(2),g.group(3),h/2),m)
    open(os.path.join(out,'3D/3dmodel.model'),'w',encoding='utf-8').write(m)
    s=open(os.path.join(out,'Metadata/model_settings.config'),encoding='utf-8').read()
    s=s.replace('face_count="240568"','face_count="%d"'%len(T))
    open(os.path.join(out,'Metadata/model_settings.config'),'w',encoding='utf-8').write(s)
    fn=os.path.join(D,'test_'+tag+'.3mf')
    with zipfile.ZipFile(fn,'w',zipfile.ZIP_DEFLATED) as zf:
        for r,_,fs in os.walk(out):
            for f in fs:
                p=os.path.join(r,f); zf.write(p,os.path.relpath(p,out).replace(os.sep,'/'))
    print(tag,'tris',len(T),'height %.3f'%h,'->',fn,os.path.getsize(fn))
