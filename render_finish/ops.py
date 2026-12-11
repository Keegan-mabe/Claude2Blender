import os
import re

import bpy
from bpy.props import EnumProperty, IntProperty, StringProperty

from . import graph, presets
from .props import ENHANCE_KINDS, suspended

PASSES = ("use_pass_combined", "use_pass_z", "use_pass_normal", "use_pass_ambient_occlusion",
          "use_pass_glossy_direct", "use_pass_glossy_indirect", "use_pass_glossy_color",
          "use_pass_diffuse_color", "use_pass_cryptomatte_object", "use_pass_cryptomatte_material")


# ------------------------------------------------------------------ helpers

class image_format:
    """Temporarily change the scene's output format, then put it back."""
    KEYS = ("media_type", "file_format", "color_depth", "color_mode", "exr_codec", "quality",
            "compression")

    def __init__(self, scene, **kw):
        self.s = scene.render.image_settings
        self.kw = kw

    def __enter__(self):
        self.old = {k: getattr(self.s, k) for k in self.KEYS if hasattr(self.s, k)}
        for k, v in self.kw.items():
            try:
                setattr(self.s, k, v)
            except (TypeError, ValueError) as e:
                print(f"[Render Finish] format {k}={v}: {e}")
        return self.s

    def __exit__(self, *a):
        for k in self.KEYS:  # media_type first, it resets file_format
            if k in self.old:
                try:
                    setattr(self.s, k, self.old[k])
                except (TypeError, ValueError):
                    pass


class render_size:
    """Temporarily render at the capture's pixel size."""

    def __init__(self, scene, size):
        self.r = scene.render
        self.size = size

    def __enter__(self):
        self.old = (self.r.resolution_x, self.r.resolution_y, self.r.resolution_percentage,
                    self.r.use_border, self.r.use_crop_to_border)
        if self.size:
            self.r.resolution_x, self.r.resolution_y = self.size
            self.r.resolution_percentage = 100
        self.r.use_border = False

    def __exit__(self, *a):
        (self.r.resolution_x, self.r.resolution_y, self.r.resolution_percentage,
         self.r.use_border, self.r.use_crop_to_border) = self.old


def exr_size(path):
    """Pixel size from an OpenEXR header (Blender reports 0x0 until pixels load)."""
    import struct
    try:
        with open(path, "rb") as f:
            if f.read(4) != b"\x76\x2f\x31\x01":
                return None
            f.read(4)
            for _ in range(256):
                name = b"".join(iter(lambda: f.read(1), b"\0"))
                if not name:
                    return None
                b"".join(iter(lambda: f.read(1), b"\0"))
                size = struct.unpack("<i", f.read(4))[0]
                data = f.read(size)
                if name == b"dataWindow":
                    x0, y0, x1, y1 = struct.unpack("<4i", data)
                    return x1 - x0 + 1, y1 - y0 + 1
    except (OSError, struct.error):
        pass
    return None


def capture_size(scene):
    img = graph.capture_image(scene)
    if img and img.size[0]:
        return tuple(img.size)
    return exr_size(bpy.path.abspath(scene.render_finish.capture_path))


def _safe(name):
    return re.sub(r"[^\w\-]+", "_", name).strip("_") or "look"


def _render_collections(view_layer):
    """Collections whose objects actually render on this view layer."""
    out = set()

    def walk(lc, ok):
        ok = ok and not lc.exclude and not lc.collection.hide_render
        if ok:
            out.add(lc.collection)
        for ch in lc.children:
            walk(ch, ok)
    walk(view_layer.layer_collection, True)
    return out


def renders(ob, cols):
    return not ob.hide_render and any(c in cols for c in ob.users_collection)


def _emits(ob):
    for slot in ob.material_slots:
        m = slot.material
        if not (m and m.node_tree):
            continue
        for n in m.node_tree.nodes:
            if n.type == "EMISSION" and n.inputs["Strength"].default_value > 0:
                return True
            if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Strength"].default_value > 0 \
                    and any(c > 0 for c in n.inputs["Emission Color"].default_value[:3]):
                return True
    return False


def _base(name):
    return _safe(re.sub(r"\.\d{3}$", "", name))  # LED_Spill.004 -> LED_Spill


def auto_lightgroups(scene, view_layer):
    """One group per light (numbered copies share one), one per glowing mesh name, one for
    the world. Only things that render count. Returns the groups that have members."""
    cols = _render_collections(view_layer)
    live = set()
    for ob in scene.objects:
        if not renders(ob, cols):
            continue
        if ob.type == "LIGHT" or (ob.type == "MESH" and not ob.lightgroup and _emits(ob)):
            if not ob.lightgroup:
                ob.lightgroup = _base(ob.name)
            live.add(ob.lightgroup)
        elif ob.lightgroup:
            live.add(ob.lightgroup)
    if scene.world:
        if not scene.world.lightgroup:
            scene.world.lightgroup = "World"
        live.add(scene.world.lightgroup)
    have = {g.name for g in view_layer.lightgroups}
    for n in sorted(live - have):
        view_layer.lightgroups.add(name=n)
    return live


def prepare_capture(scene, view_layer):
    st = scene.render_finish
    scene.render.engine = "CYCLES"
    st.live_groups = ",".join(sorted(auto_lightgroups(scene, view_layer))) if st.auto_lightgroups else ""
    for p in PASSES:
        setattr(view_layer, p, True)
    view_layer.cycles.denoising_store_passes = True
    scene.render.use_compositing = False


def capture_path(scene):
    base = bpy.path.basename(bpy.data.filepath)[:-6] if bpy.data.filepath else "untitled"
    # unsaved files must not use bpy.app.tempdir: it is deleted when Blender quits
    folder = bpy.path.abspath("//finish/") if bpy.data.filepath else presets.user_dir("captures")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, f"{base}_{_safe(scene.name)}_f{scene.frame_current:04d}.exr")


def save_capture(scene):
    rr = bpy.data.images.get("Render Result")
    path = capture_path(scene)
    with image_format(scene, media_type="MULTI_LAYER_IMAGE", color_depth="32", exr_codec="ZIP"):
        rr.save_render(path, scene=scene)
    return path


def load_capture(scene, path):
    st = scene.render_finish
    for img in [i for i in bpy.data.images if i.get("rf_capture")
                and bpy.path.abspath(i.filepath) == bpy.path.abspath(path)]:
        img.reload()
    st.capture_path = path
    img = graph.capture_image(scene)
    if img is None:
        raise RuntimeError(f"Could not open {path}")
    tmp = bpy.data.node_groups.new("rf_tmp", "CompositorNodeTree")
    n = tmp.nodes.new("CompositorNodeImage")
    n.image = img
    names = [o.name for o in n.outputs if o.enabled]
    bpy.data.node_groups.remove(tmp)
    st.passes = ",".join(names)
    sz = exr_size(bpy.path.abspath(path))
    st.capture_res = f"{sz[0]}×{sz[1]}" if sz else ""
    live = set(filter(None, st.live_groups.split(",")))
    st.lightgroups = ",".join(nm[9:] for nm in names if nm.startswith("Combined_")
                              and (not live or nm[9:] in live))  # skip groups with nothing in them
    graph.ensure_look(scene)
    graph.sync_lightmix(scene)
    graph.rebuild(scene)
    return names


def finish_render(scene, filepath, fmt):
    """Render only the compositor (no path tracing) and save the result."""
    graph.get_tree(scene)
    with render_size(scene, capture_size(scene)):
        bpy.ops.render.render()
    rr = bpy.data.images["Render Result"]
    kw = {"PNG": dict(media_type="IMAGE", file_format="PNG", color_depth="16", color_mode="RGBA"),
          "JPEG": dict(media_type="IMAGE", file_format="JPEG", color_mode="RGB", quality=95),
          "TIFF": dict(media_type="IMAGE", file_format="TIFF", color_depth="16", color_mode="RGBA"),
          "EXR": dict(media_type="IMAGE", file_format="OPEN_EXR", color_depth="32", color_mode="RGBA")}[fmt]
    ext = {"PNG": ".png", "JPEG": ".jpg", "TIFF": ".tif", "EXR": ".exr"}[fmt]
    if not filepath.lower().endswith(ext):
        filepath += ext
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with image_format(scene, **kw):
        rr.save_render(filepath, scene=scene)
    return filepath


def take_snapshot(scene):
    st = scene.render_finish
    with suspended():
        st.compare = False
    graph.rebuild(scene)
    path = os.path.join(bpy.app.tempdir, f"rf_snapshot_{_safe(scene.name)}.exr")
    path = finish_render(scene, path, "EXR")
    snap = bpy.data.images.get(graph.SNAP)
    if snap is None:
        snap = bpy.data.images.load(path)
        snap.name = graph.SNAP
    else:
        snap.filepath = path
        snap.reload()
    snap.colorspace_settings.name = "Linear Rec.709"
    with suspended():
        st.compare = True
    graph.rebuild(scene)


def _needs_capture(op, scene):
    if graph.capture_image(scene) is None:
        op.report({"ERROR"}, "Capture a render first (or load a multilayer EXR)")
        return True
    return False


# ------------------------------------------------------------------ capture

_pending = {}


@bpy.app.handlers.persistent
def _on_render_done(scene, *_):
    if not _pending.pop("capture", None):
        return
    def later():
        sc = bpy.data.scenes.get(scene.name) or bpy.context.scene
        try:
            path = save_capture(sc)
            load_capture(sc, path)
            print(f"[Render Finish] captured {path}")
        except Exception as e:  # report but never crash the UI timer
            print(f"[Render Finish] capture failed: {e}")
        sc.render.use_compositing = True
        return None
    bpy.app.timers.register(later, first_interval=0.2)


@bpy.app.handlers.persistent
def _on_render_cancel(scene, *_):
    if _pending.pop("capture", None):
        scene.render.use_compositing = True


class RF_OT_capture(bpy.types.Operator):
    bl_idname = "render_finish.capture"
    bl_label = "Capture Render"
    bl_description = "Render the scene once with every pass Render Finish needs and keep it as a multilayer EXR"

    def execute(self, context):
        scene = context.scene
        st = scene.render_finish
        prepare_capture(scene, context.view_layer)
        st.capture_layer = context.view_layer.name
        old_pct = scene.render.resolution_percentage
        if st.capture_percentage < 100:
            scene.render.resolution_percentage = st.capture_percentage
        if context.window and not bpy.app.background:
            _pending["capture"] = True
            r = bpy.ops.render.render("INVOKE_DEFAULT", use_viewport=False)
            if "CANCELLED" in r:
                _pending.pop("capture", None)
                scene.render.use_compositing = True
            scene.render.resolution_percentage = old_pct
            return {"FINISHED"}
        bpy.ops.render.render()
        scene.render.resolution_percentage = old_pct
        path = save_capture(scene)
        load_capture(scene, path)
        scene.render.use_compositing = True
        self.report({"INFO"}, f"Captured {path}")
        return {"FINISHED"}


class RF_OT_load_capture(bpy.types.Operator):
    bl_idname = "render_finish.load_capture"
    bl_label = "Load EXR"
    bl_description = "Use an existing multilayer EXR as the capture"
    filepath: StringProperty(subtype="FILE_PATH")
    filter_glob: StringProperty(default="*.exr", options={"HIDDEN"})

    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        context.scene.render_finish.live_groups = ""  # an outside EXR: trust its passes
        try:
            names = load_capture(context.scene, self.filepath)
        except RuntimeError as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        self.report({"INFO"}, f"Loaded {len(names)} passes")
        return {"FINISHED"}


class RF_OT_auto_lightgroups(bpy.types.Operator):
    bl_idname = "render_finish.auto_lightgroups"
    bl_label = "Light Groups From Lights"
    bl_description = "Give each light (and the world) its own light group"

    def execute(self, context):
        auto_lightgroups(context.scene, context.view_layer)
        self.report({"INFO"}, f"{len(context.view_layer.lightgroups)} light groups")
        return {"FINISHED"}


class RF_OT_rebuild(bpy.types.Operator):
    bl_idname = "render_finish.rebuild"
    bl_label = "Rebuild"
    bl_description = "Rebuild the compositor tree from the current look"

    def execute(self, context):
        graph.rebuild(context.scene)
        return {"FINISHED"}


# ------------------------------------------------------------------ looks

class RF_OT_look_add(bpy.types.Operator):
    bl_idname = "render_finish.look_add"
    bl_label = "New Look"
    bl_description = "Save a new Look, starting from the current one"

    def execute(self, context):
        scene = context.scene
        st = scene.render_finish
        cur = graph.active_look(scene)
        if cur:
            graph.store_curve(scene, cur)
        with suspended():
            new = st.looks.add()
            new.name = f"Look {len(st.looks)}"
            if cur:
                presets.apply_dict_to_look(new, presets.look_to_dict(cur), keep_lights=False)
        graph.sync_lightmix(scene)
        st.active_look = len(st.looks) - 1
        return {"FINISHED"}


class RF_OT_look_remove(bpy.types.Operator):
    bl_idname = "render_finish.look_remove"
    bl_label = "Delete Look"

    def execute(self, context):
        st = context.scene.render_finish
        if len(st.looks) <= 1:
            self.report({"WARNING"}, "Keep at least one Look")
            return {"CANCELLED"}
        i = st.active_look
        st.looks.remove(i)
        st.last_look = -1
        st.active_look = max(0, i - 1)
        return {"FINISHED"}


class RF_OT_look_move(bpy.types.Operator):
    bl_idname = "render_finish.look_move"
    bl_label = "Move Look"
    direction: IntProperty(default=-1)

    def execute(self, context):
        st = context.scene.render_finish
        i, j = st.active_look, st.active_look + self.direction
        if 0 <= j < len(st.looks):
            st.looks.move(i, j)
            with suspended():
                st.active_look = j
                st.last_look = j
        return {"FINISHED"}


class RF_OT_snapshot(bpy.types.Operator):
    bl_idname = "render_finish.snapshot"
    bl_label = "Snapshot"
    bl_description = "Freeze the current finish so you can wipe-compare it against changes"

    def execute(self, context):
        if _needs_capture(self, context.scene):
            return {"CANCELLED"}
        take_snapshot(context.scene)
        return {"FINISHED"}


class RF_OT_export(bpy.types.Operator):
    bl_idname = "render_finish.export"
    bl_label = "Export Looks"
    bl_description = "Write each ticked Look into its own folder (compositor only, no re-render)"

    def execute(self, context):
        scene = context.scene
        st = scene.render_finish
        if _needs_capture(self, scene):
            return {"CANCELLED"}
        todo = [i for i, lk in enumerate(st.looks) if lk.export]
        if not todo:
            self.report({"WARNING"}, "Tick at least one Look to export")
            return {"CANCELLED"}
        keep, cmp_ = st.active_look, st.compare
        with suspended():
            st.compare = False
        root = bpy.path.abspath(st.export_dir)
        base = os.path.splitext(os.path.basename(bpy.path.abspath(st.capture_path)))[0]
        written = []
        wm = context.window_manager
        wm.progress_begin(0, len(todo))
        for n, i in enumerate(todo):
            st.active_look = i
            name = _safe(st.looks[i].name)
            written.append(finish_render(scene, os.path.join(root, name, f"{base}_{name}"),
                                         st.export_format))
            wm.progress_update(n + 1)
        wm.progress_end()
        with suspended():
            st.compare = cmp_
        st.active_look = keep
        graph.rebuild(scene)
        self.report({"INFO"}, f"Exported {len(written)} looks to {root}")
        return {"FINISHED"}


# ------------------------------------------------------------------ enhance

class RF_OT_enhance_add(bpy.types.Operator):
    bl_idname = "render_finish.enhance_add"
    bl_label = "Add Enhance Layer"
    kind: EnumProperty(items=[(k[0], k[1], k[2]) for k in ENHANCE_KINDS])

    def execute(self, context):
        s = graph.settings(context.scene)
        if s is None:
            return {"CANCELLED"}
        with suspended():
            layer = s.enhance.add()
            layer.kind = self.kind
            sel = [o.name for o in context.selected_objects]
            if sel:
                layer.target = "OBJECT"
                layer.names = ",".join(sel)
            s.enhance_index = len(s.enhance) - 1
        graph.rebuild(context.scene)
        return {"FINISHED"}


class RF_OT_enhance_remove(bpy.types.Operator):
    bl_idname = "render_finish.enhance_remove"
    bl_label = "Remove Enhance Layer"
    index: IntProperty()

    def execute(self, context):
        s = graph.settings(context.scene)
        if s and 0 <= self.index < len(s.enhance):
            s.enhance.remove(self.index)
            graph.rebuild(context.scene)
        return {"FINISHED"}


class RF_OT_enhance_pick(bpy.types.Operator):
    bl_idname = "render_finish.enhance_pick"
    bl_label = "Use Selection"
    bl_description = "Fill the mask with the selected objects, or the active object's materials"
    index: IntProperty()

    def execute(self, context):
        s = graph.settings(context.scene)
        layer = s.enhance[self.index]
        if layer.target == "MATERIAL":
            ob = context.active_object
            mats = [sl.material.name for sl in (ob.material_slots if ob else []) if sl.material]
            layer.names = ",".join(mats)
        else:
            if layer.target == "ALL":
                layer.target = "OBJECT"
            layer.names = ",".join(o.name for o in context.selected_objects)
        return {"FINISHED"}


# ------------------------------------------------------------------ presets

class RF_OT_preset_save(bpy.types.Operator):
    bl_idname = "render_finish.preset_save"
    bl_label = "Save Preset"
    bl_description = "Save the current Look as a preset you can use in any project"
    name: StringProperty(name="Name", default="My Finish")

    def invoke(self, context, event):
        lk = graph.active_look(context.scene)
        if lk:
            self.name = lk.name
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        lk = graph.active_look(context.scene)
        if lk is None:
            return {"CANCELLED"}
        graph.store_curve(context.scene, lk)
        presets.save_preset(self.name, lk)
        self.report({"INFO"}, f"Saved preset {self.name}")
        return {"FINISHED"}


class RF_OT_preset_load(bpy.types.Operator):
    bl_idname = "render_finish.preset_load"
    bl_label = "Apply Preset"
    bl_description = "Apply the chosen preset to the current Look (light groups are matched by name)"

    def execute(self, context):
        scene = context.scene
        st = scene.render_finish
        lk = graph.ensure_look(scene)
        try:
            data = presets.load_preset(st.preset)
        except (OSError, ValueError, KeyError) as e:
            self.report({"ERROR"}, f"Could not read preset: {e}")
            return {"CANCELLED"}
        presets.apply_dict_to_look(lk, data)
        st.last_look = -1
        graph.rebuild(scene)
        return {"FINISHED"}


class RF_OT_preset_delete(bpy.types.Operator):
    bl_idname = "render_finish.preset_delete"
    bl_label = "Delete Preset"

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(self, event)

    def execute(self, context):
        presets.delete_preset(context.scene.render_finish.preset)
        return {"FINISHED"}


class RF_OT_reset(bpy.types.Operator):
    bl_idname = "render_finish.reset_section"
    bl_label = "Reset"
    bl_description = "Reset these settings to their defaults"
    keys: StringProperty()

    def execute(self, context):
        s = graph.settings(context.scene)
        if s is None:
            return {"CANCELLED"}
        with suspended():
            for k in self.keys.split(","):
                s.property_unset(k)
            if "use_curves" in self.keys:
                lk = graph.active_look(context.scene)
                lk.curve_json = ""
        context.scene.render_finish.last_look = -1
        graph.rebuild(context.scene)
        return {"FINISHED"}


class RF_OT_open_viewer(bpy.types.Operator):
    bl_idname = "render_finish.open_viewer"
    bl_label = "Open Finish Viewer"
    bl_description = "Open a window with the live finish and the compositor"

    def execute(self, context):
        scene = context.scene
        graph.get_tree(scene)
        bpy.ops.wm.window_new()
        win = context.window_manager.windows[-1]
        area = win.screen.areas[0]
        area.type = "NODE_EDITOR"
        area.ui_type = "CompositorNodeTree"
        with context.temp_override(window=win, area=area, region=area.regions[-1]):
            bpy.ops.screen.area_split(direction="VERTICAL", factor=0.62)
        img_area = min(win.screen.areas, key=lambda a: a.x)
        img_area.type = "IMAGE_EDITOR"
        sp = img_area.spaces.active
        viewer = bpy.data.images.get("Viewer Node")
        if viewer:
            sp.image = viewer
        sp.show_region_ui = True
        for a in win.screen.areas:
            if a.type == "NODE_EDITOR":
                a.spaces.active.show_region_ui = True
        graph.set_values(scene)  # tags the tree, so the compositor runs and fills the Viewer

        def show(tries=[0]):
            v = bpy.data.images.get("Viewer Node")
            if v is None and tries[0] < 20:
                tries[0] += 1
                return 0.25
            for a in win.screen.areas:
                if a.type == "IMAGE_EDITOR" and v:
                    a.spaces.active.image = v
                    reg = next(r for r in a.regions if r.type == "WINDOW")
                    with bpy.context.temp_override(window=win, area=a, region=reg):
                        bpy.ops.image.view_all(fit_view=True)
            return None
        bpy.app.timers.register(show, first_interval=0.5)
        return {"FINISHED"}


CLASSES = (RF_OT_capture, RF_OT_load_capture, RF_OT_auto_lightgroups, RF_OT_rebuild,
           RF_OT_look_add, RF_OT_look_remove, RF_OT_look_move, RF_OT_snapshot, RF_OT_export,
           RF_OT_enhance_add, RF_OT_enhance_remove, RF_OT_enhance_pick, RF_OT_preset_save,
           RF_OT_preset_load, RF_OT_preset_delete, RF_OT_reset, RF_OT_open_viewer)


def register():
    for c in CLASSES:
        bpy.utils.register_class(c)
    bpy.app.handlers.render_complete.append(_on_render_done)
    bpy.app.handlers.render_cancel.append(_on_render_cancel)


def unregister():
    for h, f in ((bpy.app.handlers.render_complete, _on_render_done),
                 (bpy.app.handlers.render_cancel, _on_render_cancel)):
        if f in h:
            h.remove(f)
    for c in reversed(CLASSES):
        bpy.utils.unregister_class(c)
