# Step 1 head: append candle V3 head parts (full candle scale, untouched source) into collection Src.
# RemixHead_precolor = head after cheek + ear-crease fixes, before eye/smile color cut (eyes + smile bead still on skin).
# Rerun-safe: replaces Src_* objects. V3 file is only read.
SRC = {"RemixHead_precolor": ("Src_Head", "white"), "EarL_s": ("Src_EarL", "black"),
       "EarR_s": ("Src_EarR", "black"), "Nose": ("Src_Nose", "black")}
for o in [o for o in bpy.data.objects if o.name.startswith("Src_")]:
    bpy.data.objects.remove(o, do_unlink=True)
with bpy.data.libraries.load(CANDLE_V3, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in SRC]
for o in dst.objects:
    new, col = SRC[o.name]
    o.name = new; o.data.name = new
    link(o, "Src", col)
    print(new, len(o.data.vertices), *bbox(o))
