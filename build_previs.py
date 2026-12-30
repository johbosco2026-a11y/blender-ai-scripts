import bpy
import math
import os
import random
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
BLEND = os.path.join(ROOT, "previs.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.length_unit = "METERS"
scene.frame_start = 1
scene.frame_end = 240
scene.render.fps = 24
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100


def material(name, color, roughness=0.8):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


MAT_GROUND = material("M_Ground", (0.10, 0.16, 0.11, 1))
MAT_ROCK = material("M_Rock", (0.22, 0.24, 0.23, 1))
MAT_WALL = material("M_Wall", (0.13, 0.20, 0.15, 1))
MAT_TRUNK = material("M_Trunk", (0.23, 0.16, 0.11, 1))
MAT_HERO = material("M_Hero", (0.55, 0.28, 0.12, 1))
MAT_PARTNER = material("M_Partner", (0.18, 0.38, 0.48, 1))
MAT_SKIN = material("M_Skin", (0.72, 0.55, 0.42, 1))
MAT_CREATURE = material("M_Creature", (0.08, 0.18, 0.12, 1))
MAT_TONGUE = material("M_Tongue", (0.65, 0.20, 0.25, 1))


def assign(obj, mat):
    if obj.data and hasattr(obj.data, "materials"):
        obj.data.materials.append(mat)


bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
ground = bpy.context.object
ground.name = "Terrain"
assign(ground, MAT_GROUND)

for side in (-1, 1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(side * 24, 0, 4))
    wall = bpy.context.object
    wall.name = "Terrarium_Wall_%s" % ("L" if side < 0 else "R")
    wall.dimensions = (3, 120, 8)
    assign(wall, MAT_WALL)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

random.seed(42)
for i in range(28):
    x = random.uniform(-22, 22)
    y = random.uniform(-55, 55)
    if abs(x) < 7 and -20 < y < 10:
        x += 12 * (1 if x >= 0 else -1)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=(x, y, 0.5))
    rock = bpy.context.object
    rock.name = "Rock_%02d" % i
    rock.scale = (random.uniform(0.8, 2.6), random.uniform(0.8, 2.6), random.uniform(0.5, 1.8))
    assign(rock, MAT_ROCK)

for i in range(10):
    x = random.choice([-1, 1]) * random.uniform(12, 21)
    y = random.uniform(-50, 50)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=random.uniform(0.3, 0.7), depth=random.uniform(5, 11), location=(x, y, 3))
    trunk = bpy.context.object
    trunk.name = "Tree_Proxy_%02d" % i
    assign(trunk, MAT_TRUNK)


def limb(name, location, scale, mat, parent):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    obj.parent = parent
    assign(obj, mat)
    return obj


def humanoid(name, location, mat):
    root = bpy.data.objects.new(name, None)
    scene.collection.objects.link(root)
    root.location = location
    limb(name + "_Torso", (0, 0, 1.25), (0.7, 0.4, 1.0), mat, root)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.28, location=(0, 0, 1.95))
    head = bpy.context.object
    head.name = name + "_Head"
    head.parent = root
    assign(head, MAT_SKIN)
    limb(name + "_Leg_L", (-0.18, 0, 0.45), (0.22, 0.25, 0.9), mat, root)
    limb(name + "_Leg_R", (0.18, 0, 0.45), (0.22, 0.25, 0.9), mat, root)
    limb(name + "_Arm_L", (-0.48, 0, 1.3), (0.18, 0.2, 0.85), mat, root)
    limb(name + "_Arm_R", (0.48, 0, 1.3), (0.18, 0.2, 0.85), mat, root)
    return root


hero = humanoid("Hero", (0, 0, 0), MAT_HERO)
partner = humanoid("Partner", (3, -2, 0), MAT_PARTNER)

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -15, 2))
creature = bpy.context.object
creature.name = "Creature_Bounding_Box"
creature.dimensions = (12, 4, 5)
assign(creature, MAT_CREATURE)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.35, depth=13, location=(0, -8, 1.4))
tongue = bpy.context.object
tongue.name = "Creature_Tongue"
tongue.rotation_euler = (math.pi / 2, 0, 0)
assign(tongue, MAT_TONGUE)

sun_data = bpy.data.lights.new("Sun", type="SUN")
sun_data.energy = 2.0
sun = bpy.data.objects.new("Sun", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (0.5, 0.3, 0.4)

area_data = bpy.data.lights.new("Key_Area", type="AREA")
area_data.energy = 1800
area_data.size = 12
area = bpy.data.objects.new("Key_Area", area_data)
scene.collection.objects.link(area)
area.location = (0, 5, 14)
area.rotation_euler = (0, 0, 0)

cam_data = bpy.data.cameras.new("PreVis_Camera")
cam_data.lens = 35
cam_data.clip_start = 0.1
cam_data.clip_end = 500.0
cam = bpy.data.objects.new("PreVis_Camera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

keys = [
    (1, (0, 15, 12), (0.785, 0, 3.14159)),
    (120, (2, 2, 2.5), (0.1, 0, 1.57)),
    (240, (0, -5, 1.8), (-0.35, 0, 0)),
]
for frame, location, rotation in keys:
    scene.frame_set(frame)
    cam.location = location
    cam.rotation_euler = rotation
    cam.keyframe_insert(data_path="location", frame=frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=frame)

for action in bpy.data.actions:
    for fcurve in getattr(action, "fcurves", []):
        for point in fcurve.keyframe_points:
            point.interpolation = "BEZIER"

engines = {item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
    if candidate in engines:
        scene.render.engine = candidate
        break

if hasattr(scene, "eevee"):
    try:
        scene.eevee.taa_render_samples = 32
    except Exception:
        pass
if scene.render.engine == "CYCLES":
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True

scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = "//out/renders/motion_pass_"

scene.use_nodes = True
scene.compositing_node_group = bpy.data.node_groups.new("Post_Processing", "CompositorNodeTree")
nt = scene.compositing_node_group
rl = nt.nodes.new("CompositorNodeRLayers")
denoise = nt.nodes.new("CompositorNodeDenoise")
balance = nt.nodes.new("CompositorNodeColorBalance")
glare = nt.nodes.new("CompositorNodeGlare")
lens = nt.nodes.new("CompositorNodeLensdist")
nt.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
comp = nt.nodes.new("NodeGroupOutput")
try:
    glare.glare_type = "FOG_GLOW"
except Exception:
    pass
try:
    glare.mix = -0.95
except Exception:
    pass
try:
    lens.inputs["Distort"].default_value = 0.01
    lens.inputs["Dispersion"].default_value = 0.005
except Exception:
    pass
try:
    balance.lift = (0.01, 0.01, 0.02, 1)
    balance.gamma = (1.02, 1.0, 0.98, 1)
except Exception:
    pass
nodes = [rl, denoise, balance, glare, lens, comp]
for a, b in zip(nodes, nodes[1:]):
    nt.links.new(a.outputs[0], b.inputs[0])

os.makedirs(os.path.join(OUT, "anchors"), exist_ok=True)
scene.render.image_settings.file_format = "PNG"
for frame in (1, 120, 240):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(OUT, "anchors", "viewport_snap_frame_%03d.png" % frame)
    bpy.ops.render.render(write_still=True)

scene.render.image_settings.file_format = "PNG"
scene.render.filepath = "//out/renders/motion_pass_"
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)

tris = 0
for obj in scene.objects:
    if obj.type == "MESH":
        tris += sum(len(p.vertices) - 2 for p in obj.data.polygons)
print("PREVIS_BUILD_OK tris=%d objects=%d engine=%s blend=%s" % (tris, len(scene.objects), scene.render.engine, BLEND))
