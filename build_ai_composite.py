import bpy
import os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
scene = bpy.context.scene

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


def add_anchor(name, filename, location, size, face_frame, visibility):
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
    for frame, alpha in visibility:
        mix.inputs[0].default_value = 1.0 - alpha
        mix.inputs[0].keyframe_insert(data_path="default_value", frame=frame)

    bpy.ops.mesh.primitive_plane_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = (size[0], size[1], 1)
    obj.data.materials.append(mat)
    scene.frame_set(face_frame)
    direction = scene.camera.location - Vector(location)
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    return obj


add_anchor("Anchor_Location", "image1_location.png", (0, -22, 4), (70, 40), 120,
           [(1, 1.0), (240, 1.0)])
add_anchor("Anchor_Hero", "image2_hero.png", (0, 0, 1.7), (5.5, 3.2), 120,
           [(1, 0.0), (35, 1.0), (125, 1.0), (165, 0.0)])
add_anchor("Anchor_Partner", "image3_partner.png", (3, -2, 1.7), (5.5, 3.2), 120,
           [(95, 0.0), (135, 1.0), (225, 1.0), (240, 0.8)])

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "previs_ai.blend"))
bpy.ops.render.render(animation=True)
print("AI_COMPOSITE_RENDER_OK")
