"""Lights and the approved dark studio (see lighting/)."""
import math

import bmesh
import bpy
from mathutils import Vector

from . import materials


def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


def light(coll, name, kind, location, target, power, size=1.0, size_y=None, color=(1, 1, 1), spot=None, blend=0.15):
    """kind AREA / SPOT / SUN / POINT. size: area width, spot or point soft radius, sun angle in degrees.
    Lamps are hidden from the camera but still show in reflections."""
    d = bpy.data.lights.new(name, kind)
    d.energy = power
    d.color = color
    if kind == "AREA":
        d.shape = "RECTANGLE"
        d.size = size
        d.size_y = size_y or size
    elif kind == "SPOT":
        d.spot_size = math.radians(spot or 45)
        d.spot_blend = blend
        d.shadow_soft_size = size
    elif kind == "SUN":
        d.angle = math.radians(size)
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    coll.objects.link(o)
    o.location = location
    o.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    return o


def world(name, rgb, strength):
    w = bpy.data.worlds.get(name) or bpy.data.worlds.new(name)
    w.use_nodes = True
    w.use_fake_user = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (*rgb, 1)
    bg.inputs[1].default_value = strength
    return w


def keep_off(lamps, surfaces, name="NoReflect"):
    """Light linking: these lamps stop lighting these surfaces, so their streaks do not show in the floor."""
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    for s in surfaces:
        if s.name not in c.objects:
            c.objects.link(s)
    for co in c.collection_objects:
        co.light_linking.link_state = "EXCLUDE"
    for lamp in lamps:
        lamp.light_linking.receiver_collection = c


def sweep(coll, name="Studio_Sweep", material=None, width=6.0, radius=1.0, front=2.5, back=0.85, rise=2.0):
    """Seamless floor-to-wall backdrop, floor at z=0."""
    profile = [(-front, 0.0), (back, 0.0)]
    for i in range(1, 25):
        a = math.radians(90 * i / 24)
        profile.append((back + radius * math.sin(a), radius * (1 - math.cos(a))))
    profile.append((back + radius, radius + rise))
    bm = bmesh.new()
    rows = [[bm.verts.new((x, y, z)) for y, z in profile] for x in (-width / 2, width / 2)]
    for i in range(len(profile) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(material or materials.principled("Studio_DarkSatin", (0.006, 0.006, 0.007), 0.5))
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o


# name: location, aim rotation (degrees), watts, width, height, colour  -- measured from the approved studio file
DARK_STUDIO = {
    "Key_Softbox": ((-0.612, -0.285, 1.199), (30, 0, -65), 220.0, 1.7, 1.7, (1.0, 0.955, 0.91)),
    "Rim_Strip_L": ((-0.546, 0.458, 0.262), (73.5, 0, -130), 45.0, 0.05, 0.9, (0.96, 0.98, 1.0)),
    "Rim_Strip_R": ((0.562, 0.439, 0.262), (73.5, 0, 128), 38.0, 0.05, 0.9, (0.96, 0.98, 1.0)),
    "Bounce_Warm": ((0.29, -0.797, 0.089), (86, 0, 20), 6.0, 1.0, 0.25, (1.0, 0.8, 0.62)),
}
DARK_STUDIO_EXPOSURE = -3.5
DARK_STUDIO_STILL_EXPOSURE = -3.85  # the user asked for a touch less brightness on studio stills


def dark_studio(floor=True, still=True, rim_on_floor=True):
    """The approved dark studio for a product about 18 cm long, standing at the origin on z=0.
    rim_on_floor=True gives the soft streak seen on the approved hero. Use False for wide shots, where the
    streaks give away the lamp positions. Returns (collection, lamps dict, sweep)."""
    coll = collection("ST_DarkStudio")
    lamps = {}
    for name, (loc, rot, watts, sx, sy, color) in DARK_STUDIO.items():
        o = light(coll, name, "AREA", loc, (0, 0, 0), watts, sx, sy, color)
        o.rotation_euler = tuple(math.radians(a) for a in rot)
        lamps[name] = o
    sw = None
    if floor:
        sw = sweep(coll)
        if not rim_on_floor:
            keep_off([lamps["Rim_Strip_L"], lamps["Rim_Strip_R"]], [sw])
    sc = bpy.context.scene
    sc.world = world("ST_DarkWorld", (0.0025, 0.0025, 0.003), 1.0)
    sc.view_settings.exposure = DARK_STUDIO_STILL_EXPOSURE if still else DARK_STUDIO_EXPOSURE
    return coll, lamps, sw
