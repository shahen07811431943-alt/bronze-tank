import bpy
import math
import os

OUT = os.environ.get("OUT_PATH", "output/tank_abrams_bronze.glb")
PNG = os.environ.get("PNG_PATH", "renders/tank_abrams_bronze.png")

# Start from an empty scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# Bronze material (kept as requested)
bronze = bpy.data.materials.new("Bronze")
bronze.use_nodes = True
bsdf = bronze.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.80, 0.50, 0.20, 1.0)
bsdf.inputs["Metallic"].default_value = 1.0
bsdf.inputs["Roughness"].default_value = 0.35

def assign(obj):
    obj.data.materials.append(bronze)
    return obj

def box(name, loc, half, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = half
    o.rotation_euler = rot
    return assign(o)

def cylinder(name, loc, rot, radius, depth):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    return assign(o)

R90 = math.radians(90)

# ---- Lower hull (long, low, wide) ----
box("Hull", (0, 0, 0.75), (3.0, 1.5, 0.35))
# Sloped front glacis
box("Glacis", (2.7, 0, 0.95), (1.0, 1.5, 0.25), (0, math.radians(28), 0))
# Rear engine deck
box("EngineDeck", (-2.6, 0, 1.25), (1.0, 1.5, 0.12))

# ---- Tracks (outside the hull) and road wheels ----
for side, y in (("L", -1.85), ("R", 1.85)):
    box(f"Track_{side}", (0, y, 0.45), (3.2, 0.3, 0.4))
    for i, x in enumerate([-2.4, -1.44, -0.48, 0.48, 1.44, 2.4]):
        cylinder(f"Road_{side}_{i}", (x, y * 1.18, 0.4), (R90, 0, 0), 0.35, 0.3)
    # Drive sprocket at rear, idler at front
    cylinder(f"Sprocket_{side}", (-3.0, y * 1.18, 0.5), (R90, 0, 0), 0.4, 0.3)
    cylinder(f"Idler_{side}", (3.0, y * 1.18, 0.5), (R90, 0, 0), 0.38, 0.3)
    # Side skirts above the tracks
    box(f"Skirt_{side}", (0, y * 0.9, 1.05), (2.9, 0.08, 0.22))

# ---- Turret (low, wide, angular) ----
box("Turret", (-0.3, 0, 1.75), (1.5, 1.15, 0.35))
# Sloped front of turret
box("TurretFront", (0.9, 0, 1.9), (0.5, 1.1, 0.25), (0, math.radians(20), 0))
# Bustle at the rear
box("Bustle", (-1.85, 0, 1.85), (0.4, 1.1, 0.3))
# Commander cupola
cylinder("Cupola", (-0.2, -0.5, 2.2), (0, 0, 0), 0.3, 0.25)
# Smoke grenade launcher blocks on each side
for side, y in (("L", -1.2), ("R", 1.2)):
    box(f"Smoke_{side}", (0.4, y, 2.0), (0.2, 0.1, 0.1))

# ---- Main gun (120mm style) along +X ----
box("Mantlet", (1.6, 0, 1.85), (0.35, 0.35, 0.25))
cylinder("Barrel", (3.0, 0, 1.85), (0, R90, 0), 0.09, 3.6)
cylinder("MuzzleBrake", (4.85, 0, 1.85), (0, R90, 0), 0.13, 0.4)

# ---- Export GLB ----
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB")
print(f"Exported: {OUT}")

# ---- Render preview ----
world = bpy.data.worlds.new("Studio")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.04, 0.05, 0.07, 1.0)
bg.inputs["Strength"].default_value = 1.0
bpy.context.scene.world = world

# Key light and fill light
bpy.ops.object.light_add(type="SUN", location=(6, -6, 10))
key = bpy.context.object
key.data.energy = 4.0
key.rotation_euler = (math.radians(50), 0, math.radians(35))

bpy.ops.object.light_add(type="SUN", location=(-6, 6, 4))
fill = bpy.context.object
fill.data.energy = 1.2
fill.rotation_euler = (math.radians(70), 0, math.radians(-130))

# Target empty at the tank center, camera tracks it from a side-front angle
bpy.ops.object.empty_add(location=(0.4, 0, 1.0))
target = bpy.context.object
target.name = "Target"

bpy.ops.object.camera_add(location=(10.5, -9.5, 4.2))
cam = bpy.context.object
con = cam.constraints.new(type="TRACK_TO")
con.target = target
con.track_axis = "TRACK_NEGATIVE_Z"
con.up_axis = "UP_Y"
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
