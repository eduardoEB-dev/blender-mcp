"""Blender background, open Body_v009. Local ruled seam with separate panel fits."""
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree

base = Path(bpy.data.filepath)
assert base.name == 'Spitfire_Body_v009.blend'
P = base.parent.parent
obj = bpy.data.objects['B1']
tree = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
bm = bmesh.new()
bm.from_mesh(obj.data)
bm.verts.ensure_lookup_table()
v = np.empty((len(bm.verts),3),'f')
obj.data.vertices.foreach_get('co',v.ravel())
x,y,z = v.T
lo,hi,A,B = -34.42,-22.51,40.54,49.29

original = list(bm.verts)
def repair(s):
    local = {original[int(i)] for i in np.flatnonzero(
        (s*x>39)&(abs(y+28.5)<7)&(abs(z-45)<5.9))}
    for axis,h in [(2,A),(2,B),(1,lo),(1,hi)]:
        edges = {e for a in local for e in a.link_edges
                 if (e.verts[0].co[axis]-h)*(e.verts[1].co[axis]-h)<=0
                 and (lo-.23<a.co.y<hi+.34 if axis==2 else A-.85<a.co.z<B+.85)}
        faces = {f for e in edges for f in e.link_faces}
        geom = list(edges|faces|{a for e in edges for a in e.verts})
        n = np.eye(3)[axis]
        res = bmesh.ops.bisect_plane(bm,geom=geom,dist=.000001,plane_co=h*n,plane_no=n)
        local.update(a for a in res['geom_cut'] if isinstance(a,bmesh.types.BMVert))
    faces = {f for a in local for f in a.link_faces}
    inside = {f for f in faces if lo<f.calc_center_median().y<hi and A<f.calc_center_median().z<B}
    rim = {e for f in inside for e in f.edges if any(g not in inside for g in e.link_faces)}
    border = {a for e in rim for a in e.verts}
    assert all(sum(e in rim for e in a.link_edges)==2 for a in border)
    bmesh.ops.delete(bm,geom=list(inside),context='FACES')
    bmesh.ops.triangulate(bm,faces=[f for f in faces if f.is_valid and len(f.verts)>3])
    def chain(axis,h):
        group = {a for a in border if abs(a.co[axis]-h)<.000009}
        start = min(group,key=lambda a:a.co[3-axis])
        seq = [start]
        group.remove(start)
        while group:
            a = seq[-1]
            nxt = [e.other_vert(a) for e in a.link_edges if e in rim and e.other_vert(a) in group]
            assert len(nxt)==1,(axis,h,len(group),a)
            seq.extend(nxt)
            group.remove(nxt[0])
        return seq
    bottom,top,left,right = [chain(i,h) for i,h in [(2,A),(2,B),(1,lo),(1,hi)]]
    assert sum(map(len,[bottom,top,left,right]))==len(border)+4,([len(k) for k in (bottom,top,left,right)],len(border),[tuple(a.co) for a in border-set(bottom+top+left+right)][:6])
    def ray(y,z):
        return s*tree.ray_cast((70*s,y,z),(-s,0,0))[0].x
    # Clean v009 flanks retain the source curvature. Interpolate the panel
    # slopes in y from intact horizontal sections above and below the handle.
    def panel(a,b,anchor):
        levels = [39.6,40.1,A,B,49.6,49.9]
        ys = np.linspace(a,b,35)
        fits = [np.polyfit(ys-anchor,[ray(q,h)-ray(anchor,h) for q in ys],2) for h in levels]
        slopes = np.polyfit(np.array(levels)-45,np.array(fits)[:,:2],2)
        def value(q,h):
            c,d = np.array([(np.polyval(slopes[:,j],h-45)) for j in range(2)])
            u = q-anchor
            return ray(anchor,h)+u*(d+c*u)
        return value
    front = panel(lo,-31.65,lo)
    rear = panel(-30.34,hi,hi)
    def row(h):
        t = (h-A)/(B-A)
        # Endpoints from Work_v001, shallow curvature towards belt line.
        u = .38*t+.62*t*t
        f = -31.26+.124*u
        r = (-30.83 if s>0 else -30.812)+.155*u
        depth = .947+.435*t**3
        l,d = front(f,h),rear(r,h)
        # Interpolate the measured panel step, fading the correction
        # with zero slope into the retained rear skin.
        step = .33-.067*t
        fade = min(1,(h-A)/.6,(B-h)/.6)
        lift = (l-d-step)*fade
        d += lift
        def skin(q):
            a = (q-r)/(hi-r)
            return rear(q,h)+lift*(1-a)**2*(1+2*a)
        floor = (l+d)/2-depth
        coords = [(q,front(q,h)) for q in np.linspace(lo+.12,f-.42,18)]
        coords += [(f+w,l-e) for w,e in [(-.31,0),(-.22,.008),(-.15,.028),(-.09,.064),(-.05,.12),(-.026,.21),(0,.45)]]
        coords += [(f+.016,floor+.17),(f+.04,floor+.045),(f+.09,floor+.01),
                   ((f+r)/2,floor),(r-.09,floor+.01),(r-.04,floor+.045),(r-.02,floor+.16)]
        coords += [(r+w,d-e) for w,e in [(0,.17),(.035,.098),(.085,.048),(.15,.019),(.23,.004),(.31,0)]]
        coords += [(q,skin(q)) for q in np.linspace(r+.42,hi-.12,58)]
        return [bm.verts.new((s*p,q,h)) for q,p in coords]
    grid = [row(h) for h in np.linspace(A+.13,B-.13,70)]
    def tri(a,b,c):
        bm.faces.new((a,b,c) if s>0 else (c,b,a))
    def join(a,b,vertical=False):
        i=j=0
        while i+1<len(a) or j+1<len(b):
            if j+1==len(b) or (i+1<len(a) and (a[i+1].co-b[j].co).length<(a[i].co-b[j+1].co).length):
                verts = (a[i],a[i+1],b[j])
                i+=1
            else:
                verts = (a[i],b[j+1],b[j])
                j+=1
            tri(*(verts[::-1] if vertical else verts))
    for a,b in zip(grid,grid[1:]):
        for p,q,r,t in zip(a,a[1:],b,b[1:]):
            tri(p,q,t)
            tri(p,t,r)
    join(bottom,grid[0])
    join(grid[-1],top)
    join(left,[a[0] for a in grid],True)
    join([a[-1] for a in grid],right,True)

repair(1)
bm.verts.ensure_lookup_table()
repair(-1)
assert all(e.is_contiguous for e in bm.edges)
bm.to_mesh(obj.data)
bm.free()
out = next(p for i in range(10,1000) if not (p:=base.with_name(f'Spitfire_Body_v{i:03}.blend')).exists())
bpy.context.preferences.filepaths.file_preview_type = 'NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
with (P/'Validation/C2_report.md').open('a') as report:
    report.write(f'- Step 2 | {out.name} saved with both sweeps. All edges contiguous. Gauge and visual review pending.\n')
