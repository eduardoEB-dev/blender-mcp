"""Split pinched edges (4 triangles on 1 edge) by doubling one corner: same shape, no non-manifold edge. Used by s55_split_plates.py; on a finished file: python -I Scripts/s55_unpinch.py in.3mf out.3mf (paint + settings kept)"""
import collections, re, sys, zipfile
import numpy as np


def unpinch(T):
    """-> new T, list of old vertex ids to append (in order)"""
    T = np.array(T).copy(); n0 = n = int(T.max()) + 1 if len(T) else 0; add = []
    def edges():
        W = collections.defaultdict(list)
        for i, t in enumerate(T.tolist()):
            for k in range(3): W[tuple(sorted((t[k], t[(k + 1) % 3])))].append(i)
        return W
    W = edges()
    for e in [e for e in W if len(W[e]) > 2]:
        for a in e:
            F = np.where((T == a).any(1))[0].tolist(); left = set(F); fans = []
            while left:
                st = [left.pop()]; fan = set(st)
                while st:
                    f = st.pop()
                    for b in T[f].tolist():
                        if b == a: continue
                        w = [g for g in F if b in T[g]]
                        if len(w) == 2:
                            for g in w:
                                if g in left: left.discard(g); fan.add(g); st.append(g)
                fans.append(fan)
            if len(fans) > 1: break
        for fan in fans[1:]:
            for f in fan: T[f][T[f] == a] = -(len(add) + 1)
            add.append(a)
            T[T == -len(add)] = 10**8 + len(add) - 1
    return T, add


def bad(T):
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); u = np.unique(np.sort(E, 1), axis=0, return_counts=True)[1]; d = np.unique(E, axis=0, return_counts=True)[1]
    return int((u != 2).sum()), int((d > 1).sum())


def fix(V, T):
    T, add = unpinch(T); T = np.where(T >= 10**8, T - 10**8 + len(V), T); return (np.concatenate([V, V[add]]) if add else V), T


if __name__ == "__main__":
    zi = zipfile.ZipFile(sys.argv[1]); zo = zipfile.ZipFile(sys.argv[2], "w", zipfile.ZIP_DEFLATED)
    def obj(m):
        o = m.group(0); tr = re.compile(r'(<triangle v1=")(\d+)(" v2=")(\d+)(" v3=")(\d+)(")'); T = np.array([[int(x[1]), int(x[3]), int(x[5])] for x in tr.findall(o)])
        if not len(T): return o
        vs = re.findall(r"<vertex [^>]*/>", o); b0 = bad(T); N, add = unpinch(T); N = np.where(N >= 10**8, N - 10**8 + len(vs), N); print("bad/reversed edges", b0, "->", bad(N), "corners added", len(add))
        if not add: return o
        it = iter(N.tolist())
        def sub(x): t = next(it); return f"{x[1]}{t[0]}{x[3]}{t[1]}{x[5]}{t[2]}{x[7]}"
        return tr.sub(sub, o).replace("</vertices>", "".join(vs[a] for a in add) + "</vertices>", 1)
    for i in zi.infolist():
        d = zi.read(i)
        if i.filename.endswith(".model"): d = re.sub(r"<object id=.*?</object>", obj, d.decode("utf8"), flags=re.S).encode("utf8")
        zo.writestr(i, d)
    zo.close()
