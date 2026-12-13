"""Export the authored ship only; no geographic meshes or reference photos."""
import bpy,sys
from pathlib import Path
d=Path(__file__).parent
out=Path(sys.argv[-1]).resolve();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
builder = {**globals(), 'SHIP_SCALE': 1.0, 'SHIP_ORIGIN': (0.0, 0.0, 0.0)}
exec(compile((d/'freighter.py').read_text(), str(d/'freighter.py'), 'exec'), builder)
sc=bpy.context.scene;sc.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type!='VIEW_3D':continue
  a=area.spaces.active;a.clip_end=10000;a.shading.color_type='MATERIAL'
  a.region_3d.view_distance=136;a.region_3d.view_location=(0,0,4)
  from mathutils import Vector
  a.region_3d.view_rotation=Vector((1,-1,.53)).to_track_quat('Z','Y')
  a.region_3d.view_perspective='ORTHO'
assert len(bpy.data.images)==0 and len(bpy.data.libraries)==0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'freighter.blend'),compress=True)
# GLB uses the baseline color (Blender nodes preserve paint wear in the editable file).
for m in bpy.data.materials:
 if not m.use_nodes:continue
 nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
 for input in ('Base Color','Normal'):
  for l in list(b.inputs[input].links):nt.links.remove(l)
 b.inputs['Base Color'].default_value=m.diffuse_color
bpy.ops.export_scene.gltf(filepath=str(out/'freighter.glb'),export_format='GLB',export_apply=True,export_cameras=False,export_lights=False,export_animations=False)
