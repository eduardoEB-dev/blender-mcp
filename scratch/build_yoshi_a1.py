from pathlib import Path
root=Path(r'D:\Blender\blender-mcp')
src=(root/'Projects/Workflows/3MF_Print_Optimize/x2d_to_a1mini.py').read_text()
src=src.replace('    assert w <= BED and h <= BED', '''    if w > BED-16 or h > BED-16:
        assert not multi, 'manual multicolor arrangement needed'
        x,y,rowh=8.,8.,0.
        bounds=[]
        for oid in ids:
            vv=np.concatenate([p[1] for p in wp[oid]])[:,:2]-(ox,oy)
            ll,hh=vv.min(0),vv.max(0)
            bounds.append((oid,ll,hh,hh-ll))
        for oid,ll,hh,sz in sorted(bounds,key=lambda q:-q[3][1]):
            if x+sz[0]>BED-8:
                x=8.; y+=rowh+18.; rowh=0.
            assert y+sz[1]<=BED-8,(pn,oid,sz,y)
            shift[oid]=(nx+x-ll[0],ny+y-ll[1],ox,oy)
            print('repacked',pn,oid,'at',x,y,'size',sz)
            x+=sz[0]+18.; rowh=max(rowh,sz[1])
        continue
    assert w <= BED and h <= BED''')
exec(compile(src,'yoshi_a1_converter','exec'))
