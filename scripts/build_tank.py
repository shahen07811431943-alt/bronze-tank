import bpy
import math
import os

OUT = os.environ.get("OUT_PATH", "output/tank_bronze.glb")
PNG = os.environ.get("PNG_PATH", "renders/tank_bronze.png")

# Start from an empty scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# Bronze material: metallic, warm copper-brown color, medium-low roughness
bronze = bpy.data.materials.new("Bronze")
bronze.use_nodes = True
bsdf = bronze.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.80, 0.50, 0.20, 1.0)
bsdf.inputs["Metallic"].default_value = 1.0
bsdf.inputs["Roughness"].default_value = 0.35

def assign(obj):
    obj.data.materials.append(bronze)
    return obj

def box(name, loc, half_size):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = half_size
    return assign(o)

def cylinder(name, loc, rot, radius, depth):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    return assign(o)

# Hull
box("Hull", (0, 0, 0.6), (2.0, 1.2, 0.4))
# Front slope (glacis) for a more tank-like silhouette
slope = box("Glacis", (1.6, 0, 0.9), (0.6, 1.1, 0.3))
slope.rotation_euler = (0, math.radians(-25), 0)

# Tracks on both sides
for side, y in (("L", -1.5), ("R", 1.5)):
    box(f"Track_{side}", (0, y, 0.35), (2.1, 0.3, 0.35))
    for i, x in enumerate([-1.6, -0.8, 0.0, 0.8, 1.6]):
        cylinder(f"Wheel_{side}_{i}", (x, y * 1.05, 0.35),
                 (math.radians(90), 0, 0), 0.22, 0.22)

# Turret and cupola
cylinder("Turret", (0, 0, 1.45), (0, 0, 0), 0.95, 0.6)
cylinder("Cupola", (-0.3, 0.3, 1.9), (0, 0, 0), 0.25, 0.2)

# Main gun barrel along +X, with a muzzle brake
cylinder("Barrel", (1.9, 0, 1.45), (0, math.radians(90), 0), 0.12, 2.6)
cylinder("Muzzle", (3.2, 0, 1.45), (0, math.radians(90), 0), 0.17, 0.25)

# Export as GLB so it can be opened in any 3D viewer
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB")
print(f"Exported: {OUT}")

# ---- Render a preview image ----
# Dark studio background
world = bpy.data.worlds.new("Studio")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.04, 0.05, 0.07, 1.0)
bg.inputs["Strength"].default_value = 1.0
bpy.context.scene.world = world

# Sun light
bpy.ops.object.light_add(type="SUN", location=(4, -4, 8))
sun = bpy.context.object
sun.data.energy = 4.0
sun.rotation_euler = (math.radians(45), 0, math.radians(45))

# Camera looking at the tank
bpy.ops.object.camera_add(location=(7.5, -7.5, 4.5),
                          rotation=(math.radians(68), 0, math.radians(45)))
cam = bpy.context.object
bpy.context.scene.camera = cam

# Cycles on CPU (works on headless runners without a GPU)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = "PNG"
os.makedirs(os.path.dirname(PNG) or ".", exist_ok=True)
scene.render.filepath = PNG
bpy.ops.render.render(write_still=True)
print(f"Rendered: {PNG}")
