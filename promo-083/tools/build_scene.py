"""Hero scene for the Claude2Blender 0.8.3 Render Finish promo.

A sculptural desktop speaker ("the Halo") on a honed stone plinth, in a dusk
palette: deep aubergine sweep, champagne-amber anodised aluminium, bright
machined knob, smoked glass halo with an amber LED ring, lavender rim light.

python3 build_scene.py -- out.blend [res_x res_y samples]
"""
import math
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/root/promo/scene/hero.blend"
RX = int(argv[1]) if len(argv) > 1 else 1080
RY = int(argv[2]) if len(argv) > 2 else 1350
SPP = int(argv[3]) if len(argv) > 3 else 256

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = "Halo"


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


# Palette ---------------------------------------------------------------
AUBERGINE = srgb("#3f2547")
AUBERGINE_DEEP = srgb("#2a1530")
CHAMPAGNE = srgb("#6e4f75")
AMBER = srgb("#ffb25c")
LAVENDER = srgb("#b8a6d9")
STONE = srgb("#6f6072")
POLYMER = srgb("#1e1720")


# Node helpers ------------------------------------------------------------
class M:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.nt = self.m.node_tree
        self.nt.nodes.clear()
        self.out = self.nt.nodes.new("ShaderNodeOutputMaterial")
        self.x = -200

    def n(self, kind, **kw):
        node = self.nt.nodes.new(kind)
        node.location = (self.x, 0)
        self.x -= 180
        for k, v in kw.items():
            if k.startswith("in_"):
                key = k[3:].replace("_", " ")
                node.inputs[key].default_value = v
            else:
                setattr(node, k, v)
        return node

    def l(self, a, b):
        self.nt.links.new(a, b)

    def math(self, op, a, b=None, clamp=False):
        node = self.n("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, bpy.types.NodeSocket):
                self.l(v, node.inputs[i])
            else:
                node.inputs[i].default_value = v
        return node.outputs[0]

    def bsdf(self, **kw):
        b = self.n("ShaderNodeBsdfPrincipled", **kw)
        self.l(b.outputs[0], self.out.inputs[0])
        return b

    def cyl(self):
        """(angle, z, r) from object coordinates."""
        tc = self.n("ShaderNodeTexCoord")
        sep = self.n("ShaderNodeSeparateXYZ")
        self.l(tc.outputs["Object"], sep.inputs[0])
        ang = self.math("ARCTAN2", sep.outputs[1], sep.outputs[0])
        r = self.n("ShaderNodeVectorMath", operation="LENGTH")
        comb = self.n("ShaderNodeCombineXYZ")
        self.l(sep.outputs[0], comb.inputs[0])
        self.l(sep.outputs[1], comb.inputs[1])
        self.l(comb.outputs[0], r.inputs[0])
        return ang, sep.outputs[2], r.outputs["Value"], tc

    def noise(self, vec, scale, detail=4, rough=0.55):
        nz = self.n("ShaderNodeTexNoise", in_Scale=scale, in_Detail=detail, in_Roughness=rough)
        if vec is not None:
            self.l(vec, nz.inputs["Vector"])
        return nz.outputs["Fac"]

    def ramp(self, fac, a, b, pa=0.0, pb=1.0):
        r = self.n("ShaderNodeMapRange", in_From_Min=pa, in_From_Max=pb, in_To_Min=a, in_To_Max=b)
        self.l(fac, r.inputs[0])
        return r.outputs[0]

    def tangent_z(self):
        t = self.n("ShaderNodeTangent", direction_type="RADIAL", axis="Z")
        return t.outputs[0]


def smudge(mm, tc, base, amount, scale=3.0):
    """Roughness with faint fingerprints / handling marks."""
    n1 = mm.noise(tc.outputs["Object"], scale, 6, 0.6)
    n2 = mm.noise(tc.outputs["Object"], 90, 2, 0.5)
    a = mm.ramp(n1, 0.0, amount, 0.45, 0.75)
    b = mm.ramp(n2, -amount * 0.25, amount * 0.25)
    return mm.math("ADD", mm.math("ADD", a, b), base)


# Materials ---------------------------------------------------------------
def mat_body():
    mm = M("Anodised Champagne")
    ang, z, r, tc = mm.cyl()
    b = mm.bsdf(in_Metallic=1.0, in_Anisotropic=0.65, in_Base_Color=CHAMPAGNE)
    mm.l(mm.tangent_z(), b.inputs["Tangent"])
    # fine lathe turning: rings along z
    w = mm.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", in_Scale=260.0,
             in_Distortion=0.6, in_Detail=2.0)
    mm.l(tc.outputs["Object"], w.inputs["Vector"])
    bump = mm.n("ShaderNodeBump", in_Strength=0.035, in_Distance=0.002)
    mm.l(w.outputs["Fac"], bump.inputs["Height"])
    mm.l(bump.outputs[0], b.inputs["Normal"])
    mm.l(smudge(mm, tc, 0.24, 0.09), b.inputs["Roughness"])
    return mm.m


def mat_grille():
    """Perforated anodised band: dark holes in a slightly darker champagne shell."""
    mm = M("Perforated Grille")
    ang, z, r, tc = mm.cyl()
    u = mm.math("MULTIPLY", ang, 0.47)          # arc length on r=0.47
    comb = mm.n("ShaderNodeCombineXYZ")
    mm.l(u, comb.inputs[0])
    mm.l(z, comb.inputs[1])
    vor = mm.n("ShaderNodeTexVoronoi", in_Scale=95.0, in_Randomness=0.0, voronoi_dimensions="2D")
    mm.l(comb.outputs[0], vor.inputs["Vector"])
    hole = mm.math("LESS_THAN", vor.outputs["Distance"], 0.33)
    soft = mm.n("ShaderNodeMapRange", in_From_Min=0.27, in_From_Max=0.36, in_To_Min=1.0, in_To_Max=0.0)
    mm.l(vor.outputs["Distance"], soft.inputs[0])
    col = mm.n("ShaderNodeMix", data_type="RGBA")
    col.inputs[6].default_value = srgb("#5e4466")
    col.inputs[7].default_value = srgb("#0b070c")
    mm.l(soft.outputs[0], col.inputs[0])
    b = mm.bsdf(in_Anisotropic=0.4)
    mm.l(mm.tangent_z(), b.inputs["Tangent"])
    mm.l(col.outputs[2], b.inputs["Base Color"])
    met = mm.math("SUBTRACT", 1.0, soft.outputs[0])
    mm.l(met, b.inputs["Metallic"])
    rough = mm.ramp(soft.outputs[0], 0.3, 0.9)
    mm.l(rough, b.inputs["Roughness"])
    bump = mm.n("ShaderNodeBump", in_Strength=0.6, in_Distance=0.004, invert=True)
    mm.l(soft.outputs[0], bump.inputs["Height"])
    mm.l(bump.outputs[0], b.inputs["Normal"])
    return mm.m


def mat_knob():
    """Bright machined aluminium, diamond knurl on the side, lathe rings on the face."""
    mm = M("Machined Aluminium")
    ang, z, r, tc = mm.cyl()
    b = mm.bsdf(in_Metallic=1.0, in_Base_Color=srgb("#dcdde2"), in_Anisotropic=0.8)
    mm.l(mm.tangent_z(), b.inputs["Tangent"])
    k = 72.0
    a1 = mm.math("SINE", mm.math("ADD", mm.math("MULTIPLY", ang, k), mm.math("MULTIPLY", z, 300.0)))
    a2 = mm.math("SINE", mm.math("SUBTRACT", mm.math("MULTIPLY", ang, k), mm.math("MULTIPLY", z, 300.0)))
    knurl = mm.math("MULTIPLY", mm.math("ABSOLUTE", a1), mm.math("ABSOLUTE", a2))
    # only on the side band (normal mostly horizontal)
    geo = mm.n("ShaderNodeNewGeometry")
    sepn = mm.n("ShaderNodeSeparateXYZ")
    mm.l(geo.outputs["Normal"], sepn.inputs[0])
    side = mm.math("LESS_THAN", mm.math("ABSOLUTE", sepn.outputs[2]), 0.3)
    face = mm.math("GREATER_THAN", sepn.outputs[2], 0.9)
    rings = mm.math("SINE", mm.math("MULTIPLY", r, 1400.0))
    h = mm.math("ADD", mm.math("MULTIPLY", knurl, side), mm.math("MULTIPLY", mm.math("MULTIPLY", rings, 0.08), face))
    bump = mm.n("ShaderNodeBump", in_Strength=0.5, in_Distance=0.003)
    mm.l(h, bump.inputs["Height"])
    mm.l(bump.outputs[0], b.inputs["Normal"])
    mm.l(smudge(mm, tc, 0.14, 0.07, 5.0), b.inputs["Roughness"])
    return mm.m


def mat_polymer():
    """Soft-touch polymer with a fine stipple."""
    mm = M("Soft-touch Polymer")
    tc = mm.n("ShaderNodeTexCoord")
    b = mm.bsdf(in_Base_Color=POLYMER, in_Roughness=0.62, in_Coat_Weight=0.08, in_Coat_Roughness=0.4)
    st = mm.noise(tc.outputs["Object"], 900.0, 2, 0.5)
    bump = mm.n("ShaderNodeBump", in_Strength=0.25, in_Distance=0.0015)
    mm.l(st, bump.inputs["Height"])
    mm.l(bump.outputs[0], b.inputs["Normal"])
    mm.l(smudge(mm, tc, 0.58, 0.12, 2.0), b.inputs["Roughness"])
    return mm.m


def mat_glass():
    mm = M("Smoked Glass")
    b = mm.bsdf(in_Base_Color=srgb("#e9d6c6"), in_Roughness=0.32, in_IOR=1.5,
                in_Transmission_Weight=1.0)
    return mm.m


def mat_led():
    mm = M("Halo LED")
    e = mm.n("ShaderNodeEmission", in_Color=AMBER, in_Strength=14.0)
    mm.l(e.outputs[0], mm.out.inputs[0])
    return mm.m


def mat_stone():
    """Honed lavender-grey stone with fine aggregate."""
    mm = M("Honed Stone")
    tc = mm.n("ShaderNodeTexCoord")
    v = mm.n("ShaderNodeTexVoronoi", in_Scale=55.0)
    mm.l(tc.outputs["Object"], v.inputs["Vector"])
    n = mm.noise(tc.outputs["Object"], 6.0, 8, 0.6)
    col = mm.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", in_Factor=0.25)
    col.inputs[6].default_value = STONE
    hue = mm.n("ShaderNodeValToRGB")
    hue.color_ramp.elements[0].color = srgb("#54465a")
    hue.color_ramp.elements[1].color = srgb("#9d8da0")
    mm.l(n, hue.inputs[0])
    spk = mm.n("ShaderNodeValToRGB")
    spk.color_ramp.elements[0].position = 0.08
    spk.color_ramp.elements[0].color = srgb("#5a4a5e")
    spk.color_ramp.elements[1].position = 0.12
    spk.color_ramp.elements[1].color = (1, 1, 1, 1)
    mm.l(v.outputs["Distance"], spk.inputs[0])
    m2 = mm.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", in_Factor=1.0)
    mm.l(hue.outputs[0], m2.inputs[6])
    mm.l(spk.outputs[0], m2.inputs[7])
    m3 = mm.n("ShaderNodeMix", data_type="RGBA", in_Factor=0.55)
    m3.inputs[6].default_value = STONE
    mm.l(m2.outputs[2], m3.inputs[7])
    b = mm.bsdf(in_Roughness=0.42)
    mm.l(m3.outputs[2], b.inputs["Base Color"])
    bump = mm.n("ShaderNodeBump", in_Strength=0.08, in_Distance=0.002)
    mm.l(n, bump.inputs["Height"])
    mm.l(bump.outputs[0], b.inputs["Normal"])
    mm.l(smudge(mm, tc, 0.38, 0.1, 1.5), b.inputs["Roughness"])
    return mm.m


def mat_sweep():
    mm = M("Aubergine Plaster")
    tc = mm.n("ShaderNodeTexCoord")
    n = mm.noise(tc.outputs["Object"], 2.5, 10, 0.62)
    c = mm.n("ShaderNodeValToRGB")
    c.color_ramp.elements[0].color = AUBERGINE_DEEP
    c.color_ramp.elements[1].color = AUBERGINE
    c.color_ramp.elements[0].position = 0.3
    c.color_ramp.elements[1].position = 0.7
    mm.l(n, c.inputs[0])
    b = mm.bsdf(in_Roughness=0.9)
    mm.l(c.outputs[0], b.inputs["Base Color"])
    bump = mm.n("ShaderNodeBump", in_Strength=0.05, in_Distance=0.01)
    mm.l(mm.noise(tc.outputs["Object"], 40.0, 4, 0.6), bump.inputs["Height"])
    mm.l(bump.outputs[0], b.inputs["Normal"])
    return mm.m


def mat_chrome():
    mm = M("Polished Steel")
    tc = mm.n("ShaderNodeTexCoord")
    b = mm.bsdf(in_Metallic=1.0, in_Base_Color=srgb("#c8c4cc"))
    mm.l(smudge(mm, tc, 0.06, 0.05, 6.0), b.inputs["Roughness"])
    return mm.m


MAT = {k: f() for k, f in (("body", mat_body), ("grille", mat_grille), ("knob", mat_knob),
                           ("polymer", mat_polymer), ("glass", mat_glass), ("led", mat_led),
                           ("stone", mat_stone), ("sweep", mat_sweep), ("chrome", mat_chrome))}


# Geometry ----------------------------------------------------------------
def finish(ob, mat, bevel=0.0, seg=4, subsurf=0):
    if bevel:
        bv = ob.modifiers.new("Bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bevel, seg, "ANGLE"
        bv.harden_normals = False
    if subsurf:
        ss = ob.modifiers.new("Sub", "SUBSURF")
        ss.levels = ss.render_levels = subsurf
    ob.data.materials.append(mat)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.shade_smooth()
    bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    ob.select_set(False)
    return ob


def cyl(name, r, h, z0, verts=192):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(0, 0, z0 + h / 2))
    ob = bpy.context.object
    ob.name = ob.data.name = name
    return ob


def tor(name, R, r, z):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=192,
                                     minor_segments=24, location=(0, 0, z))
    ob = bpy.context.object
    ob.name = ob.data.name = name
    return ob


root = bpy.data.objects.new("Halo Speaker", None)
sc.collection.objects.link(root)

PL = 0.30  # plinth top
parts = []
parts.append(finish(cyl("Plinth", 1.05, PL - 0.05, 0), MAT["stone"], 0.012, 3))
parts.append(finish(cyl("Plinth Cap", 0.98, 0.05, PL - 0.05), MAT["stone"], 0.008, 3))

import bmesh  # noqa: E402
def revolve(name, prof, mats):
    """prof: list of (r, z, mat_index_for_segment_starting_here)."""
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, zz)) for r, zz, _ in prof]
    es = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:])]
    res = bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=math.radians(360), steps=256)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    zs = [zz for _, zz, _ in prof]
    for f in bm.faces:
        zc = f.calc_center_median().z
        idx = 0
        for i in range(len(prof) - 1):
            if min(zs[i], zs[i+1]) - 1e-4 <= zc <= max(zs[i], zs[i+1]) + 1e-4:
                idx = prof[i][2]
                break
        f.material_index = idx
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob.location.z = PL
    ob.modifiers.new("Smooth", "NODES") if False else None
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
    ob.select_set(False)
    return ob

# foot (0) -> grille (1) -> body (2)
prof = [(0.0, 0.0, 0), (0.36, 0.0, 0), (0.395, 0.006, 0), (0.41, 0.025, 0), (0.415, 0.05, 0),
        (0.43, 0.06, 1), (0.455, 0.085, 1), (0.48, 0.13, 1), (0.50, 0.19, 1), (0.512, 0.26, 1),
        (0.518, 0.34, 1), (0.52, 0.46, 1), (0.52, 0.58, 2), (0.52, 0.66, 2), (0.52, 0.80, 2),
        (0.517, 0.81, 2), (0.505, 0.815, 2), (0.0, 0.815, 2)]
# make the grille boundary a crisp seam: duplicate z with tiny inset groove
shell = revolve("Body", prof, [MAT["polymer"], MAT["grille"], MAT["body"]])
parts.append(shell)
z = PL + 0.815
parts.append(finish(cyl("Halo Glass", 0.515, 0.15, z), MAT["glass"], 0.03, 6))
led = finish(tor("Halo LED", 0.47, 0.014, z + 0.075), MAT["led"])
parts.append(led)
parts.append(finish(cyl("Top Plate", 0.5, 0.025, z + 0.15), MAT["polymer"], 0.008, 3))
z += 0.175
parts.append(finish(cyl("Knob", 0.33, 0.17, z), MAT["knob"], 0.018, 6))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.2, 0, z + 0.17))
notch = bpy.context.object
notch.name = notch.data.name = "Knob Notch"
notch.scale = (0.1, 0.014, 0.008)
parts.append(finish(notch, MAT["polymer"]))
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=0.15, location=(0.78, -0.48, PL + 0.15))
sph = bpy.context.object
sph.name = sph.data.name = "Steel Sphere"
parts.append(finish(sph, MAT["chrome"]))
for p in parts:
    p.parent = root
root.rotation_euler = (0, 0, math.radians(-14))

# Sweep / cyclorama
bpy.ops.mesh.primitive_plane_add(size=1)
sw = bpy.context.object
sw.name = sw.data.name = "Sweep"
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.object.mode_set(mode="OBJECT")
import bmesh  # noqa: E402
bm = bmesh.new()
W, D, H, R = 24.0, 10.0, 12.0, 3.0
prof = [(y, 0.0) for y in (-D, -2, R * 0 + 0.5)]
prof = [(-D, 0.0), (0.0, 0.0)]
for i in range(1, 17):
    a = math.pi / 2 * i / 16
    prof.append((R * math.sin(a), R - R * math.cos(a)))
prof.append((R, H))
rows = []
for (y, zz) in prof:
    rows.append([bm.verts.new((x, y + 4.0, zz)) for x in (-W / 2, W / 2)])
for a, b in zip(rows, rows[1:]):
    bm.faces.new((a[0], a[1], b[1], b[0]))
bm.to_mesh(sw.data)
bm.free()
ss = sw.modifiers.new("Sub", "SUBSURF")
ss.levels = ss.render_levels = 2
sw.data.materials.append(MAT["sweep"])
for poly in sw.data.polygons:
    poly.use_smooth = True


# Lights ------------------------------------------------------------------
def area(name, loc, size, energy, color, shape="RECTANGLE", spread=180, target=(0, 0, 1.0), sy=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = shape
    ld.size = size
    if sy:
        ld.size_y = sy
    ld.energy, ld.color = energy, color[:3]
    ld.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(ob)
    ob.location = loc
    tgt = bpy.data.objects.get("_tgt_" + name) or bpy.data.objects.new("_tgt_" + name, None)
    if tgt.name not in sc.collection.objects:
        sc.collection.objects.link(tgt)
    tgt.location = target
    c = ob.constraints.new("TRACK_TO")
    c.target = tgt
    return ob


area("Key", (-2.3, -2.6, 2.2), 0.9, 150, srgb("#ffe9d2"), sy=3.2, target=(0, 0, 0.95), spread=60)
area("Fill", (3.0, -2.8, 1.6), 2.4, 40, LAVENDER, sy=3.0, target=(0, 0, 0.9), spread=70)
rims = [area("Rim", (-1.9, 2.1, 2.1), 0.18, 300, srgb("#d9ccff"), sy=2.6, target=(0, 0, 1.0), spread=60),
        area("Rim", (2.1, 1.9, 2.3), 0.18, 220, srgb("#d9ccff"), sy=2.6, target=(0, 0, 1.0), spread=60)]
# rims only touch the product, so the plinth top keeps its tone (Cycles light linking)
prod = bpy.data.collections.new("Rim Receivers")
for nm in ("Body", "Halo Glass", "Top Plate", "Knob", "Knob Notch", "Steel Sphere"):
    prod.objects.link(bpy.data.objects[nm])
for r_ in rims:
    r_.light_linking.receiver_collection = prod
area("Top", (0.2, -0.6, 4.2), 1.6, 45, srgb("#fff3e6"), shape="DISK", target=(0, 0, 0.9), spread=40)
sp = bpy.data.lights.new("Accent", "SPOT")
sp.energy, sp.color = 4200, AMBER[:3]
sp.spot_size, sp.spot_blend, sp.shadow_soft_size = math.radians(40), 1.0, 0.6
spo = bpy.data.objects.new("Accent", sp)
sc.collection.objects.link(spo)
spo.location = (0.4, -0.6, 3.6)
t = bpy.data.objects.new("_tgt_Accent", None)
sc.collection.objects.link(t)
t.location = (0.35, 7.0, 2.3)
spo.constraints.new("TRACK_TO").target = t


# Glossy-only reflector cards: shape the reflections on the metals without lighting the set.
def card(name, loc, rot, w, h, strength, col):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.name = ob.data.name = name
    ob.scale = (w, h, 1)
    mm = M(name + " Emit")
    tc = mm.n("ShaderNodeTexCoord")
    sep = mm.n("ShaderNodeSeparateXYZ")
    mm.l(tc.outputs["Generated"], sep.inputs[0])
    # soft falloff across the card (gradient softbox)
    g = mm.math("SINE", mm.math("MULTIPLY", sep.outputs[0], math.pi))
    g = mm.math("POWER", g, 1.6)
    st = mm.math("MULTIPLY", g, strength)
    e = mm.n("ShaderNodeEmission", in_Color=col)
    mm.l(st, e.inputs["Strength"])
    mm.l(e.outputs[0], mm.out.inputs[0])
    ob.data.materials.append(mm.m)
    ob.visible_camera = False
    ob.visible_diffuse = False
    ob.visible_shadow = False
    ob.visible_volume_scatter = False
    return ob

card("Reflector", (-1.7, -1.6, 1.2), (math.radians(90), 0, math.radians(-45)), 1.4, 3.2, 6.0, srgb("#fff1e2"))
card("Reflector", (1.9, -1.2, 1.2), (math.radians(90), 0, math.radians(55)), 1.0, 3.2, 3.0, LAVENDER)

world = bpy.data.worlds.new("Dusk")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = srgb("#3a2a40")
bg.inputs["Strength"].default_value = 0.6

# Camera ------------------------------------------------------------------
cd = bpy.data.cameras.new("Cam")
cd.lens = 76
cd.dof.use_dof = True
cd.dof.aperture_fstop = 5.6
cam = bpy.data.objects.new("Cam", cd)
sc.collection.objects.link(cam)
cam.location = (0.7, -5.6, 2.45)
ct = bpy.data.objects.new("_tgt_Cam", None)
sc.collection.objects.link(ct)
ct.location = (0.0, 0.0, 0.86)
cam.constraints.new("TRACK_TO").target = ct
cd.dof.focus_object = ct
sc.camera = cam

# Render ------------------------------------------------------------------
r = sc.render
r.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SPP
sc.cycles.adaptive_threshold = 0.008
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 10
sc.cycles.glossy_bounces = 6
sc.cycles.transmission_bounces = 10
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 0.5
r.resolution_x, r.resolution_y, r.resolution_percentage = RX, RY, 100
r.film_transparent = False
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = -0.3

for o in bpy.data.objects:
    o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("saved", OUT)
