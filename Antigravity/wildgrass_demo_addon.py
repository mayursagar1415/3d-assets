bl_info = {
    "name": "WildGrass Demo",
    "author": "Antigravity Research Demo (inspired by @jakubivanco3d)",
    "version": (1, 0, 0),
    "blender": (5, 0, 0),
    "location": "View3D > Sidebar (N) > WildGrass",
    "description": "Procedural moss (Old Wall) and grass/flowers (Meadow) growth with V-key dial and 120-frame Grow Over Time.",
    "category": "Object",
}

import bpy
import math
from bpy.props import EnumProperty, FloatProperty


MODIFIER_NAME = "WildGrass_Growth"
ASSET_COLLECTION_NAME = "WildGrass_Assets"


def get_or_create_material(name, base_color, roughness=0.65):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
            bsdf.inputs["Roughness"].default_value = roughness
    return mat


def ensure_asset_collection():
    col = bpy.data.collections.get(ASSET_COLLECTION_NAME)
    if col is None:
        col = bpy.data.collections.new(ASSET_COLLECTION_NAME)
        bpy.context.scene.collection.children.link(col)
        col.hide_viewport = True
        col.hide_render = True

    def link_obj(obj):
        if obj.name not in col.objects:
            col.objects.link(obj)
        for c in list(obj.users_collection):
            if c != col:
                c.objects.unlink(obj)

    # 1. Moss tuft (for Old Wall)
    if "WG_Moss_Tuft" not in bpy.data.objects:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.045, location=(0, 0, 0))
        moss = bpy.context.active_object
        moss.name = "WG_Moss_Tuft"
        moss.scale = (1.2, 1.2, 0.55)
        bpy.ops.object.transform_apply(scale=True)
        moss.data.materials.append(get_or_create_material("WG_Moss_Mat", (0.11, 0.28, 0.08), 0.85))
        link_obj(moss)

    # 2. Grass blade (for Meadow)
    if "WG_Grass_Blade" not in bpy.data.objects:
        mesh = bpy.data.meshes.new("WG_Grass_Blade_Mesh")
        verts = [
            (-0.014, 0.0, 0.0), (0.014, 0.0, 0.0),
            (-0.010, 0.008, 0.08), (0.010, 0.008, 0.08),
            (-0.005, 0.022, 0.16), (0.005, 0.022, 0.16),
            (0.0, 0.040, 0.24),
        ]
        faces = [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 6)]
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        grass = bpy.data.objects.new("WG_Grass_Blade", mesh)
        grass.data.materials.append(get_or_create_material("WG_Grass_Mat", (0.15, 0.42, 0.10), 0.55))
        link_obj(grass)

    # 3. Daisy (for Meadow)
    if "WG_Daisy" not in bpy.data.objects:
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.004, depth=0.18, location=(0, 0, 0.09))
        daisy = bpy.context.active_object
        daisy.name = "WG_Daisy"
        daisy.data.materials.append(get_or_create_material("WG_Stem_Mat", (0.14, 0.36, 0.09), 0.6))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.026, location=(0, 0, 0.185))
        head = bpy.context.active_object
        head.scale = (1.0, 1.0, 0.35)
        head.data.materials.append(get_or_create_material("WG_Daisy_Mat", (0.95, 0.94, 0.88), 0.45))
        bpy.context.view_layer.objects.active = daisy
        head.select_set(True)
        daisy.select_set(True)
        bpy.ops.object.join()
        link_obj(daisy)

    # 4. Buttercup (for Meadow)
    if "WG_Buttercup" not in bpy.data.objects:
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0035, depth=0.16, location=(0, 0, 0.08))
        cup = bpy.context.active_object
        cup.name = "WG_Buttercup"
        cup.data.materials.append(get_or_create_material("WG_Stem_Mat", (0.14, 0.36, 0.09), 0.6))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.022, location=(0, 0, 0.165))
        bloom = bpy.context.active_object
        bloom.scale = (1.0, 1.0, 0.55)
        bloom.data.materials.append(get_or_create_material("WG_Buttercup_Mat", (0.98, 0.78, 0.06), 0.35))
        bpy.context.view_layer.objects.active = cup
        bloom.select_set(True)
        cup.select_set(True)
        bpy.ops.object.join()
        link_obj(cup)

    return col


def build_wildgrass_node_group(preset="OLD_WALL"):
    ng_name = f"WildGrass_{preset}_GN"
    if ng_name in bpy.data.node_groups:
        return bpy.data.node_groups[ng_name]

    ng = bpy.data.node_groups.new(ng_name, "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    growth_sock = ng.interface.new_socket(name="Growth", in_out="INPUT", socket_type="NodeSocketFloat")
    growth_sock.default_value = 0.75
    growth_sock.min_value = 0.0
    growth_sock.max_value = 1.0
    growth_sock.subtype = "FACTOR"

    density_sock = ng.interface.new_socket(name="Density", in_out="INPUT", socket_type="NodeSocketFloat")
    density_sock.default_value = 120.0 if preset == "OLD_WALL" else 85.0
    density_sock.min_value = 1.0
    density_sock.max_value = 1000.0

    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    nodes = ng.nodes
    links = ng.links

    in_node = nodes.new("NodeGroupInput")
    in_node.location = (-800, 0)
    out_node = nodes.new("NodeGroupOutput")
    out_node.location = (900, 0)

    # Distribute Points on Faces
    dist = nodes.new("GeometryNodeDistributePointsOnFaces")
    dist.location = (-400, -150)
    dist.distribute_method = "POISSON"
    dist.inputs["Distance Min"].default_value = 0.025 if preset == "OLD_WALL" else 0.04
    links.new(in_node.outputs["Geometry"], dist.inputs["Mesh"])
    links.new(in_node.outputs["Density"], dist.inputs["Density Max"])

    # Selection mask based on Growth + Normal/Crevice heuristic
    normal = nodes.new("GeometryNodeInputNormal")
    normal.location = (-800, -320)
    sep_xyz = nodes.new("ShaderNodeSeparateXYZ")
    sep_xyz.location = (-620, -320)
    links.new(normal.outputs["Normal"], sep_xyz.inputs["Vector"])

    rand_val = nodes.new("FunctionNodeRandomValue")
    rand_val.location = (-620, -480)
    rand_val.data_type = "FLOAT"

    # Combine Z-normal bias + random so corners/upward faces fill first
    add_bias = nodes.new("ShaderNodeMath")
    add_bias.operation = "MULTIPLY_ADD"
    add_bias.location = (-420, -380)
    add_bias.inputs[1].default_value = 0.35 if preset == "OLD_WALL" else 0.5
    links.new(sep_xyz.outputs["Z"], add_bias.inputs[0])
    links.new(rand_val.outputs["Value"], add_bias.inputs[2])

    # Growth Value node (version-proof across Blender 5.x+)
    growth_val = nodes.new("ShaderNodeValue")
    growth_val.name = "WG_Growth_Value"
    growth_val.label = "Growth"
    growth_val.location = (-620, -640)
    growth_val.outputs[0].default_value = 0.75

    # Growth threshold: point appears if Growth > (1.0 - biased_score)
    sub_one = nodes.new("ShaderNodeMath")
    sub_one.operation = "SUBTRACT"
    sub_one.location = (-420, -540)
    sub_one.inputs[0].default_value = 1.0
    links.new(growth_val.outputs[0], sub_one.inputs[1])

    greater = nodes.new("ShaderNodeMath")
    greater.operation = "GREATER_THAN"
    greater.location = (-220, -420)
    links.new(add_bias.outputs["Value"], greater.inputs[0])
    links.new(sub_one.outputs["Value"], greater.inputs[1])
    links.new(greater.outputs["Value"], dist.inputs["Selection"])

    # Instance selection
    ensure_asset_collection()
    if preset == "OLD_WALL":
        obj_info = nodes.new("GeometryNodeObjectInfo")
        obj_info.location = (-200, 80)
        obj_info.inputs["Object"].default_value = bpy.data.objects["WG_Moss_Tuft"]
        inst_geom = obj_info.outputs["Geometry"]
        pick_instance = False
    else:
        col_meadow = bpy.data.collections.get("WildGrass_Meadow_Col")
        if col_meadow is None:
            col_meadow = bpy.data.collections.new("WildGrass_Meadow_Col")
            bpy.context.scene.collection.children.link(col_meadow)
            col_meadow.hide_viewport = True
            col_meadow.hide_render = True
            for name in ("WG_Grass_Blade", "WG_Grass_Blade", "WG_Grass_Blade", "WG_Daisy", "WG_Buttercup"):
                obj = bpy.data.objects.get(name)
                if obj and obj.name not in col_meadow.objects:
                    col_meadow.objects.link(obj)
        col_info = nodes.new("GeometryNodeCollectionInfo")
        col_info.location = (-200, 80)
        col_info.inputs["Collection"].default_value = col_meadow
        col_info.inputs["Separate Children"].default_value = True
        col_info.inputs["Reset Children"].default_value = True
        inst_geom = col_info.outputs["Instances"]
        pick_instance = True

    # Align rotation to surface normal
    align_rot = nodes.new("FunctionNodeAlignEulerToVector")
    align_rot.location = (-120, -240)
    align_rot.axis = "Z"
    links.new(dist.outputs["Normal"], align_rot.inputs["Vector"])

    # Scale variation driven by Growth
    scale_rand = nodes.new("FunctionNodeRandomValue")
    scale_rand.location = (-120, -400)
    scale_rand.data_type = "FLOAT"
    scale_rand.inputs["Min"].default_value = 0.55
    scale_rand.inputs["Max"].default_value = 1.35

    scale_mul = nodes.new("ShaderNodeMath")
    scale_mul.operation = "MULTIPLY"
    scale_mul.location = (80, -350)
    links.new(scale_rand.outputs["Value"], scale_mul.inputs[0])
    links.new(growth_val.outputs[0], scale_mul.inputs[1])

    inst_on_pts = nodes.new("GeometryNodeInstanceOnPoints")
    inst_on_pts.location = (280, -100)
    links.new(dist.outputs["Points"], inst_on_pts.inputs["Points"])
    links.new(inst_geom, inst_on_pts.inputs["Instance"])
    inst_on_pts.inputs["Pick Instance"].default_value = pick_instance
    links.new(align_rot.outputs["Rotation"], inst_on_pts.inputs["Rotation"])
    links.new(scale_mul.outputs["Value"], inst_on_pts.inputs["Scale"])

    join_geo = nodes.new("GeometryNodeJoinGeometry")
    join_geo.location = (600, 0)
    links.new(in_node.outputs["Geometry"], join_geo.inputs["Geometry"])
    links.new(inst_on_pts.outputs["Instances"], join_geo.inputs["Geometry"])
    links.new(join_geo.outputs["Geometry"], out_node.inputs["Geometry"])

    return ng


def get_growth_value_node(mod):
    if mod and mod.node_group:
        return mod.node_group.nodes.get("WG_Growth_Value")
    return None


def set_growth_value(mod, val):
    node = get_growth_value_node(mod)
    if node:
        node.outputs[0].default_value = val


class WILDGRASS_OT_grow_on_selected(bpy.types.Operator):
    bl_idname = "object.wildgrass_grow_on_selected"
    bl_label = "Grow on Selected"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        preset = context.scene.wildgrass_preset
        objs = [o for o in context.selected_objects if o.type == "MESH"]
        if not objs and context.active_object and context.active_object.type == "MESH":
            objs = [context.active_object]
        if not objs:
            self.report({"WARNING"}, "Select at least one mesh object.")
            return {"CANCELLED"}

        ng = build_wildgrass_node_group(preset)
        for obj in objs:
            mod = obj.modifiers.get(MODIFIER_NAME)
            if mod is None:
                mod = obj.modifiers.new(name=MODIFIER_NAME, type="NODES")
            mod.node_group = ng
            set_growth_value(mod, context.scene.wildgrass_growth)
        self.report({"INFO"}, f"Applied WildGrass ({preset}) to {len(objs)} object(s).")
        return {"FINISHED"}


class WILDGRASS_OT_dial_modal(bpy.types.Operator):
    bl_idname = "view3d.wildgrass_dial"
    bl_label = "WildGrass Growth Dial (V)"
    bl_options = {"REGISTER", "UNDO"}

    _start_x = 0
    _start_growth = 0.0

    def invoke(self, context, event):
        obj = context.active_object
        if not obj or MODIFIER_NAME not in obj.modifiers:
            self.report({"WARNING"}, "Active object has no WildGrass modifier. Click 'Grow on Selected' first.")
            return {"CANCELLED"}
        self._start_x = event.mouse_x
        self._start_growth = context.scene.wildgrass_growth
        context.window_manager.modal_handler_add(self)
        context.area.header_text_set(f"WildGrass Dial: {int(self._start_growth * 100)}% (Move mouse / Scroll, LMB confirm, RMB cancel)")
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        obj = context.active_object
        mod = obj.modifiers.get(MODIFIER_NAME) if obj else None

        if event.type == "MOUSEMOVE":
            delta = (event.mouse_x - self._start_x) / 300.0
            val = max(0.0, min(1.0, self._start_growth + delta))
            context.scene.wildgrass_growth = val
            if mod:
                set_growth_value(mod, val)
                obj.update_tag()
            context.area.header_text_set(f"WildGrass Dial: {int(val * 100)}% (LMB confirm, RMB cancel)")
            return {"RUNNING_MODAL"}

        elif event.type in {"WHEELUPMOUSE", "WHEELDOWNMOUSE"}:
            step = 0.05 if event.type == "WHEELUPMOUSE" else -0.05
            val = max(0.0, min(1.0, context.scene.wildgrass_growth + step))
            context.scene.wildgrass_growth = val
            if mod:
                set_growth_value(mod, val)
                obj.update_tag()
            context.area.header_text_set(f"WildGrass Dial: {int(val * 100)}% (LMB confirm, RMB cancel)")
            return {"RUNNING_MODAL"}

        elif event.type in {"LEFTMOUSE", "RET", "SPACE"}:
            context.area.header_text_set(None)
            return {"FINISHED"}

        elif event.type in {"RIGHTMOUSE", "ESC"}:
            context.scene.wildgrass_growth = self._start_growth
            if mod:
                set_growth_value(mod, self._start_growth)
                obj.update_tag()
            context.area.header_text_set(None)
            return {"CANCELLED"}

        return {"RUNNING_MODAL"}


class WILDGRASS_OT_grow_over_time(bpy.types.Operator):
    bl_idname = "object.wildgrass_grow_over_time"
    bl_label = "Grow Over Time (120 Frames)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        obj = context.active_object
        if not obj or MODIFIER_NAME not in obj.modifiers:
            self.report({"WARNING"}, "Click 'Grow on Selected' first.")
            return {"CANCELLED"}
        mod = obj.modifiers[MODIFIER_NAME]
        node = get_growth_value_node(mod)
        if not node:
            return {"CANCELLED"}

        scene = context.scene
        scene.frame_start = 1
        scene.frame_end = 120
        node.outputs[0].default_value = 0.0
        node.outputs[0].keyframe_insert(data_path="default_value", frame=1)
        node.outputs[0].default_value = 1.0
        node.outputs[0].keyframe_insert(data_path="default_value", frame=120)
        self.report({"INFO"}, "Keyframed WildGrass Growth 0% -> 100% over frames 1-120.")
        return {"FINISHED"}


class WILDGRASS_PT_panel(bpy.types.Panel):
    bl_label = "WildGrass"
    bl_idname = "WILDGRASS_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "WildGrass"

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        box = layout.box()
        box.label(text="Preset", icon="OUTLINER_OB_GREASEPENCIL")
        box.prop(scene, "wildgrass_preset", expand=True)

        layout.operator("object.wildgrass_grow_on_selected", icon="SHADERFX")

        box2 = layout.box()
        box2.label(text="Growth Dial (Press V)", icon="MOD_TIME")
        box2.prop(scene, "wildgrass_growth", slider=True)
        box2.operator("view3d.wildgrass_dial", text="Activate V-Dial", icon="DRIVER")

        box3 = layout.box()
        box3.label(text="Motion", icon="RENDER_ANIMATION")
        box3.operator("object.wildgrass_grow_over_time", icon="KEYFRAME_HLT")


def on_growth_update(self, context):
    obj = context.active_object
    if obj and MODIFIER_NAME in obj.modifiers:
        mod = obj.modifiers[MODIFIER_NAME]
        set_growth_value(mod, context.scene.wildgrass_growth)
        obj.update_tag()


addon_keymaps = []


def register():
    bpy.utils.register_class(WILDGRASS_OT_grow_on_selected)
    bpy.utils.register_class(WILDGRASS_OT_dial_modal)
    bpy.utils.register_class(WILDGRASS_OT_grow_over_time)
    bpy.utils.register_class(WILDGRASS_PT_panel)

    bpy.types.Scene.wildgrass_preset = EnumProperty(
        name="Preset",
        items=[
            ("OLD_WALL", "Old Wall", "Moss that fills joints and corners first"),
            ("MEADOW", "Meadow", "Grass with daisies and buttercups"),
        ],
        default="OLD_WALL",
    )
    bpy.types.Scene.wildgrass_growth = FloatProperty(
        name="Growth",
        default=0.75,
        min=0.0,
        max=1.0,
        subtype="FACTOR",
        update=on_growth_update,
    )

    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name="3D View", space_type="VIEW_3D")
        kmi = km.keymap_items.new("view3d.wildgrass_dial", "V", "PRESS")
        addon_keymaps.append((km, kmi))


def unregister():
    for km, kmi in addon_keymaps:
        km.keymap_items.remove(kmi)
    addon_keymaps.clear()

    del bpy.types.Scene.wildgrass_growth
    del bpy.types.Scene.wildgrass_preset

    bpy.utils.unregister_class(WILDGRASS_PT_panel)
    bpy.utils.unregister_class(WILDGRASS_OT_grow_over_time)
    bpy.utils.unregister_class(WILDGRASS_OT_dial_modal)
    bpy.utils.unregister_class(WILDGRASS_OT_grow_on_selected)


if __name__ == "__main__":
    register()
