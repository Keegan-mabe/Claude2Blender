"""Materials (see materials/). Colours are linear unless a function says hex."""
import math

import bmesh
import bpy

GREEN_LED = (0.04, 1.0, 0.12)


def lin(hex_code):
    """sRGB hex -> linear RGB. Brand colours must go through this."""
    h = hex_code.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def _fresh(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m


def principled(name, rgb, roughness):
    m = _fresh(name)
    nt = m.node_tree
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = roughness
    return m


def matte(name="Set_PaperWhite", rgb=(0.80, 0.80, 0.79), roughness=0.7, bump=0.03):
    """White set material with a very fine paper grain."""
    m = principled(name, rgb, roughness)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 900
    noise.inputs["Detail"].default_value = 8
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.0005
    nt.links.new(noise.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


def less_gloss(material, amount=0.06):
    """Add to roughness, keeping any existing roughness network. The user preferred a touch less gloss."""
    if not material or not material.node_tree:
        return
    nt = material.node_tree
    for n in list(nt.nodes):
        if n.type != "BSDF_PRINCIPLED":
            continue
        r = n.inputs["Roughness"]
        if not r.is_linked:
            r.default_value = min(1.0, r.default_value + amount)
            continue
        src = r.links[0].from_socket
        add = nt.nodes.new("ShaderNodeMath")
        add.operation = "ADD"
        add.use_clamp = True
        add.inputs[1].default_value = amount
        nt.links.new(src, add.inputs[0])
        nt.links.new(add.outputs[0], r)


def chipboard(name="Pack_Chipboard"):
    """Warm tan chipboard with small, quiet fibre specks. Object coordinates, no bump, no UVs needed.
    Speck scales assume the object is in metres at real size."""
    m = _fresh(name)
    nt = m.node_tree
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.72
    L(b.outputs[0], out.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")

    def noise(scale):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        L(tc.outputs["Object"], n.inputs["Vector"])
        return n.outputs["Fac"]

    def ramp(src, lo, hi, out_lo=0.0, out_hi=1.0):
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs[1].default_value = lo
        r.inputs[2].default_value = hi
        r.inputs[3].default_value = out_lo
        r.inputs[4].default_value = out_hi
        L(src, r.inputs[0])
        return r.outputs[0]

    def mix(factor, colour_a, colour_b):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        if isinstance(colour_a, tuple):
            n.inputs[6].default_value = (*colour_a, 1)
        else:
            L(colour_a, n.inputs[6])
        n.inputs[7].default_value = (*colour_b, 1)
        L(factor, n.inputs[0])
        return n.outputs[2]

    cloud = ramp(noise(250), 0.0, 1.0, 0.93, 1.06)
    base = nt.nodes.new("ShaderNodeVectorMath")
    base.operation = "SCALE"
    base.inputs[0].default_value = (0.47, 0.27, 0.11)
    L(cloud, base.inputs["Scale"])
    colour = mix(ramp(noise(2200), 0.64, 0.70), base.outputs[0], (0.09, 0.05, 0.025))
    colour = mix(ramp(noise(3100), 0.66, 0.72, 0.0, 0.6), colour, (0.68, 0.46, 0.24))
    L(colour, b.inputs["Base Color"])
    return m


def emission(name, rgb, strength):
    m = _fresh(name)
    nt = m.node_tree
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def led_ring(name, centre, radius, coll=None, tube=0.0011, strength=40.0, spill_watts=0.4, colour=GREEN_LED, parent=None):
    """Visible LED ring (emissive torus) plus a small point light so nearby surfaces pick up the glow."""
    coll = coll or bpy.context.scene.collection
    bm = bmesh.new()
    segs, sides = 128, 12
    verts = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        for j in range(sides):
            c = 2 * math.pi * j / sides
            verts.append(bm.verts.new(((radius + tube * math.cos(c)) * math.cos(a), (radius + tube * math.cos(c)) * math.sin(a), tube * math.sin(c))))
    for i in range(segs):
        for j in range(sides):
            i2, j2 = (i + 1) % segs, (j + 1) % sides
            bm.faces.new((verts[i * sides + j], verts[i2 * sides + j], verts[i2 * sides + j2], verts[i * sides + j2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(emission(name + "_Mat", colour, strength))
    ring = bpy.data.objects.new(name, me)
    coll.objects.link(ring)
    ring.location = centre
    ring.visible_shadow = False
    ld = bpy.data.lights.new(name + "_Spill", "POINT")
    ld.color = colour
    ld.energy = spill_watts
    ld.shadow_soft_size = 0.006
    spill = bpy.data.objects.new(name + "_Spill", ld)
    coll.objects.link(spill)
    spill.location = (centre[0], centre[1], centre[2] + 0.003)
    if parent:
        bpy.context.view_layer.update()
        for o in (ring, spill):
            o.parent = parent
            o.matrix_parent_inverse = parent.matrix_world.inverted()
    return ring, spill


def gradient_backdrop(name="Set_Gradient", bottom=(0.62, 0.63, 0.64), top=(0.035, 0.04, 0.045), lo=0.25, hi=0.80):
    """Emissive vertical gradient, bright low and dark high, for silhouette shots."""
    m = _fresh(name)
    nt = m.node_tree
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    L(tc.outputs["Generated"], sep.inputs[0])
    L(sep.outputs["Z"], ramp.inputs[0])
    L(ramp.outputs[0], em.inputs[0])
    L(em.outputs[0], out.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = lo, (*bottom, 1)
    e[1].position, e[1].color = hi, (*top, 1)
    return m
