"""Sidebar panels ("Finish" tab) for the 3D View, Image Editor and Compositor."""
import bpy

from . import graph

SPACES = ("VIEW_3D", "IMAGE_EDITOR", "NODE_EDITOR")


class RF_UL_looks(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_prop, index):
        row = layout.row(align=True)
        row.prop(item, "name", text="", emboss=False, icon="SHADING_RENDERED")
        row.prop(item, "export", text="", icon="EXPORT" if item.export else "BLANK1", emboss=False)


def _settings(context):
    return graph.settings(context.scene)


def _header_toggle(layout, s, prop):
    layout.prop(s, prop, text="")


def _reset(layout, keys):
    op = layout.operator("render_finish.reset_section", text="", icon="LOOP_BACK", emboss=False)
    op.keys = keys


# Panels are written once and registered for each space below.

class _Base:
    bl_region_type = "UI"
    bl_category = "Finish"

    @classmethod
    def poll(cls, context):
        if context.space_data.type == "NODE_EDITOR":
            return context.space_data.tree_type == "CompositorNodeTree"
        return True


class _Needs(_Base):
    bl_options = {"DEFAULT_CLOSED"}

    @classmethod
    def poll(cls, context):
        return super().poll(context) and _settings(context) is not None


def p_main(self, context):
    layout = self.layout
    scene = context.scene
    st = scene.render_finish
    col = layout.column(align=True)
    row = col.row(align=True)
    row.scale_y = 1.4
    row.operator("render_finish.capture", icon="RENDER_STILL")
    row.operator("render_finish.load_capture", text="", icon="FILE_FOLDER")
    row = col.row(align=True)
    row.prop(st, "capture_percentage", text="Size")
    row.prop(st, "auto_lightgroups", text="Light Groups", toggle=True)
    if st.capture_path:
        box = layout.box()
        r = box.row()
        r.label(text=bpy.path.basename(st.capture_path), icon="IMAGE_DATA")
        r.operator("render_finish.rebuild", text="", icon="FILE_REFRESH", emboss=False)
        groups = [g for g in st.lightgroups.split(",") if g]
        box.label(text=f"{st.capture_res or '?'}  ·  {len(groups)} light groups")
    layout.operator("render_finish.open_viewer", icon="WINDOW")


def p_looks(self, context):
    layout = self.layout
    st = context.scene.render_finish
    row = layout.row()
    row.template_list("RF_UL_looks", "", st, "looks", st, "active_look", rows=3)
    col = row.column(align=True)
    col.operator("render_finish.look_add", text="", icon="ADD")
    col.operator("render_finish.look_remove", text="", icon="REMOVE")
    col.separator()
    col.operator("render_finish.look_move", text="", icon="TRIA_UP").direction = -1
    col.operator("render_finish.look_move", text="", icon="TRIA_DOWN").direction = 1
    row = layout.row(align=True)
    row.operator("render_finish.snapshot", icon="CAMERA_DATA")
    row.prop(st, "compare", toggle=True, icon="SPLIT_HORIZONTAL")
    if st.compare:
        layout.prop(st, "compare_pos", slider=True)


def p_lightmix_header(self, context):
    _header_toggle(self.layout, _settings(context), "lightmix_enabled")


def p_lightmix(self, context):
    layout = self.layout
    s = _settings(context)
    layout.active = s.lightmix_enabled
    if not s.lightmix:
        layout.label(text="No light groups in the capture", icon="INFO")
        layout.operator("render_finish.auto_lightgroups")
        return
    for item in s.lightmix:
        box = layout.box()
        row = box.row(align=True)
        row.label(text=item.name, icon="LIGHT")
        row.prop(item, "solo", text="", icon="SOLO_ON" if item.solo else "SOLO_OFF", emboss=False)
        row.prop(item, "mute", text="", icon="HIDE_ON" if item.mute else "HIDE_OFF", emboss=False)
        row = box.row(align=True)
        row.prop(item, "strength", slider=True)
        row.prop(item, "tint", text="")


def p_enhance(self, context):
    layout = self.layout
    s = _settings(context)
    layout.operator_menu_enum("render_finish.enhance_add", "kind", icon="ADD")
    for i, layer in enumerate(s.enhance):
        box = layout.box()
        row = box.row(align=True)
        row.prop(layer, "enabled", text="")
        row.prop(layer, "kind", text="")
        row.operator("render_finish.enhance_remove", text="", icon="X", emboss=False).index = i
        col = box.column(align=True)
        col.active = layer.enabled
        col.prop(layer, "intensity", slider=True)
        row = col.row(align=True)
        row.prop(layer, "target", text="")
        if layer.target != "ALL":
            row.operator("render_finish.enhance_pick", text="", icon="EYEDROPPER").index = i
            col.prop(layer, "names", text="")
            row = col.row(align=True)
            row.prop(layer, "invert", toggle=True)
            row.prop(layer, "feather")
    if any(l.target != "ALL" for l in s.enhance):
        layout.label(text="Masks use the capture's Cryptomatte", icon="INFO")


def p_denoise(self, context):
    s = _settings(context)
    self.layout.prop(s, "denoise", expand=True)


def p_grade(self, context):
    layout = self.layout
    s = _settings(context)
    row = layout.row()
    row.label(text="Exposure & Balance")
    _reset(row, "exposure,warmth,tint,lift,gamma,gain,contrast,saturation,hue,highlights,shadows")
    col = layout.column(align=True)
    col.prop(s, "exposure", slider=True)
    col.prop(s, "warmth", slider=True)
    col.prop(s, "tint", slider=True)
    col = layout.column(align=True)
    col.prop(s, "contrast", slider=True)
    col.prop(s, "highlights", slider=True)
    col.prop(s, "shadows", slider=True)
    col = layout.column(align=True)
    col.prop(s, "saturation", slider=True)
    col.prop(s, "hue", slider=True)
    layout.label(text="Lift / Gamma / Gain")
    for k in ("lift", "gamma", "gain"):
        layout.row(align=True).prop(s, k, text=k.title())


def p_curves(self, context):
    layout = self.layout
    s = _settings(context)
    row = layout.row()
    row.prop(s, "use_curves")
    _reset(row, "use_curves")
    tree = bpy.data.node_groups.get(graph.TREE)
    node = tree.nodes.get("CURVES") if tree else None
    if s.use_curves and node:
        layout.template_curve_mapping(node, "mapping", type="COLOR", levels=False)


def p_lut(self, context):
    layout = self.layout
    s = _settings(context)
    layout.prop(s, "lut", text="")
    if s.lut == "CUSTOM":
        layout.prop(s, "lut_path", text="")
    if s.lut != "NONE":
        layout.prop(s, "lut_strength", slider=True)


def _fx(layout, s, flag, props):
    box = layout.box()
    box.prop(s, flag)
    if getattr(s, flag):
        col = box.column(align=True)
        for p in props:
            col.prop(s, p, slider=p not in {"prism_ray_pos", "dirt_path", "streaks_count", "grain_seed"})


def p_glow(self, context):
    s = _settings(context)
    layout = self.layout
    _fx(layout, s, "bloom_enabled", ("bloom_threshold", "bloom_strength", "bloom_size", "bloom_saturation"))
    _fx(layout, s, "streaks_enabled", ("streaks_threshold", "streaks_strength", "streaks_count",
                                       "streaks_angle", "streaks_fade"))
    _fx(layout, s, "prism_enabled", ("prism_threshold", "prism_strength", "prism_spread", "prism_blur",
                                     "prism_protect", "prism_radius", "prism_rays", "prism_ray_pos",
                                     "prism_ray_size"))


def p_lens(self, context):
    s = _settings(context)
    layout = self.layout
    _fx(layout, s, "lens_enabled", ("lens_distortion", "lens_dispersion"))
    _fx(layout, s, "dirt_enabled", ("dirt_strength", "dirt_threshold", "dirt_size", "dirt_path"))
    _fx(layout, s, "vignette_enabled", ("vignette_amount", "vignette_inner", "vignette_outer"))
    box = layout.box()
    box.prop(s, "grain_enabled")
    if s.grain_enabled:
        col = box.column(align=True)
        col.prop(s, "grain_amount", slider=True)
        col.prop(s, "grain_size", slider=True)
        row = col.row(align=True)
        row.prop(s, "grain_mono", toggle=True)
        row.prop(s, "grain_seed")


def p_dof(self, context):
    s = _settings(context)
    layout = self.layout
    layout.prop(s, "dof_enabled", text="Enable (experimental)")
    if not s.dof_enabled:
        return
    col = layout.column(align=True)
    col.prop(s, "dof_focus")
    row = col.row(align=True)
    row.operator("render_finish.dof_from_camera", text="From Camera", icon="CAMERA_DATA")
    col.prop(s, "dof_amount", slider=True)
    col.prop(s, "dof_max", slider=True)
    layout.prop(s, "dof_shape")
    if s.dof_shape == "CUSTOM":
        layout.prop(s, "dof_custom_path", text="")
    else:
        col = layout.column(align=True)
        col.prop(s, "dof_angle", slider=True)
        col.prop(s, "dof_roundness", slider=True)
    layout.label(text="Edges, glass and overlaps can halo", icon="INFO")


def p_output(self, context):
    layout = self.layout
    st = context.scene.render_finish
    layout.label(text="Presets")
    row = layout.row(align=True)
    row.prop(st, "preset", text="")
    row.operator("render_finish.preset_delete", text="", icon="TRASH")
    row = layout.row(align=True)
    row.operator("render_finish.preset_load", icon="IMPORT")
    row.operator("render_finish.preset_save", icon="ADD")
    layout.separator()
    layout.label(text="Export ticked Looks")
    layout.prop(st, "export_dir", text="")
    layout.prop(st, "export_format", text="")
    n = sum(1 for lk in st.looks if lk.export)
    row = layout.row()
    row.scale_y = 1.4
    row.operator("render_finish.export", text=f"Export {n} Look{'s' if n != 1 else ''}", icon="EXPORT")


class RF_OT_dof_from_camera(bpy.types.Operator):
    bl_idname = "render_finish.dof_from_camera"
    bl_label = "Focus From Camera"
    bl_description = "Copy the scene camera's focus distance"

    def execute(self, context):
        cam = context.scene.camera
        s = _settings(context)
        if cam and s:
            dof = cam.data.dof
            if dof.focus_object:
                d = (dof.focus_object.matrix_world.translation - cam.matrix_world.translation)
                fwd = cam.matrix_world.to_3x3() @ __import__("mathutils").Vector((0, 0, -1))
                s.dof_focus = max(d.dot(fwd), 0.01)
            else:
                s.dof_focus = dof.focus_distance
        return {"FINISHED"}


SECTIONS = [
    # (key, label, draw, header, parent, needs settings)
    ("MAIN", "Render Finish", p_main, None, None, False),
    ("LOOKS", "Looks", p_looks, None, "MAIN", True),
    ("LIGHTMIX", "LightMix", p_lightmix, p_lightmix_header, "MAIN", True),
    ("ENHANCE", "Enhance", p_enhance, None, "MAIN", True),
    ("DENOISE", "Denoise", p_denoise, None, "MAIN", True),
    ("GRADE", "Colour Grade", p_grade, None, "MAIN", True),
    ("CURVES", "Curves", p_curves, None, "MAIN", True),
    ("LUT", "Creative LUT", p_lut, None, "MAIN", True),
    ("GLOW", "Bloom, Glare & Prism", p_glow, None, "MAIN", True),
    ("LENS", "Lens Finishing", p_lens, None, "MAIN", True),
    ("DOF", "Depth of Field", p_dof, None, "MAIN", True),
    ("OUTPUT", "Presets & Export", p_output, None, "MAIN", True),
]

_classes = [RF_UL_looks, RF_OT_dof_from_camera]


def _make_panels():
    out = []
    for space in SPACES:
        for key, label, draw, header, parent, needs in SECTIONS:
            ns = {"bl_space_type": space, "bl_label": label,
                  "bl_idname": f"RF_PT_{space.lower()}_{key.lower()}", "draw": draw}
            if parent:
                ns["bl_parent_id"] = f"RF_PT_{space.lower()}_{parent.lower()}"
            if header:
                ns["draw_header"] = header
            if key == "LOOKS":
                ns["bl_options"] = set()
            out.append(type(ns["bl_idname"], (_Needs if needs else _Base, bpy.types.Panel), ns))
    return out


_panels = []


def register():
    for c in _classes:
        bpy.utils.register_class(c)
    _panels[:] = _make_panels()
    for p in _panels:
        bpy.utils.register_class(p)


def unregister():
    for p in reversed(_panels):
        bpy.utils.unregister_class(p)
    for c in reversed(_classes):
        bpy.utils.unregister_class(c)
