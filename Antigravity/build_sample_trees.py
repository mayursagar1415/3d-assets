import bpy
import os
import math
import random
from mathutils import Vector, Euler

DEMO_DIR = r"c:\Users\Mayur\OneDrive\Desktop\Com\Antigravity"


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, roughness=0.75):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (*color, 1.0)
            bsdf.inputs["Roughness"].default_value = roughness
    return mat


def create_leaf_sprig(name, col_inner, col_outer):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    verts = []
    faces = []
    # Build a 5-leaf angled sprig cluster
    for k in range(5):
        ang = (k / 5.0) * math.pi * 2.0
        tilt = 0.65 if k < 3 else 0.35
        e = Euler((tilt, 0.0, ang), "XYZ")
        base_idx = len(verts)
        pts = [
            Vector((0.0, 0.0, 0.0)),
            Vector((-0.07, 0.11, 0.02)),
            Vector((0.07, 0.11, 0.02)),
            Vector((0.0, 0.24, -0.01)),
        ]
        for p in pts:
            verts.append(e.to_matrix() @ p)
        faces.append((base_idx, base_idx + 1, base_idx + 3, base_idx + 2))
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(make_mat(name + "_Mat", col_outer, 0.55))
    return obj


def build_recursive_tree(name, location, bark_color, leaf_sprig, seed=42, trunk_len=1.8, trunk_rad=0.22):
    rng = random.Random(seed)
    curve_data = bpy.data.curves.new(name + "_Curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.resolution_u = 4
    curve_data.bevel_depth = 1.0
    curve_data.bevel_resolution = 3
    curve_data.use_fill_caps = True

    twig_tips = []

    def grow(origin, direction, length, radius, depth):
        spline = curve_data.splines.new("POLY")
        steps = 4
        spline.points.add(steps)
        cur = origin.copy()
        d = direction.normalized()
        for i in range(steps + 1):
            t = i / steps
            spline.points[i].co = (cur.x, cur.y, cur.z, 1.0)
            flare = 1.38 if (depth == 0 and i == 0) else 1.0
            spline.points[i].radius = radius * (1.0 - t * 0.42) * flare
            d.x += (rng.random() - 0.5) * 0.22
            d.y += (rng.random() - 0.5) * 0.22
            d.z += 0.08 * (1.0 - depth * 0.25)
            d.normalize()
            cur += d * (length / steps)

        if depth < 3:
            splits = 4 if depth == 0 else 2 + (1 if rng.random() > 0.45 else 0)
            for s in range(splits):
                attach_t = 0.55 + (s / splits) * 0.42
                idx = min(steps, int(attach_t * steps))
                p_co = spline.points[idx].co
                start_pt = Vector((p_co[0], p_co[1], p_co[2]))
                yaw = (s / splits) * math.pi * 2.0 + rng.random() * 0.7
                spread = 0.65 + rng.random() * 0.3
                child_dir = Vector((
                    d.x + math.cos(yaw) * spread,
                    d.y + math.sin(yaw) * spread,
                    max(0.25, d.z * 0.8 + 0.15),
                )).normalized()
                grow(start_pt, child_dir, length * (0.62 + rng.random() * 0.1), radius * 0.56, depth + 1)
        else:
            p_co = spline.points[steps].co
            twig_tips.append(Vector((p_co[0], p_co[1], p_co[2])))

    grow(Vector((0, 0, 0)), Vector((0.03, 0.02, 1.0)), trunk_len, trunk_rad, 0)

    tree_obj = bpy.data.objects.new(name, curve_data)
    tree_obj.location = location
    bpy.context.scene.collection.objects.link(tree_obj)
    tree_obj.data.materials.append(make_mat(name + "_Bark", bark_color, 0.88))

    # Instance leaf sprigs at outer twigs using a single merged mesh for fast clean export
    canopy_col = bpy.data.collections.get("Tree_Sprigs")
    if canopy_col is None:
        canopy_col = bpy.data.collections.new("Tree_Sprigs")
        bpy.context.scene.collection.children.link(canopy_col)
        canopy_col.hide_viewport = True
        canopy_col.hide_render = True
    if leaf_sprig.name not in canopy_col.objects:
        canopy_col.objects.link(leaf_sprig)

    # Create point cloud mesh for Geometry Nodes instancing
    pts_mesh = bpy.data.meshes.new(name + "_FoliagePts")
    pts = []
    for tip in twig_tips:
        for _ in range(7):
            pts.append(tip + Vector(((rng.random() - 0.5) * 0.72, (rng.random() - 0.5) * 0.72, (rng.random() - 0.5) * 0.55)))
    pts_mesh.from_pydata(pts, [], [])
    pts_mesh.update()
    pts_obj = bpy.data.objects.new(name + "_Canopy", pts_mesh)
    pts_obj.location = location
    bpy.context.scene.collection.objects.link(pts_obj)

    mod = pts_obj.modifiers.new("Leaf_Scatter", type="NODES")
    ng = bpy.data.node_groups.new(name + "_GN", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nodes, links = ng.nodes, ng.links
    in_n = nodes.new("NodeGroupInput")
    out_n = nodes.new("NodeGroupOutput")
    obj_info = nodes.new("GeometryNodeObjectInfo")
    obj_info.inputs["Object"].default_value = leaf_sprig
    rand_rot = nodes.new("FunctionNodeRandomValue")
    rand_rot.data_type = "FLOAT_VECTOR"
    rand_rot.inputs["Min"].default_value = (-0.8, -0.8, 0.0)
    rand_rot.inputs["Max"].default_value = (0.8, 0.8, 6.28)
    rand_scl = nodes.new("FunctionNodeRandomValue")
    rand_scl.data_type = "FLOAT"
    rand_scl.inputs["Min"].default_value = 0.85
    rand_scl.inputs["Max"].default_value = 1.45
    inst = nodes.new("GeometryNodeInstanceOnPoints")
    links.new(in_n.outputs["Geometry"], inst.inputs["Points"])
    links.new(obj_info.outputs["Geometry"], inst.inputs["Instance"])
    links.new(rand_rot.outputs["Value"], inst.inputs["Rotation"])
    links.new(rand_scl.outputs["Value"], inst.inputs["Scale"])
    links.new(inst.outputs["Instances"], out_n.inputs["Geometry"])
    mod.node_group = ng


def main():
    clear_scene()
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720

    # Ground plane
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=16, size=18.0, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Forest_Ground"
    ground.data.materials.append(make_mat("Ground_Mat", (0.12, 0.16, 0.09), 0.92))

    # World sky & Sun
    world = bpy.data.worlds.new("Sky")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.50, 0.68, 0.88, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    sun_data = bpy.data.lights.new("Sun", type="SUN")
    sun_data.energy = 3.5
    sun_obj = bpy.data.objects.new("Sun", sun_data)
    sun_obj.rotation_euler = (math.radians(48), math.radians(15), math.radians(35))
    scene.collection.objects.link(sun_obj)

    # 3 Distinct Sample Trees in Blender 5.3
    oak_sprig = create_leaf_sprig("Oak_Sprig", (0.08, 0.25, 0.05), (0.18, 0.48, 0.11))
    sakura_sprig = create_leaf_sprig("Sakura_Sprig", (0.75, 0.28, 0.48), (0.98, 0.68, 0.82))
    birch_sprig = create_leaf_sprig("Birch_Sprig", (0.65, 0.25, 0.04), (0.95, 0.68, 0.12))

    build_recursive_tree("Sample_English_Oak", (-3.4, 0, 0), (0.18, 0.13, 0.09), oak_sprig, seed=101, trunk_len=1.8, trunk_rad=0.26)
    build_recursive_tree("Sample_Sakura_Blossom", (0.0, 0, 0.4), (0.16, 0.10, 0.11), sakura_sprig, seed=202, trunk_len=1.65, trunk_rad=0.20)
    build_recursive_tree("Sample_Autumn_Birch", (3.4, 0, -0.2), (0.78, 0.76, 0.72), birch_sprig, seed=303, trunk_len=1.9, trunk_rad=0.17)

    # Camera framing all 3 trees
    cam_data = bpy.data.cameras.new("Tree_Camera")
    cam_data.lens = 35.0
    cam_obj = bpy.data.objects.new("Tree_Camera", cam_data)
    cam_obj.location = (0.0, -9.8, 3.6)
    direction = Vector((0.0, 0.0, 2.2)) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DEMO_DIR, "Sample_Trees_Demo.blend"))
    scene.render.filepath = os.path.join(DEMO_DIR, "sample_trees_preview.png")
    bpy.ops.render.render(write_still=True)
    print("DONE: Saved Sample_Trees_Demo.blend and rendered sample_trees_preview.png")


if __name__ == "__main__":
    main()
