import bpy
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scene = bpy.context.scene
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 240
scene.render.use_sequencer = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = os.path.join(ROOT, "out", "final", "master_")

ed = scene.sequence_editor_create()
for strip in list(ed.strips):
    ed.strips.remove(strip)

movie = os.path.join(ROOT, "out", "renders", "motion_pass.mp4")
audio = os.path.join(ROOT, "out", "audio", "dialogue_master.wav")
ed.strips.new_movie(name="Motion_Pass", filepath=movie, channel=1, frame_start=1)
ed.strips.new_sound(name="Dialogue_Master", filepath=audio, channel=2, frame_start=1)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "previs_final.blend"))
bpy.ops.render.render(animation=True)
print("VSE_RENDER_OK frames=%d-%d" % (scene.frame_start, scene.frame_end))
