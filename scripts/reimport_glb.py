"""Reimport each GLB with Blender and report mesh count, placement and bounds.

blender -b --python-exit-code 1 --python scripts/reimport_glb.py -- bridges/*/*.glb
"""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def inspect(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    scene = bpy.context.scene
    objects = [o for o in scene.objects if o.type == "MESH"]
    assert objects and all(o.data.polygons and o.data.materials for o in objects), path
    assert not any(o.type in {"CAMERA", "LIGHT"} for o in scene.objects), path
    triangles = 0
    mn, mx = [math.inf] * 3, [-math.inf] * 3
    for o in objects:
        o.data.calc_loop_triangles()
        triangles += len(o.data.loop_triangles)
        for v in o.bound_box:
            for i, c in enumerate(o.matrix_world @ Vector(v)):
                assert math.isfinite(c), (path, o.name)
                mn[i] = min(mn[i], c)
                mx[i] = max(mx[i], c)
    assert triangles > 1000 and all(a < b for a, b in zip(mn, mx)), path
    return {
        "objects": len(objects),
        "triangles_including_instances": triangles,
        "blender_xyz_bounds": [[round(v, 4) for v in q] for q in (mn, mx)],
    }


args = sys.argv[sys.argv.index("--") + 1:]
assert args, "Pass one or more GLB paths after --"
audit = {Path(p).stem: inspect(Path(p).resolve()) for p in args}
print("BRIDGE_AUDIT", json.dumps({"blender": bpy.app.version_string, "bridges": audit}))
