# Restore one object's mesh from another blend (same world placement). Usage:
#  blender -b <file.blend> --python rs_restore.py -- --object NAME --from <source.blend> [--from-object NAME] [--expect-faces N] [--dry]
# The object keeps its name, transform and collections; its mesh becomes the source object's mesh (world coordinates kept).
# Real run: <file>.blend -> <file>.blend1, save over <file>.blend. The source blend is only read.
import bpy, bmesh, sys, os, argparse
from mathutils import Matrix

ap = argparse.ArgumentParser()
ap.add_argument("--object", required=True); ap.add_argument("--from", dest="src", required=True)
ap.add_argument("--from-object", default=""); ap.add_argument("--expect-faces", type=int, default=-1); ap.add_argument("--dry", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])


def out(*a): print(*a); sys.stdout.flush()


def fail(m): out("FAIL", m); os._exit(1)


D = bpy.data.objects.get(A.object)
if D is None or D.type != 'MESH': fail("no mesh object " + A.object)
nf0 = len(D.data.polygons)
if A.expect_faces >= 0 and nf0 != A.expect_faces: fail("faces %d != expected %d" % (nf0, A.expect_faces))
src_name = A.from_object or A.object
if os.path.normcase(os.path.abspath(A.src)) == os.path.normcase(bpy.data.filepath): fail("source is the open file")
with bpy.data.libraries.load(A.src, link=False) as (fd, td):
    if src_name not in fd.objects: fail("no object %s in %s" % (src_name, A.src))
    td.objects = [src_name]
so = td.objects[0]
bm = bmesh.new(); bm.from_mesh(so.data); bm.transform(D.matrix_world.inverted() @ so.matrix_world)
old = D.data; me = bpy.data.meshes.new(old.name + "_rst"); bm.to_mesh(me); bm.free()
for mt in old.materials: me.materials.append(mt)
D.data = me
if old.users == 0:
    n_ = old.name; bpy.data.meshes.remove(old); me.name = n_
sm = so.data; bpy.data.objects.remove(so)
if sm.users == 0: bpy.data.meshes.remove(sm)
out("RESTORE %s mesh from %s:%s faces %d -> %d" % (A.object, os.path.basename(A.src), src_name, nf0, len(D.data.polygons)))
if A.dry: out("DRY OK (nothing saved)"); os._exit(0)
blend = bpy.data.filepath; bak = blend + "1"
os.replace(blend, bak); bpy.ops.wm.save_as_mainfile(filepath=blend, check_existing=False)
if not os.path.exists(blend): fail("not written")
out("WROTE %s (previous -> %s)" % (os.path.basename(blend), os.path.basename(bak))); out("PASS"); os._exit(0)
