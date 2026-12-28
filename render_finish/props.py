"""Settings for Render Finish.

Every Look owns a full LookSettings block. Changing a "value" setting only pushes
numbers into the existing node tree; changing a "struct" setting rebuilds the tree
(cheap, a few milliseconds) because it adds or removes nodes.
"""
import bpy
from bpy.props import (BoolProperty, CollectionProperty, EnumProperty, FloatProperty,
                       FloatVectorProperty, IntProperty, PointerProperty, StringProperty)

_suspend = 0  # >0 while loading values in bulk, so updates don't fire one by one


class suspended:
    def __enter__(self):
        global _suspend
        _suspend += 1

    def __exit__(self, *a):
        global _suspend
        _suspend -= 1


def _value(self, context):
    if _suspend:
        return
    from . import graph
    graph.set_values(context.scene)


def _struct(self, context):
    if _suspend:
        return
    from . import graph
    graph.rebuild(context.scene)


def F(name, default, lo, hi, struct=False, **kw):
    kw.setdefault("soft_min", lo)
    kw.setdefault("soft_max", hi)
    return FloatProperty(name=name, default=default, update=_struct if struct else _value, **kw)


def B(name, default=False, struct=True, **kw):
    return BoolProperty(name=name, default=default, update=_struct if struct else _value, **kw)


def C(name, default=(1.0, 1.0, 1.0), subtype="COLOR", lo=0.0, hi=1.0, **kw):
    return FloatVectorProperty(name=name, default=default, size=3, subtype=subtype,
                               soft_min=lo, soft_max=hi, update=_value, **kw)


class RF_LightMixItem(bpy.types.PropertyGroup):
    name: StringProperty()
    strength: F("Strength", 1.0, 0.0, 5.0, min=0.0)
    tint: C("Tint")
    mute: B("Mute", struct=False)
    solo: B("Solo", struct=False)


ENHANCE_KINDS = [
    ("REFLECT", "Reflections", "Add or remove glossy reflection light", "MATSHADERBALL", 0),
    ("AO", "Ambient Occlusion", "Darken contact shadows and crevices", "SHADING_RENDERED", 1),
    ("LIGHTEN", "Exposure", "Brighten or darken in stops", "LIGHT_SUN", 2),
    ("SATURATE", "Saturation", "Boost or mute colour", "COLOR", 3),
]
ENHANCE_TARGETS = [
    ("ALL", "Whole Image", "Apply everywhere", "IMAGE_DATA", 0),
    ("OBJECT", "Objects", "Apply only to named objects (Cryptomatte)", "OBJECT_DATA", 1),
    ("MATERIAL", "Materials", "Apply only to named materials (Cryptomatte)", "MATERIAL", 2),
]


class RF_EnhanceLayer(bpy.types.PropertyGroup):
    enabled: B("Enabled", True, struct=False)
    kind: EnumProperty(name="Effect", items=ENHANCE_KINDS, update=_struct)
    target: EnumProperty(name="Target", items=ENHANCE_TARGETS, update=_struct)
    names: StringProperty(name="Names", description="Comma-separated object or material names",
                          update=_value)
    invert: B("Invert Mask", struct=False)
    feather: F("Feather", 0.0, 0.0, 20.0, min=0.0, subtype="PIXEL")
    intensity: F("Intensity", 0.5, -1.0, 2.0)


LUTS = [
    ("NONE", "None", ""),
    ("WARM_FILM", "Warm Film", "Gentle S-curve with warm highlights"),
    ("TEAL_ORANGE", "Teal & Orange", "Cool shadows, warm highlights, luma kept"),
    ("CLEAN", "Clean Commercial", "Crisp, slightly cool, light contrast"),
    ("BLEACH", "Bleach Bypass", "Desaturated, hard contrast"),
    ("MATTE", "Moody Matte", "Faded blacks, soft highlights, green-teal shadows"),
    ("CUSTOM", "Custom .cube", "Load your own 3D LUT"),
]
BOKEH = [
    ("CIRCLE", "Circle", ""), ("TRIANGLE", "Triangle", ""), ("SQUARE", "Square", ""),
    ("PENTAGON", "Pentagon", ""), ("HEXAGON", "Hexagon", ""), ("OCTAGON", "Octagon", ""),
    ("CUSTOM", "Custom Image", "Use your own aperture image"),
]
DENOISE = [("OFF", "Off", ""), ("FAST", "Fast", "Guides used as they are"),
           ("ACCURATE", "Accurate", "Guides denoised first (slower, cleaner)")]


class RF_LookSettings(bpy.types.PropertyGroup):
    # LightMix
    lightmix_enabled: B("LightMix", True, struct=False)
    lightmix: CollectionProperty(type=RF_LightMixItem)
    # Enhance
    enhance: CollectionProperty(type=RF_EnhanceLayer)
    enhance_index: IntProperty()
    # Denoise
    denoise: EnumProperty(name="Denoise", items=DENOISE, default="OFF", update=_struct)
    # Grade
    exposure: F("Exposure", 0.0, -3.0, 3.0)
    warmth: F("Warmth", 0.0, -1.0, 1.0, min=-1.0, max=1.0)
    tint: F("Tint", 0.0, -1.0, 1.0, min=-1.0, max=1.0)
    lift: C("Lift", (0.0, 0.0, 0.0), subtype="NONE", lo=-0.1, hi=0.1)
    gamma: C("Gamma", (1.0, 1.0, 1.0), subtype="NONE", lo=0.5, hi=2.0)
    gain: C("Gain", (1.0, 1.0, 1.0), subtype="NONE", lo=0.5, hi=2.0)
    contrast: F("Contrast", 1.0, 0.5, 2.0, min=0.0)
    saturation: F("Saturation", 1.0, 0.0, 2.0, min=0.0)
    hue: F("Hue Shift", 0.0, -0.5, 0.5, min=-0.5, max=0.5)
    highlights: F("Highlights", 1.0, 0.5, 1.5, min=0.0)
    shadows: F("Shadows", 1.0, 0.5, 1.5, min=0.0)
    use_curves: B("Curves", True)
    # LUT
    lut: EnumProperty(name="LUT", items=LUTS, default="NONE", update=_struct)
    lut_path: StringProperty(name="LUT File", subtype="FILE_PATH", update=_value)
    lut_strength: F("LUT Strength", 1.0, 0.0, 1.0, min=0.0, max=1.0, subtype="FACTOR")
    # Depth of field (experimental)
    dof_enabled: B("Depth of Field")
    dof_focus: F("Focus Distance", 2.0, 0.05, 50.0, min=0.001, subtype="DISTANCE")
    dof_amount: F("Blur Amount", 20.0, 0.0, 100.0, min=0.0)
    dof_max: F("Max Blur", 30.0, 1.0, 120.0, min=1.0, subtype="PIXEL")
    dof_shape: EnumProperty(name="Aperture", items=BOKEH, default="HEXAGON", update=_struct)
    dof_angle: F("Rotation", 0.0, -3.14159, 3.14159, subtype="ANGLE")
    dof_roundness: F("Roundness", 0.2, 0.0, 1.0, min=0.0, max=1.0)
    dof_custom_path: StringProperty(name="Aperture Image", subtype="FILE_PATH", update=_struct)
    # Bloom
    bloom_enabled: B("Bloom")
    bloom_threshold: F("Threshold", 1.0, 0.0, 5.0, min=0.0)
    bloom_strength: F("Strength", 0.3, 0.0, 1.0, min=0.0)
    bloom_size: F("Size", 0.5, 0.0, 1.0, min=0.0, max=1.0)
    bloom_saturation: F("Saturation", 1.0, 0.0, 1.0, min=0.0)
    # Streaks
    streaks_enabled: B("Glare Streaks")
    streaks_threshold: F("Threshold", 2.0, 0.0, 10.0, min=0.0)
    streaks_strength: F("Strength", 0.25, 0.0, 1.0, min=0.0)
    streaks_count: IntProperty(name="Streaks", default=4, min=1, max=16, update=_value)
    streaks_angle: F("Angle", 0.785398, 0.0, 3.14159, subtype="ANGLE")
    streaks_fade: F("Fade", 0.9, 0.75, 1.0, min=0.75, max=1.0)
    # Prism
    prism_enabled: B("Prism")
    prism_threshold: F("Threshold", 1.0, 0.0, 5.0, min=0.0)
    prism_spread: F("Spread", 0.03, 0.0, 0.2, min=0.0)
    prism_blur: F("Softness", 8.0, 0.0, 50.0, min=0.0, subtype="PIXEL")
    prism_strength: F("Strength", 0.5, 0.0, 2.0, min=0.0)
    prism_protect: F("Centre Protection", 0.6, 0.0, 1.0, min=0.0, max=1.0, subtype="FACTOR")
    prism_radius: F("Protected Radius", 0.35, 0.0, 1.0, min=0.0)
    prism_rays: F("Rays", 0.0, 0.0, 1.0, min=0.0)
    prism_ray_pos: FloatVectorProperty(name="Ray Source", size=2, default=(0.5, 0.5),
                                       soft_min=0.0, soft_max=1.0, update=_value)
    prism_ray_size: F("Ray Length", 0.3, 0.0, 1.0, min=0.0, max=1.0)
    # Lens
    lens_enabled: B("Lens Distortion")
    lens_distortion: F("Distortion", 0.0, -0.3, 0.3, min=-0.999, max=1.0)
    lens_dispersion: F("Dispersion", 0.02, 0.0, 0.2, min=0.0, max=1.0)
    # Dirt
    dirt_enabled: B("Lens Dirt")
    dirt_path: StringProperty(name="Dirt Texture", description="Blank uses the built-in texture",
                              subtype="FILE_PATH", update=_struct)
    dirt_strength: F("Strength", 1.0, 0.0, 4.0, min=0.0)
    dirt_threshold: F("Threshold", 0.5, 0.0, 5.0, min=0.0)
    dirt_size: F("Glow Size", 0.8, 0.0, 1.0, min=0.0, max=1.0)
    # Vignette
    vignette_enabled: B("Vignette")
    vignette_amount: F("Amount", 0.35, 0.0, 1.0, min=0.0, max=1.0, subtype="FACTOR")
    vignette_inner: F("Inner", 0.35, 0.0, 1.5, min=0.0)
    vignette_outer: F("Outer", 0.95, 0.0, 2.0, min=0.0)
    # Grain
    grain_enabled: B("Film Grain")
    grain_amount: F("Amount", 0.04, 0.0, 0.3, min=0.0)
    grain_size: F("Size", 1.0, 0.0, 4.0, min=0.0, subtype="PIXEL")
    grain_mono: B("Monochrome", True)
    grain_seed: IntProperty(name="Seed", default=0, update=_value)


def _switch_look(self, context):
    if _suspend:
        return
    from . import graph
    graph.switch_look(context.scene)


class RF_Look(bpy.types.PropertyGroup):
    name: StringProperty(name="Name", default="Look")
    export: BoolProperty(name="Export", default=True, description="Include in export")
    settings: PointerProperty(type=RF_LookSettings)
    curve_json: StringProperty()


EXPORT_FORMATS = [("PNG", "PNG 16-bit", ""), ("JPEG", "JPEG", ""), ("TIFF", "TIFF 16-bit", ""),
                  ("EXR", "OpenEXR (linear)", "")]


def _preset_items(self, context):
    from . import presets
    return presets.enum_items()


class RF_State(bpy.types.PropertyGroup):
    capture_path: StringProperty(name="Capture", subtype="FILE_PATH")
    looks: CollectionProperty(type=RF_Look)
    active_look: IntProperty(update=_switch_look)
    last_look: IntProperty(default=-1)
    compare: BoolProperty(name="Compare", description="Wipe between the snapshot and the live look",
                          update=_struct)
    compare_pos: FloatProperty(name="Wipe", default=0.5, min=0.0, max=1.0, subtype="FACTOR",
                               update=_value)
    export_dir: StringProperty(name="Folder", subtype="DIR_PATH", default="//finish_exports/")
    export_format: EnumProperty(name="Format", items=EXPORT_FORMATS)
    preset: EnumProperty(name="Preset", items=_preset_items)
    auto_lightgroups: BoolProperty(name="Auto Light Groups", default=True,
                                   description="Give every light its own light group before capture")
    capture_percentage: IntProperty(name="Resolution %", default=100, min=1, max=100, subtype="PERCENTAGE")
    # remembered pass layout of the capture
    lightgroups: StringProperty()  # comma-separated, as found in the EXR
    passes: StringProperty()       # comma-separated socket names of the capture image node
    capture_layer: StringProperty(default="ViewLayer")
    live_groups: StringProperty()  # groups with members at capture time
    capture_res: StringProperty()  # "1920×1080", shown in the panel


CLASSES = (RF_LightMixItem, RF_EnhanceLayer, RF_LookSettings, RF_Look, RF_State)


def register():
    for c in CLASSES:
        bpy.utils.register_class(c)
    bpy.types.Scene.render_finish = PointerProperty(type=RF_State)


def unregister():
    del bpy.types.Scene.render_finish
    for c in reversed(CLASSES):
        bpy.utils.unregister_class(c)
