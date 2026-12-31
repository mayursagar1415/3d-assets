import bpy
import sys
import os
import math

DEMO_DIR = r"c:\Users\Mayur\OneDrive\Desktop\Com\Antigravity"
sys.path.insert(0, DEMO_DIR)
import wildgrass_demo_addon as wg


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def create_ground_meadow():
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=32, y_subdivisions=32, size=8.0, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Meadow_Ground"

    # Subtle rolling hills
    for v in ground.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        v.co.z = 0.14 * math.sin(v.co.x * 0.9) * math.cos(v.co.y * 0.9) - 0.05 * math.exp(-r * 0.5)
    ground.data.update()
    bpy.ops.object.shade_smooth()

    soil_mat = wg.get_or_create_material("WG_Soil_Mat", (0.12, 0.09, 0.06), 0.92)
    ground.data.materials.append(soil_mat)

    # Apply Meadow preset
    bpy.context.scene.wildgrass_preset = "MEADOW"
    bpy.context.scene.wildgrass_growth = 1.0
    bpy.ops.object.select_all(action="DESELECT")
    ground.select_set(True)
    bpy.context.view_layer.objects.active = ground
    bpy.ops.object.wildgrass_grow_on_selected()
    return ground


def create_armour_statue():
    # Stylized knight helmet + shoulder pauldron plinth to demonstrate Old Wall moss
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.55, depth=0.35, location=(0, 0, 0.175))
    plinth = bpy.context.active_object
    plinth.name = "Knight_Armour_Bust"
    bpy.ops.object.modifier_add(type="BEVEL")
    plinth.modifiers["Bevel"].width = 0.03
    plinth.modifiers["Bevel"].segments = 2

    # Shoulder pauldrons
    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.34, location=(side * 0.42, 0, 0.52))
        pauldron = bpy.context.active_object
        pauldron.scale = (1.1, 0.85, 0.65)
        pauldron.rotation_euler = (0, side * 0.35, 0)
        bpy.context.view_layer.objects.active = plinth
        pauldron.select_set(True)
        plinth.select_set(True)
        bpy.ops.object.join()

    # Helmet dome + visor ridge
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.28, location=(0, 0, 0.92))
    helm = bpy.context.active_object
    helm.scale = (0.88, 1.02, 1.18)
    bpy.context.view_layer.objects.active = plinth
    helm.select_set(True)
    plinth.select_set(True)
    bpy.ops.object.join()

    bpy.ops.object.shade_smooth()

    armour_mat = bpy.data.materials.new("Aged_Steel_Mat")
    armour_mat.use_nodes = True
    bsdf = armour_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.28, 0.30, 0.33, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.85
        bsdf.inputs["Roughness"].default_value = 0.42
    plinth.data.materials.append(armour_mat)

    # Apply Old Wall preset + 120-frame Grow Over Time
    bpy.context.scene.wildgrass_preset = "OLD_WALL"
    bpy.context.scene.wildgrass_growth = 0.85
    bpy.ops.object.select_all(action="DESELECT")
    plinth.select_set(True)
    bpy.context.view_layer.objects.active = plinth
    bpy.ops.object.wildgrass_grow_on_selected()
    bpy.ops.object.wildgrass_grow_over_time()
    return plinth


def setup_lighting_and_camera():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100

    # World sky
    world = bpy.data.worlds.new("WildGrass_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.45, 0.62, 0.82, 1.0)
        bg.inputs["Strength"].default_value = 0.8

    # Sun light
    sun_data = bpy.data.lights.new("Key_Sun", type="SUN")
    sun_data.energy = 3.2
    sun_data.angle = math.radians(4.0)
    sun_obj = bpy.data.objects.new("Key_Sun", sun_data)
    sun_obj.rotation_euler = (math.radians(52), math.radians(15), math.radians(38))
    scene.collection.objects.link(sun_obj)

    # Rim light
    rim_data = bpy.data.lights.new("Rim_Area", type="AREA")
    rim_data.energy = 180.0
    rim_data.size = 2.0
    rim_obj = bpy.data.objects.new("Rim_Area", rim_data)
    rim_obj.location = (-2.2, 2.5, 2.4)
    rim_obj.rotation_euler = (math.radians(-55), 0, math.radians(-140))
    scene.collection.objects.link(rim_obj)

    # Camera
    cam_data = bpy.data.cameras.new("Demo_Camera")
    cam_data.lens = 42.0
    cam_obj = bpy.data.objects.new("Demo_Camera", cam_data)
    cam_obj.location = (2.1, -2.5, 1.45)
    # Point at armour bust center (0, 0, 0.65)
    direction = cam_obj.location.copy()
    direction.x = 0.0 - cam_obj.location.x
    direction.y = 0.0 - cam_obj.location.y
    direction.z = 0.65 - cam_obj.location.z
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj


def main():
    clear_scene()
    wg.register()
    setup_lighting_and_camera()
    create_ground_meadow()
    create_armour_statue()

    blend_path = os.path.join(DEMO_DIR, "WildGrass_Demo.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    # Render Frame 45 (~38% moss) and Frame 120 (100% moss + full meadow)
    scene = bpy.context.scene
    scene.frame_set(45)
    scene.render.filepath = os.path.join(DEMO_DIR, "preview_frame_045_moss_38pct.png")
    bpy.ops.render.render(write_still=True)

    scene.frame_set(120)
    scene.render.filepath = os.path.join(DEMO_DIR, "preview_frame_120_full_growth.png")
    bpy.ops.render.render(write_still=True)
    print("DONE: Saved WildGrass_Demo.blend and rendered 2 preview frames.")


if __name__ == "__main__":
    main()
