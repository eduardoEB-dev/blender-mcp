import numpy as np,json
SC='D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/'
PICK_KEY='arm_l_circle'
exec(open(SC+'knight_arm_circle.py').read())
A=bpy.data.objects['_A'];B=bpy.data.objects['_B']
cw,R,r=circle_frame();M=to_world_mat(cw,R)
pa=np.load(SP+'/pa.npy');nv=Vector((-.65626685,.74995232,-.08297793)).normalized()
P2=np.array(json.load(open(SCRIPTS+'knight_cut_picks.json'))['arm_l_seam']);c2=P2.mean(0);n2=np.linalg.svd(P2-c2)[2][2];n2=n2 if n2@(-c2*[1,1,0])>0 else -n2
nv=Vector(n2)
Bm=B.matrix_world;print(A.matrix_world.to_translation(),Bm.to_translation())
def wall(o,x,y,ang,psz,off,sg):
    w=9
    Rz=Matrix.Rotation(ang,3,'Z')
    for s_ in (-1,1):
        cc=Vector((x+s_*off*math.cos(ang),y+s_*off*math.sin(ang),0))
        for a in (-psz/2,0,psz/2):
            for b in (-psz/2,0,psz/2):
                if a==0 and b==0: continue
                for k in (2.0,2.6,3.2):
                    p=(M@(cc+(Rz@Vector((a,b,0)))))+nv*(sg*k)
                    hit,co,no,idx=o.closest_point_on_mesh(p)
                    if not hit: return 0
                    # inside check via ray parity not needed: both solid here
                    w=min(w,(co-p).length)
    return round(w,2)
res=[]
for ang_d in range(0,180,15):
    for dx in np.arange(-3,3.1,1):
        for dy in np.arange(-3,3.1,1):
            ang=math.radians(ang_d);x=pa[0]+dx;y=pa[1]+dy
            res.append((min(wall(A,x,y,ang,6,4.5,-1),wall(B,x,y,ang,6,4.5,1)),wall(A,x,y,ang,6,4.5,-1),wall(B,x,y,ang,6,4.5,1),ang_d,float(dx),float(dy)))
res.sort(reverse=True);print(res[:6])
for psz,off in ((5,3.8),(4,3.5)):
    print(psz,sorted([(min(wall(A,pa[0]+dx,pa[1]+dy,math.radians(a),psz,off,-1),wall(B,pa[0]+dx,pa[1]+dy,math.radians(a),psz,off,1)),a,dx,dy) for a in range(0,180,30) for dx in (-2,-1,0,1,2) for dy in (-2,-1,0,1,2)],reverse=True)[:3])
