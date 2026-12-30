import bpy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scene = bpy.context.scene
draft = "--draft" in sys.argv

scene.render.resolution_x = 960 if draft else 1280
scene.render.resolution_y = 540 if draft else 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = os.path.join(ROOT, "out", "renders", "motion_pass_")
if hasattr(scene, "eevee"):
    try:
        scene.eevee.taa_render_samples = 8 if draft else 16
    except Exception:
        pass

bpy.ops.render.render(animation=True)
print("MOTION_PASS_RENDER_OK frames=%d-%d" % (scene.frame_start, scene.frame_end))
