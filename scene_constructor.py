# scene_constructor.py
#
# A Blender Python script that:
# 1. Sets up scene parameters (FPS, EEVEE, Bloom, etc.)
# 2. Creates a "Wall Plane" with a light pink material.
# 3. Creates a "Music Ball" (reflective blue) with Active Rigid Body physics.
# 4. Creates a "Guide Rail" (metallic) with Passive Rigid Body physics.
# 5. Adds and positions a Camera and Light.

import bpy


# --- Configuration ---
CONFIG = {
    # Scene settings
    "FPS": 60,
    "FRAME_END": 3900,
    "RENDER_ENGINE": 'BLENDER_EEVEE',
    "ENABLE_BLOOM": True,
    "BLOOM_INTENSITY": 0.05,
    "BLOOM_THRESHOLD": 0.8,
    "ENABLE_MOTION_BLUR": True,

    # Wall settings
    "WALL_SIZE": 30,
    "WALL_COLOR": (1.0, 0.7, 0.8, 1.0),
    "WALL_ROUGHNESS": 0.8,

    # Ball settings
    "BALL_RADIUS": 0.5,
    "BALL_LOCATION": (0, -5, 10),
    "BALL_COLOR": (0.1, 0.2, 1.0, 1.0),
    "BALL_METALLIC": 1.0,
    "BALL_ROUGHNESS": 0.1,
    "BALL_MASS": 1.0,
    "BALL_BOUNCINESS": 0.9,

    # Rail settings
    "RAIL_RADIUS": 1,
    "RAIL_LOCATION": (0, 0, 5),
    "RAIL_CONTROL_POINTS": [
        (-10.0, -5.0, 5.0, 1.0),
        (-5.0, 0.0, 2.0, 1.0),
        (0.0, 0.0, 1.0, 1.0),
        (5.0, 0.0, 2.0, 1.0),
        (10.0, 5.0, 5.0, 1.0),
    ],
    "RAIL_BEVEL_DEPTH": 0.2,
    "RAIL_BEVEL_RESOLUTION": 4,
    "RAIL_COLOR": (0.8, 0.8, 0.8, 1.0),
    "RAIL_METALLIC": 1.0,
    "RAIL_ROUGHNESS": 0.3,

    # Light and Camera settings
    "SUN_LOCATION": (5, -10, 15),
    "SUN_ENERGY": 3.0,
    "SUN_ROTATION": (0.7, 0.1, 0.5),
    "CAMERA_LOCATION": (0, -20, 8),
    "CAMERA_ROTATION": (1.3, 0, 0),
}


# --- 0. Scene Setup (Clear default objects) ---
print("Clearing the scene...")
try:
    # Ensure we are in Object Mode
    if bpy.context.active_object and bpy.context.active_object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    # Select all objects
    bpy.ops.object.select_all(action='SELECT')

    # Attempt to delete selected objects
    if bpy.context.selected_objects:
        bpy.ops.object.delete()
        print("Cleared existing objects.")
    else:
        print("Scene is already empty.")

except Exception as e:
    print(f"An error occurred while clearing the scene: {e}")

# Get the scene context
scene = bpy.context.scene

def create_material(name, color, metallic=0.0, roughness=0.5):
    """Creates a new material with the given parameters."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    return mat

# --- 1. Set Frame Rate and Render Settings ---
print("Setting scene properties...")
scene.render.fps = CONFIG["FPS"]
scene.frame_end = CONFIG["FRAME_END"]

# Set render engine to EEVEE
scene.render.engine = CONFIG["RENDER_ENGINE"]

# Enable EEVEE Bloom
scene.eevee.use_bloom = CONFIG["ENABLE_BLOOM"]
scene.eevee.bloom_intensity = CONFIG["BLOOM_INTENSITY"]
scene.eevee.bloom_threshold = CONFIG["BLOOM_THRESHOLD"]

# Enable Motion Blur
scene.render.use_motion_blur = CONFIG["ENABLE_MOTION_BLUR"]

# Add a default gravity to the scene for rigid bodies
scene.rigidbody_world.collection = scene.collection

# --- 2. Create the Wall Plane (Light Pink) ---
print("Creating Wall Plane...")
# Create a large plane
bpy.ops.mesh.primitive_plane_create(size=CONFIG["WALL_SIZE"], location=(0, 0, 0))
wall = bpy.context.active_object
wall.name = "Wall Plane"

# Create and assign wall material
mat_wall = create_material("LightPink_Mat", CONFIG["WALL_COLOR"], roughness=CONFIG["WALL_ROUGHNESS"])
wall.data.materials.append(mat_wall)

# --- 3. Create the Music Ball (Reflective Blue) ---
print("Creating Music Ball...")
# Create a UV Sphere
bpy.ops.mesh.primitive_uv_sphere_create(radius=CONFIG["BALL_RADIUS"], location=CONFIG["BALL_LOCATION"])
ball = bpy.context.active_object
ball.name = "Music Ball"
# Apply smooth shading
bpy.ops.object.shade_smooth()

# Create and assign ball material
mat_ball = create_material("ReflectiveBlue_Mat", CONFIG["BALL_COLOR"], metallic=CONFIG["BALL_METALLIC"], roughness=CONFIG["BALL_ROUGHNESS"])
ball.data.materials.append(mat_ball)

# Add Active Rigid Body physics
bpy.ops.rigidbody.object_add()
rb_ball = ball.rigid_body
rb_ball.type = 'ACTIVE'
rb_ball.mass = CONFIG["BALL_MASS"]
# Set high bounciness (Restitution)
rb_ball.restitution = CONFIG["BALL_BOUNCINESS"]

# --- 4. Create the Guide Rail (Metallic, Curved) ---
print("Creating Guide Rail...")
# Create a NURBS path to define the curve
bpy.ops.curve.primitive_nurbs_path_add(radius=CONFIG["RAIL_RADIUS"], location=CONFIG["RAIL_LOCATION"])
rail_curve = bpy.context.active_object
rail_curve.name = "Guide Rail Curve"

# Adjust the curve's points to make a slope
# (You can adjust these coordinates for a different shape)
for i, point in enumerate(CONFIG["RAIL_CONTROL_POINTS"]):
    rail_curve.data.splines[0].points[i].co = point

# Give the curve geometry (make it a "tube")
rail_curve.data.bevel_depth = CONFIG["RAIL_BEVEL_DEPTH"]
rail_curve.data.bevel_resolution = CONFIG["RAIL_BEVEL_RESOLUTION"]
rail_curve.data.fill_mode = 'FULL'

# Convert the curve to a mesh
bpy.ops.object.convert(target='MESH')
rail_mesh = bpy.context.active_object
rail_mesh.name = "Guide Rail"

# Create and assign rail material
mat_rail = create_material("MetallicRail_Mat", CONFIG["RAIL_COLOR"], metallic=CONFIG["RAIL_METALLIC"], roughness=CONFIG["RAIL_ROUGHNESS"])
rail_mesh.data.materials.append(mat_rail)

# Add Passive Rigid Body physics
bpy.ops.rigidbody.object_add()
rb_rail = rail_mesh.rigid_body
rb_rail.type = 'PASSIVE'
# Use 'MESH' collision shape for accurate physics on the curved rail
rb_rail.collision_shape = 'MESH'

# --- 5. Place Camera and Light ---
print("Placing Camera and Light...")
# Add a Sun light for general illumination
bpy.ops.object.light_add(type='SUN', location=CONFIG["SUN_LOCATION"])
sun = bpy.context.active_object
sun.data.energy = CONFIG["SUN_ENERGY"]
sun.rotation_euler = CONFIG["SUN_ROTATION"]

# Add a Camera
bpy.ops.object.camera_add(location=CONFIG["CAMERA_LOCATION"])
cam = bpy.context.active_object
cam.name = "Main Camera"

# Point the camera towards the center of the scene
# (Rotation in (X, Y, Z) radians)
cam.rotation_euler = CONFIG["CAMERA_ROTATION"]

# Set this camera as the active scene camera
scene.camera = cam

# --- Script Finished ---
# Deselect all objects
bpy.ops.object.select_all(action='DESELECT')
print("Scene construction complete.")
print(f"Frame rate set to: {scene.render.fps} FPS")
print(f"End frame set to: {scene.frame_end}")
print(f"Render engine set to: {scene.render.engine}")
print(f"EEVEE Bloom: {scene.eevee.use_bloom}")
print(f"Motion Blur: {scene.render.use_motion_blur}")
