import bpy,json
source = 'D:/gimp-mcp/Projects/SVG/SVGPeanuts/Drafts/Peanuts_v1/Peanuts_Black.svg'
before = set(bpy.data.objects)
bpy.ops.import_curve.svg(filepath=source)
objects = [o for o in bpy.data.objects if o not in before]
print(json.dumps([{'name':o.name,'type':o.type,'dimensions':list(o.dimensions),'splines':len(o.data.splines),'fill':o.data.fill_mode} for o in objects]))
