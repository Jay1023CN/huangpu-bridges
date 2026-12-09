"""Independently reopen the released BLEND and reimport its GLB."""
import bpy
import json
from pathlib import Path
import sys

args = sys.argv[sys.argv.index("--") + 1:]
root = Path(args[0]).resolve()
bridge = root / "bridges" / "nanpu"
bpy.ops.wm.open_mainfile(filepath=str(bridge / "nanpu.blend"))
sc = bpy.context.scene
images = [x.name for x in bpy.data.images if x.source in {"FILE","SEQUENCE","MOVIE","TILED"}]
fonts = [x.name for x in bpy.data.fonts if x.filepath not in {"", "<builtin>"}]
assert not images and not fonts and not bpy.data.libraries, (images,fonts)
cam_count = sum(o.type=="CAMERA" for o in sc.objects)
assert sc.camera and cam_count >= 2
paths = [c.name for c in sc.collection.children]
assert len(paths)==5
if "--preview" in args:
    sc.render.resolution_x = 920
    sc.render.resolution_y = 604
    sc.cycles.samples = 32
    sc.cycles.use_denoising = False
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 93
    sc.render.filepath = str(root / "media" / "nanpu-preview.jpg")
    bpy.ops.render.render(write_still=True)
mat_count = len(bpy.data.materials)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(bridge / "nanpu.glb"))
meshes = [o for o in bpy.context.scene.objects if o.type=="MESH"]
assert len(meshes)>20 and all(len(o.data.polygons)>0 and len(o.data.materials)>0 for o in meshes)
assert not any(o.type in {"LIGHT","CAMERA"} for o in bpy.context.scene.objects)
triangles=0
for obj in meshes:
    obj.data.calc_loop_triangles()
    triangles += len(obj.data.loop_triangles)
data = {"blender_version":bpy.app.version_string,"blend_reopened":True,"scene_collections":paths,
        "cameras":cam_count,"blend_materials":mat_count,"external_image_files":images,"external_fonts":fonts,
        "glb_reimported":True,"glb_mesh_objects":len(meshes),"glb_triangles":triangles}
(bridge / "verification.json").write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(json.dumps(data,indent=2,ensure_ascii=False))
