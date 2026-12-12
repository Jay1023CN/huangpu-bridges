import bpy,sys
from pathlib import Path
s=bpy.context.scene;r=Path(sys.argv[sys.argv.index("--")+1]).resolve();r.mkdir(parents=True,exist_ok=True)
s.cycles.samples=36
s.cycles.adaptive_threshold=.042
s.render.resolution_percentage=100
s.render.image_settings.quality=98
for idx,key in [(1,'preview'),(2,'detail')]:
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(f'0{idx}'))
    s.render.filepath=str(r/f'{key}-raw.jpg')
    bpy.ops.render.render(write_still=True)
