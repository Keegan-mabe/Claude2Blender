"""The approved reference sets (see scene/sets/).

Every builder takes the product root (see studio/product.py) and returns a Shot with its collection, camera,
world, exposure and aspect. Sets are built away from the origin so they can live in one file.
Dimensions are for a product about 18 cm long; pass scale = length_in_metres / 0.18 for another size.

    shot = sets.windowsill(root)
    sets.activate(shot, all_shots)     # shows this set only, sets world, exposure, camera
"""
import math
from dataclasses import dataclass, field

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import camera, lights, materials, product


@dataclass
class Shot:
    name: str
    collection: object
    camera: object
    world: object
    exposure: float
    aspect: tuple
    copies: list = field(default_factory=list)
    bloom: float = 0.06
    centre: object = None

    def size(self, long_side):
        w, h = self.aspect
        return (long_side, long_side * h // w) if w >= h else (long_side * w // h, long_side)


def block(coll, name, centre, size, material):
    """Flat faces with a small round bevel. Hard cube edges render as cartoon lines and were rejected."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(0.004, min(size) * 0.3), segments=6, profile=0.5, affect="EDGES")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(35))
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.location = centre
    me.materials.append(material)
    return o


class _Builder:
    def __init__(self, name, origin, scale):
        self.coll = lights.collection("ST_" + name)
        self.o = Vector(origin)
        self.s = scale
        self.white = materials.matte()

    def at(self, x, y, z):
        return self.o + Vector((x, y, z)) * self.s

    def block(self, name, centre, size, material=None):
        return block(self.coll, f"{self.coll.name}_{name}", self.at(*centre), tuple(v * self.s for v in size), material or self.white)

    def light(self, name, kind, loc, aim, watts, size, size_y=None, **kw):
        # sun strength and angle do not change with scene scale; lamp power goes with the square of distance
        if kind == "SUN":
            return lights.light(self.coll, f"{self.coll.name}_{name}", kind, self.at(*loc), self.at(*aim), watts, size, **kw)
        return lights.light(self.coll, f"{self.coll.name}_{name}", kind, self.at(*loc), self.at(*aim), watts * self.s ** 2,
                            size * self.s, size_y * self.s if size_y else None, **kw)

    def camera(self, name, loc, aim, lens=55, fstop=8.0):
        return camera.new(f"{self.coll.name}_{name}", self.at(*loc), self.at(*aim), lens, fstop, self.coll)

    def unit(self, root, xyz, yaw_degrees):
        return product.duplicate(root, self.coll, Matrix.Translation(self.at(*xyz)) @ Matrix.Rotation(math.radians(yaw_degrees), 4, "Z") @ Matrix.Scale(root.scale.x, 4))


def _white_world(strength):
    return lights.world(f"ST_WhiteWorld_{int(strength * 100)}", (0.85, 0.86, 0.87), strength)


def plinth_pair(root, origin=(10, 0, 0), scale=1.0):
    """Two units on stepped white plinths, high angle, soft key from upper left. Both units keep the same facing logic."""
    b = _Builder("Plinth", origin, scale)
    b.block("Upper", (-0.515, 0.62, -0.15), (1.37, 1.32, 0.30))
    b.block("Lower", (0.675, -0.62, -0.18), (1.65, 1.16, 0.24))
    b.block("Floor", (0, 0, -0.50), (8, 8, 0.4))
    copies = [b.unit(root, (-0.09, 0.15, 0.0), -82), b.unit(root, (0.07, -0.21, -0.06), 98)]
    target = Vector((0.0, -0.03, -0.03))
    cam = b.camera("Cam", target + Vector((-0.30, -0.56, 0.60)) * 1.35, target)
    b.light("Key", "AREA", (-0.75, 0.05, 0.95), (0.0, -0.03, -0.03), 950, 0.35, 0.30)
    b.light("Top", "AREA", (-0.2, 0.4, 1.4), (0, 0, 0), 30, 1.4, 1.0)
    b.light("Fill", "AREA", (0.3, -1.4, 0.5), (0, 0, 0), 10, 1.5)
    b.light("Rim", "AREA", (0.5, 0.9, 0.35), (0, 0, 0), 40, 0.8, 0.3)
    return Shot("plinth_pair", b.coll, cam, _white_world(0.25), -4.3, (3, 4), copies)


def stairs_beam(root, origin=(20, 0, 0), scale=1.0):
    """White stairs, one hard diagonal beam, two units on different steps facing each other. Rated 'absolutely perfect'."""
    b = _Builder("Stairs", origin, scale)
    for i in range(-4, 6):
        top = -0.09 * i
        b.block(f"Step{i}", (0, -0.24 * i + 0.39, top - 0.6), (3.0, 0.54, 1.2))
    copies = [b.unit(root, (-0.13, 0.24, 0.0), -82), b.unit(root, (0.15, 0.0, -0.09), 98)]
    target = Vector((0.0, 0.12, -0.05))
    cam = b.camera("Cam", target + Vector((-0.36, -0.44, 0.56)) * 1.4, target + Vector((0.02, -0.02, 0)))
    b.light("Beam", "SPOT", (-1.6, 0.9, 1.5), (0.01, 0.13, -0.045), 3000, 0.04, spot=27, blend=0.3)
    b.light("Fill", "AREA", (0.6, -1.4, 1.4), (0, 0, 0), 45, 2.5)
    b.light("Sky", "AREA", (0, 0.3, 2.2), (0, 0, 0), 45, 3.0)
    return Shot("stairs_beam", b.coll, cam, _white_world(0.25), -3.4, (1, 1), copies)


def windowsill(root, origin=(30, 0, 0), scale=1.0, fstop=8.0):
    """Unit on a white sill, window-bar shadows across the wall. The user's favourite shot."""
    b = _Builder("Windowsill", origin, scale)
    sun = Vector((1.0, -0.55, 0.62)).normalized()
    b.block("Sill", (0, 0.05, -0.25), (1.6, 0.42, 0.5))
    b.block("Wall", (0, 0.30, 0.6), (2.4, 0.06, 1.8))
    b.block("Jamb", (0.42, -0.05, 0.6), (0.05, 0.6, 1.8)).visible_shadow = False
    b.block("Lower", (0, -0.55, -0.30), (1.6, 0.8, 0.5))
    b.block("Mullion", Vector((-0.10, 0.27, 0.55)) + sun * 0.9, (0.04, 0.04, 2.4))
    b.block("Transom", Vector((0.0, 0.27, 0.42)) + sun * 0.9, (0.04, 2.4, 0.04))
    copies = [b.unit(root, (-0.02, 0.0, 0.0), -90)]
    cam = b.camera("Cam", (-0.10, -0.78, 0.24), (-0.02, 0.0, 0.06), 55, fstop)
    b.light("Sun", "SUN", sun * 3, (0, 0, 0), 14.0, 0.5, color=(1.0, 0.97, 0.93))
    b.light("Room", "AREA", (-0.4, -1.6, 0.5), (0, 0, 0), 35, 2.5)
    return Shot("windowsill", b.coll, cam, _white_world(0.14), -2.3, (2, 3), copies)


def float_silhouette(root, origin=(40, 0, 0), scale=1.0, height=0.07):
    """Side profile floating against a graduated grey backdrop, lit mostly from behind. 135 mm on purpose (near-orthographic).
    `height` is the product's height in metres, used to centre it."""
    b = _Builder("Float", origin, scale)
    b.block("Backdrop", (0, 1.2, 0), (3.0, 0.02, 3.0), materials.gradient_backdrop()).visible_shadow = False
    m = (Matrix.Translation(b.o) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(math.radians(-90), 4, "Y")
         @ Matrix.Translation(Vector((0, 0, -height / 2))) @ Matrix.Scale(root.scale.x, 4))
    unit = product.duplicate(root, b.coll, m)
    bpy.context.view_layer.update()
    pts = camera.mesh_points(product.meshes(unit))
    if pts:
        mid_x = (min(p.x for p in pts) + max(p.x for p in pts)) / 2
        mid_z = (min(p.z for p in pts) + max(p.z for p in pts)) / 2
        unit.location -= Vector((mid_x - b.o.x, 0, mid_z - b.o.z))
    cam = b.camera("Cam", (0, -1.15, 0), (0, 0, 0), 135, 11.0)
    b.light("TopRim", "AREA", (0.0, 0.25, 0.45), (0, 0, 0), 105, 0.9, 0.12)
    b.light("BackRim", "AREA", (0.0, 0.45, -0.1), (0, 0, 0), 65, 0.12, 0.6)
    b.light("KnobKiss", "AREA", (-0.45, -0.25, 0.25), (-0.06, 0, 0), 3, 0.25)
    b.light("Key", "AREA", (-0.55, -0.75, 0.45), (0, 0, 0), 3, 0.7, 0.5)
    black = lights.world("ST_BlackWorld", (0, 0, 0), 0.0)
    return Shot("float_silhouette", b.coll, cam, black, -4.0, (3, 4), [unit], bloom=0.25)


def box_and_product(root, origin=(50, 0, 0), scale=1.0, box_objects=(), box_offset=(-0.10, 0.06, 0.0)):
    """White studio, package beside the product. Pass the package's objects (already at real size); they are copied."""
    b = _Builder("BoxPair", origin, scale)
    b.block("Floor", (0, 0, -0.2), (8, 8, 0.4))
    b.block("Back", (0, 1.1, 0.8), (8, 0.4, 2.0))
    for o in box_objects:
        c = o.copy()
        b.coll.objects.link(c)
        c.parent = None
        c.location = b.at(*box_offset)
    copies = [b.unit(root, (0.105, -0.075, 0.0), -24)]
    target = Vector((0.005, 0.0, 0.03))
    cam = b.camera("Cam", target + Vector((0.261, -0.832, 0.373)), target + Vector((0.05, -0.04, -0.01)))
    b.light("Key", "AREA", (-0.9, -0.7, 0.9), target, 300, 1.1, 0.8)
    b.light("Top", "AREA", (0.0, 0.1, 1.6), (0, 0, 0), 180, 2.5, 1.8)
    b.light("Fill", "AREA", (1.1, -1.0, 0.5), target, 22, 1.5)
    return Shot("box_and_product", b.coll, cam, _white_world(0.25), -3.4, (16, 9), copies)


ALL = {"plinth_pair": plinth_pair, "stairs_beam": stairs_beam, "windowsill": windowsill,
       "float_silhouette": float_silhouette, "box_and_product": box_and_product}


def activate(shot, others=(), hide=()):
    """Show only this set. `hide` lists other objects or collections to keep out (the original product, a studio)."""
    for s in others:
        s.collection.hide_render = s is not shot
    shot.collection.hide_render = False
    for item in hide:
        item.hide_render = True
    sc = bpy.context.scene
    sc.camera = shot.camera
    sc.world = shot.world
    sc.view_settings.exposure = shot.exposure
    sc.render.film_transparent = False
