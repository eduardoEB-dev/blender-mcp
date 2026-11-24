import re,json
t=open(r'D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Parts/Geometry.md').read()
blocks=re.findall(r'\[\[.*?\]\]',t,re.S)
json.dump([json.loads(b) for b in blocks],open('picks.json','w'))
print([len(json.loads(b)) for b in blocks])
