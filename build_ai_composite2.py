import bpy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
scene = bpy.context.scene
cam = scene.camera

for obj in scene.objects:
    if obj.type == "MESH":
        obj.hide_render = True

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 240
scene.render.use_sequencer = False
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = os.path.join(OUT, "final", "ai_")


def add_anchor(name, filename, visibility, motion):
    img = bpy.data.images.load(os.path.join(OUT, "anchors", filename))
    mat = bpy.data.materials.new(name + "_Mat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    emission = nt.nodes.new("ShaderNodeEmission")
    emission.inputs["Strength"].default_value = 1.0
    transparent = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    output = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], emission.inputs["Color"])
    nt.links.new(emission.outputs[0], mix.inputs[1])
    nt.links.new(transparent.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], output.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=12)
    obj = bpy.context.object
    obj.name = name
    obj.parent = cam
    obj.location = (0, 0, -10)
    obj.rotation_euler = (0, 0, 0)
    obj.data.materials.append(mat)

    for frame, alpha in visibility:
        mix.inputs[0].default_value = 1.0 - alpha
        mix.inputs[0].keyframe_insert(data_path="default_value", frame=frame)
    for frame, x, y, scale in motion:
        obj.location.x = x
        obj.location.y = y
        obj.scale = (scale, scale * 0.5833, 1)
        obj.keyframe_insert(data_path="location", frame=frame)
        obj.keyframe_insert(data_path="scale", frame=frame)
    return obj


add_anchor("Anchor_Location", "image1_location.png",
           [(1, 1.0), (240, 1.0)],
           [(1, 0.0, 0.3, 1.05), (120, 0.0, -0.1, 1.12), (240, 0.0, -0.5, 1.2)])
add_anchor("Anchor_Hero", "image2_hero.png",
           [(1, 0.0), (35, 1.0), (125, 1.0), (165, 0.0)],
           [(1, -0.6, 0.0, 0.6), (35, -0.2, 0.0, 0.8), (125, 0.0, 0.0, 0.9), (165, 0.3, 0.1, 1.0)])
add_anchor("Anchor_Partner", "image3_partner.png",
           [(95, 0.0), (135, 1.0), (225, 1.0), (240, 0.8)],
           [(95, 0.5, -0.2, 0.7), (135, 0.1, 0.0, 0.85), (240, 0.0, 0.2, 1.05)])

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "previs_ai.blend"))
if "--test" in sys.argv:
    scene.render.filepath = os.path.join(OUT, "final", "ai_test_")
    for frame in (1, 120, 240):
        scene.frame_set(frame)
        scene.render.filepath = os.path.join(OUT, "final", "ai_test_%04d.png" % frame)
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
print("AI_COMPOSITE_RENDER_OK")
