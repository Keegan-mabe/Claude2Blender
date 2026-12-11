"""Builds and drives the hidden compositor tree.

Topology is built by rebuild(); numbers are pushed by set_values(). Nodes are
found by name, so set_values() silently skips stages that are not built.

Order of stages (all in scene-linear light):
  capture -> LightMix -> Enhance layers -> Denoise -> Exposure -> White balance
  -> Lift/Gamma/Gain -> Tone -> Hue/Sat -> Curves -> LUT -> Depth of field
  -> Bloom -> Streaks -> Prism -> Lens distortion -> Lens dirt -> Vignette
  -> Grain -> alpha -> (compare wipe) -> output + viewer
"""
import json
import os
import math

import bpy

from . import luts
from .props import suspended

TREE = "Render Finish"
SNAP = "RF Snapshot"


# ----------------------------------------------------------------- helpers

class B:
    """Tiny node builder that lays nodes out left to right."""

    def __init__(self, tree):
        self.t = tree
        self.x = 0

    def n(self, kind, name, y=0, dx=200, **props):
        node = self.t.nodes.new(kind)
        node.name = node.label = name
        node.location = (self.x, y)
        self.x += dx
        for k, v in props.items():
            setattr(node, k, v)
        return node

    def math(self, name, op, a=None, b=None, y=0, clamp=False, c=None):
        node = self.n("ShaderNodeMath", name, y, operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            self._in(node.inputs[i], v)
        return node.outputs[0]

    def vmath(self, name, op, a=None, b=None, c=None, y=0):
        node = self.n("ShaderNodeVectorMath", name, y, operation=op)
        for i, v in enumerate((a, b, c)):
            self._in(node.inputs[i], v)
        return node.outputs[0]

    def mix(self, name, fac, a, b, blend="MIX", y=0):
        node = self.n("ShaderNodeMix", name, y, data_type="RGBA", blend_type=blend)
        self._in(node.inputs[0], fac)
        self._in(node.inputs[6], a)
        self._in(node.inputs[7], b)
        return node.outputs[2]

    def _in(self, sock, v):
        if v is None:
            return
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        else:
            try:
                sock.default_value = v
            except (TypeError, ValueError):
                sock.default_value = (v, v, v) if sock.type == "VECTOR" else v

    def link(self, a, b):
        self.t.links.new(a, b)


def settings(scene):
    st = scene.render_finish
    if not st.looks:
        return None
    i = min(max(st.active_look, 0), len(st.looks) - 1)
    return st.looks[i].settings


def active_look(scene):
    st = scene.render_finish
    if not st.looks:
        return None
    return st.looks[min(max(st.active_look, 0), len(st.looks) - 1)]


def capture_image(scene, load=True):
    """The capture EXR image. load=False never creates or edits data (safe in draw())."""
    st = scene.render_finish
    if not st.capture_path:
        return None
    path = os.path.normcase(os.path.normpath(bpy.path.abspath(st.capture_path)))
    for img in bpy.data.images:
        if img.source == "FILE" and os.path.normcase(os.path.normpath(bpy.path.abspath(img.filepath))) == path:
            return img
    if not load:
        return None
    try:
        img = bpy.data.images.load(path, check_existing=True)
    except RuntimeError:
        return None
    img["rf_capture"] = True
    img.colorspace_settings.name = "Linear Rec.709"
    return img


def get_tree(scene, create=True):
    tree = bpy.data.node_groups.get(TREE)
    if tree is None and create:
        tree = bpy.data.node_groups.new(TREE, "CompositorNodeTree")
    if tree:
        if not any(s.in_out == "OUTPUT" for s in tree.interface.items_tree):
            tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        scene.compositing_node_group = tree
        scene.render.use_compositing = True
    return tree


# ----------------------------------------------------------------- curves

def _curve_node(scene):
    tree = bpy.data.node_groups.get(TREE)
    return tree.nodes.get("CURVES") if tree else None


def store_curve(scene, look):
    node = _curve_node(scene)
    if node is None or look is None:
        return
    data = [[(p.location[0], p.location[1]) for p in c.points] for c in node.mapping.curves]
    look.curve_json = json.dumps(data)


def load_curve(scene, look):
    node = _curve_node(scene)
    if node is None or look is None:
        return
    m = node.mapping
    try:
        data = json.loads(look.curve_json) if look.curve_json else None
    except ValueError:
        data = None
    if not data:
        data = [[(0, 0), (1, 1)]] * 4
    for curve, pts in zip(m.curves, data):
        while len(curve.points) > 2:
            curve.points.remove(curve.points[-1])
        while len(curve.points) < len(pts):
            curve.points.new(0.5, 0.5)
        for p, (x, y) in zip(curve.points, pts):
            p.location = (x, y)
    m.update()
    node.update()


# ----------------------------------------------------------------- build

def rebuild(scene):
    """Rebuild the whole tree for the active look. Safe to call any time."""
    look = active_look(scene)
    if look is not None and _curve_node(scene) is not None and scene.render_finish.last_look >= 0:
        store_curve(scene, look)
    tree = get_tree(scene)
    for node in list(tree.nodes):
        tree.nodes.remove(node)
    img = capture_image(scene)
    s = settings(scene)
    out = tree.nodes.new("NodeGroupOutput")
    if img is None or s is None:
        return tree
    _build(scene, tree, img, s)
    load_curve(scene, look)
    scene.render_finish.last_look = scene.render_finish.active_look
    set_values(scene)
    return tree


def _build(scene, tree, img, s):
    st = scene.render_finish
    b = B(tree)
    src = b.n("CompositorNodeImage", "SRC", image=img)
    outs = {o.name for o in src.outputs if o.enabled}

    def P(name):
        return src.outputs[name] if name in outs else None

    I = P("Combined") or src.outputs[0]

    # LightMix: Combined + sum(group * (k - 1)), so ungrouped light is kept
    groups = [g for g in st.lightgroups.split(",") if g and P(f"Combined_{g}")]
    for i, g in enumerate(groups):
        I = b.vmath(f"LM_{g}", "MULTIPLY_ADD", P(f"Combined_{g}"), (0, 0, 0), I)

    # Enhance layers
    gloss = None
    for i, layer in enumerate(s.enhance):
        y = -300
        if layer.target == "ALL":
            mask = 1.0
        else:
            cm = b.n("CompositorNodeCryptomatteV2", f"EN{i}_CRYPTO", y=y, source="IMAGE", image=img)
            lname = "CryptoObject" if layer.target == "OBJECT" else "CryptoMaterial"
            for vl in [st.capture_layer] + [v.name for v in scene.view_layers] + ["ViewLayer"]:
                try:
                    cm.layer_name = f"{vl}.{lname}"
                    break
                except TypeError:
                    continue
            mask = b.math(f"EN{i}_INV", "ADD", 0.0, cm.outputs["Matte"], y=y)
            blur = b.n("CompositorNodeBlur", f"EN{i}_BLUR", y=y)
            b.link(mask, blur.inputs["Image"])
            mask = b.math(f"EN{i}_MASK", "MULTIPLY", blur.outputs[0], 1.0, y=y, clamp=True)
        k = b.math(f"EN{i}_K", "MULTIPLY", mask, 0.0, y=y)
        if layer.kind == "REFLECT" and P("Glossy Color"):
            if gloss is None:
                gsum = b.vmath("GLOSS_SUM", "ADD", P("Glossy Direct"), P("Glossy Indirect"), y=-500)
                gloss = b.vmath("GLOSS", "MULTIPLY", gsum, P("Glossy Color"), y=-500)
            I = b.vmath(f"EN{i}_FX", "MULTIPLY_ADD", gloss, k, I)
        elif layer.kind == "AO" and P("Ambient Occlusion"):
            I = b.mix(f"EN{i}_FX", k, I, P("Ambient Occlusion"), blend="MULTIPLY")
        elif layer.kind == "LIGHTEN":
            pw = b.math(f"EN{i}_POW", "POWER", 2.0, k, y=y)
            I = b.vmath(f"EN{i}_FX", "MULTIPLY", I, pw)
        elif layer.kind == "SATURATE":
            hs = b.n("CompositorNodeHueSat", f"EN{i}_HS")
            b.link(I, hs.inputs["Image"])
            I = b.mix(f"EN{i}_FX", mask, I, hs.outputs[0])

    # Denoise
    if s.denoise != "OFF":
        dn = b.n("CompositorNodeDenoise", "DENOISE")
        b.link(I, dn.inputs["Image"])
        alb = P("Denoising Albedo") or P("Diffuse Color")
        nor = P("Denoising Normal") or P("Normal")
        if alb:
            b.link(alb, dn.inputs["Albedo"])
        if nor:
            b.link(nor, dn.inputs["Normal"])
        dn.inputs["Prefilter"].default_value = "Accurate" if s.denoise == "ACCURATE" else "Fast"
        I = dn.outputs[0]

    # Grade
    ex = b.n("CompositorNodeExposure", "EXPO")
    b.link(I, ex.inputs["Image"])
    I = b.vmath("WB", "MULTIPLY", ex.outputs[0], (1, 1, 1))
    cb = b.n("CompositorNodeColorBalance", "CB")
    cb.inputs["Type"].default_value = "Offset/Power/Slope (ASC-CDL)"
    b.link(I, cb.inputs["Image"])
    cc = b.n("CompositorNodeColorCorrection", "CC")
    b.link(cb.outputs[0], cc.inputs["Image"])
    hs = b.n("CompositorNodeHueSat", "HS")
    b.link(cc.outputs[0], hs.inputs["Image"])
    I = hs.outputs[0]
    if s.use_curves:
        cu = b.n("CompositorNodeCurveRGB", "CURVES")
        b.link(I, cu.inputs["Image"])
        I = cu.outputs[0]

    # LUT (applied to display-encoded sRGB, as LUTs expect)
    if s.lut != "NONE":
        I = _build_lut(b, I)

    # Depth of field
    if s.dof_enabled and P("Depth"):
        z = P("Depth")
        d = b.math("DOF_D", "SUBTRACT", z, 2.0, y=-300)
        d = b.math("DOF_ABS", "ABSOLUTE", d, y=-300)
        d = b.math("DOF_DIV", "DIVIDE", d, z, y=-300)
        d = b.math("DOF_K", "MULTIPLY", d, 20.0, y=-300)
        coc = b.math("DOF_MAX", "MINIMUM", d, 30.0, y=-300)
        if s.dof_shape == "CUSTOM" and s.dof_custom_path:
            bimg = bpy.data.images.load(bpy.path.abspath(s.dof_custom_path), check_existing=True)
            bk = b.n("CompositorNodeImage", "DOF_SHAPE", y=-500, image=bimg).outputs[0]
        else:
            bk = b.n("CompositorNodeBokehImage", "DOF_SHAPE", y=-500).outputs[0]
        bb = b.n("CompositorNodeBokehBlur", "DOF_BLUR")
        b.link(I, bb.inputs["Image"])
        b.link(bk, bb.inputs["Bokeh"])
        b.link(coc, bb.inputs["Size"])
        I = bb.outputs[0]

    # Bloom and streaks
    for flag, name, kind in ((s.bloom_enabled, "BLOOM", "Bloom"), (s.streaks_enabled, "STREAKS", "Streaks")):
        if flag:
            g = b.n("CompositorNodeGlare", name)
            g.inputs["Type"].default_value = kind
            g.inputs["Quality"].default_value = "High"
            b.link(I, g.inputs["Image"])
            I = g.outputs["Image"]

    # Prism: chromatic split of the highlights, centre protected, optional rays
    coords = None
    if s.prism_enabled or s.vignette_enabled:
        coords = _radius(b, I, scene)
    if s.prism_enabled:
        hi = b.vmath("PR_SUB", "SUBTRACT", I, (1, 1, 1), y=-300)
        hi = b.vmath("PR_MAX", "MAXIMUM", hi, (0, 0, 0), y=-300)
        sep = b.n("CompositorNodeSeparateColor", "PR_SEP", y=-300)
        b.link(hi, sep.inputs[0])
        comb = b.n("CompositorNodeCombineColor", "PR_COMB", y=-300)
        for ch, nm in ((0, "PR_SR"), (1, None), (2, "PR_SB")):
            o = sep.outputs[ch]
            if nm:
                sc = b.n("CompositorNodeScale", nm, y=-450 + ch * 60)
                sc.inputs["Type"].default_value = "Relative"
                b.link(o, sc.inputs["Image"])
                o = sc.outputs[0]
            b.link(o, comb.inputs[ch])
        bl = b.n("CompositorNodeBlur", "PR_BLUR", y=-300)
        b.link(comb.outputs[0], bl.inputs["Image"])
        prot = b.n("ShaderNodeMapRange", "PR_PROT", y=-300, interpolation_type="SMOOTHSTEP")
        b.link(coords, prot.inputs["Value"])
        k = b.math("PR_K", "MULTIPLY", prot.outputs[0], 0.5, y=-300)
        I = b.vmath("PR_ADD", "MULTIPLY_ADD", bl.outputs[0], k, I)
        rays = b.n("CompositorNodeGlare", "PR_RAYS", y=-300)
        rays.inputs["Type"].default_value = "Sun Beams"
        b.link(bl.outputs[0], rays.inputs["Image"])
        rk = b.math("PR_RK", "MULTIPLY", prot.outputs[0], 0.0, y=-300)
        I = b.vmath("PR_RADD", "MULTIPLY_ADD", rays.outputs["Glare"], rk, I)

    # Lens distortion / dispersion
    if s.lens_enabled:
        ld = b.n("CompositorNodeLensdist", "LENS")
        ld.inputs["Fit"].default_value = True
        b.link(I, ld.inputs["Image"])
        I = ld.outputs[0]

    # Lens dirt lit by a wide glow
    if s.dirt_enabled:
        glow = b.n("CompositorNodeGlare", "DIRT_GLOW", y=-300)
        glow.inputs["Type"].default_value = "Bloom"
        glow.inputs["Quality"].default_value = "Medium"
        b.link(I, glow.inputs["Image"])
        dimg = b.n("CompositorNodeImage", "DIRT_IMG", y=-500, image=luts.dirt_image(s.dirt_path))
        dsc = b.n("CompositorNodeScale", "DIRT_SCALE", y=-500)
        dsc.inputs["Type"].default_value = "Render Size"
        dsc.inputs["Frame Type"].default_value = "Stretch"
        b.link(dimg.outputs[0], dsc.inputs["Image"])
        lit = b.vmath("DIRT_MUL", "MULTIPLY", glow.outputs["Glare"], dsc.outputs[0], y=-300)
        I = b.vmath("DIRT_ADD", "MULTIPLY_ADD", lit, (1, 1, 1), I)

    # Vignette
    if s.vignette_enabled:
        vg = b.n("ShaderNodeMapRange", "VIG", y=-300, interpolation_type="SMOOTHSTEP")
        b.link(coords, vg.inputs["Value"])
        I = b.vmath("VIG_MUL", "MULTIPLY", I, vg.outputs[0])

    # Grain (multiplicative, so blacks stay clean)
    if s.grain_enabled:
        ic = b.n("CompositorNodeImageCoordinates", "GR_COORD", y=-300)
        b.link(I, ic.inputs[0])
        wn = b.n("ShaderNodeTexWhiteNoise", "GR_NOISE", y=-300, noise_dimensions="4D")
        b.link(ic.outputs["Pixel"], wn.inputs["Vector"])
        nz = wn.outputs["Value" if s.grain_mono else "Color"]
        gb = b.n("CompositorNodeBlur", "GR_BLUR", y=-300)
        b.link(nz, gb.inputs["Image"])
        c = b.vmath("GR_C", "SUBTRACT", gb.outputs[0], (0.5, 0.5, 0.5), y=-300)
        c = b.vmath("GR_S", "MULTIPLY", c, (0, 0, 0), y=-300)
        c = b.vmath("GR_1", "ADD", c, (1, 1, 1), y=-300)
        I = b.vmath("GR_MUL", "MULTIPLY", I, c)

    sa = b.n("CompositorNodeSetAlpha", "ALPHA")
    sa.inputs["Type"].default_value = "Replace Alpha"
    b.link(I, sa.inputs["Image"])
    if "Alpha" in outs:
        b.link(src.outputs["Alpha"], sa.inputs["Alpha"])
    I = sa.outputs[0]

    if st.compare:
        snap = bpy.data.images.get(SNAP)
        if snap:
            sn = b.n("CompositorNodeImage", "CMP_SNAP", y=-300, image=snap)
            sp = b.n("CompositorNodeSplit", "CMP_SPLIT")
            b.link(sn.outputs[0], sp.inputs[2])
            b.link(I, sp.inputs[3])
            I = sp.outputs[0]

    out = next(n for n in tree.nodes if n.bl_idname == "NodeGroupOutput")
    out.location = (b.x, 0)
    b.link(I, out.inputs[0])
    v = b.n("CompositorNodeViewer", "VIEWER", y=-250)
    b.link(I, v.inputs[0])


def _radius(b, I, scene):
    """Distance from frame centre, 1.0 at the middle of each edge."""
    ic = b.n("CompositorNodeImageCoordinates", "VC_COORD", y=-600)
    b.link(I, ic.inputs[0])
    c = b.vmath("VC_CENTER", "SUBTRACT", ic.outputs["Normalized"], (0.5, 0.5, 0), y=-600)
    c = b.vmath("VC_ASPECT", "MULTIPLY", c, (2, 2, 0), y=-600)
    return b.vmath("VC_LEN", "LENGTH", c, y=-600).node.outputs["Value"]


def _build_lut(b, I):
    y = -300
    # display encode with a pure 2.2 power (ConvertColorSpace renders black headless,
    # and a power pair round-trips exactly)
    enc = b.vmath("LUT_POS", "MAXIMUM", I, (0, 0, 0), y=y)
    enc = b.vmath("LUT_TO", "POWER", enc, (1 / 2.2,) * 3, y=y)
    sep = b.n("CompositorNodeSeparateColor", "LUT_SEP", y=y)
    b.link(enc, sep.inputs[0])
    ch = {}
    for c, nm in ((0, "R"), (1, "G"), (2, "B")):
        v = b.math(f"LUT_{nm}c", "MULTIPLY", sep.outputs[c], 1.0, y=y - 100 * c, clamp=True)
        ch[nm] = b.math(f"LUT_{nm}", "MULTIPLY", v, 32.0, y=y - 100 * c)
    b0 = b.math("LUT_B0", "FLOOR", ch["B"], y=y)
    f = b.math("LUT_F", "SUBTRACT", ch["B"], b0, y=y)
    b1 = b.math("LUT_B1a", "ADD", b0, 1.0, y=y)
    b1 = b.math("LUT_B1", "MINIMUM", b1, 32.0, y=y)
    v = b.math("LUT_Va", "ADD", ch["G"], 0.5, y=y)
    v = b.math("LUT_V", "DIVIDE", v, 33.0, y=y)
    img = b.n("CompositorNodeImage", "LUT_IMG", y=y - 300)
    looked = []
    for j, bb in enumerate((b0, b1)):
        u = b.math(f"LUT_U{j}a", "MULTIPLY_ADD", bb, 33.0, y=y - 150 * j, c=ch["R"])
        u = b.math(f"LUT_U{j}b", "ADD", u, 0.5, y=y - 150 * j)
        u = b.math(f"LUT_U{j}", "DIVIDE", u, 33.0 * 33.0, y=y - 150 * j)
        xy = b.n("ShaderNodeCombineXYZ", f"LUT_XY{j}", y=y - 150 * j)
        b.link(u, xy.inputs[0])
        b.link(v, xy.inputs[1])
        xy.inputs[2].default_value = 1.0  # Map UV reads Z as the mask; 0 gives black
        mu = b.n("CompositorNodeMapUV", f"LUT_MAP{j}", y=y - 150 * j)
        mu.inputs["Interpolation"].default_value = "Bilinear"
        mu.inputs["Extension X"].default_value = "Extend"
        mu.inputs["Extension Y"].default_value = "Extend"
        b.link(img.outputs[0], mu.inputs["Image"])
        b.link(xy.outputs[0], mu.inputs["UV"])
        looked.append(mu.outputs[0])
    lerp = b.mix("LUT_LERP", f, looked[0], looked[1], y=y)
    back = b.vmath("LUT_BPOS", "MAXIMUM", lerp, (0, 0, 0), y=y)
    back = b.vmath("LUT_BACK", "POWER", back, (2.2,) * 3, y=y)
    # a LUT only covers 0..1; carry light above 1 past it so AgX/Filmic keep highlights
    over = b.vmath("LUT_OVER", "SUBTRACT", I, (1, 1, 1), y=y - 450)
    over = b.vmath("LUT_OVERP", "MAXIMUM", over, (0, 0, 0), y=y - 450)
    back = b.vmath("LUT_KEEP", "ADD", back, over, y=y)
    return b.mix("LUT_MIX", 1.0, I, back)


# ----------------------------------------------------------------- values

def _set(tree, node, sock, value, idx=None):
    n = tree.nodes.get(node)
    if n is None:
        return
    s = n.inputs[sock] if idx is None else [i for i in n.inputs if i.name == sock][idx]
    try:
        s.default_value = value
    except (TypeError, ValueError):
        if s.type == "RGBA":
            s.default_value = (*value[:3], 1.0)
        else:
            raise


def _wb_gains(warmth, tint):
    r = 1 + 0.3 * warmth - 0.05 * tint
    g = 1 - 0.2 * tint
    bl = 1 - 0.3 * warmth - 0.05 * tint
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * bl
    return (r / luma, g / luma, bl / luma)


def set_values(scene):
    tree = bpy.data.node_groups.get(TREE)
    s = settings(scene)
    if tree is None or s is None or tree.nodes.get("SRC") is None:
        return
    st = scene.render_finish

    # LightMix
    solo = any(i.solo for i in s.lightmix)
    for item in s.lightmix:
        if s.lightmix_enabled:
            on = (not item.mute) and (item.solo or not solo)
            k = [c * item.strength * on for c in item.tint]
        else:
            k = [1, 1, 1]
        _set(tree, f"LM_{item.name}", 1, [c - 1 for c in k])

    # Enhance
    for i, layer in enumerate(s.enhance):
        n = tree.nodes.get(f"EN{i}_CRYPTO")
        if n is not None and n.matte_id != layer.names:
            n.matte_id = layer.names
        inv = tree.nodes.get(f"EN{i}_INV")
        if inv:
            inv.operation = "SUBTRACT" if layer.invert else "ADD"
            inv.inputs[0].default_value = 1.0 if layer.invert else 0.0  # mask is on input 1
        blur = tree.nodes.get(f"EN{i}_BLUR")
        if blur:
            blur.mute = layer.feather <= 0
            blur.inputs["Size"].default_value = (layer.feather, layer.feather)
        amt = layer.intensity if layer.enabled else 0.0
        if layer.kind == "AO":
            amt = max(0.0, min(1.0, amt))
        _set(tree, f"EN{i}_K", 1, amt)
        hs = tree.nodes.get(f"EN{i}_HS")
        if hs:
            hs.inputs["Saturation"].default_value = 1 + amt

    # Grade
    _set(tree, "EXPO", "Exposure", s.exposure)
    _set(tree, "WB", 1, _wb_gains(s.warmth, s.tint))
    _set(tree, "CB", "Offset", (*s.lift, 1.0), 1)
    _set(tree, "CB", "Power", (*[1 / max(g, 1e-3) for g in s.gamma], 1.0), 1)
    _set(tree, "CB", "Slope", (*s.gain, 1.0), 1)
    cc = tree.nodes.get("CC")
    if cc:
        cc.inputs[3].default_value = s.contrast    # master contrast
        cc.inputs[10].default_value = s.highlights  # highlights gain
        cc.inputs[20].default_value = s.shadows     # shadows gain
    _set(tree, "HS", "Saturation", s.saturation)
    _set(tree, "HS", "Hue", 0.5 + s.hue)

    # LUT
    if tree.nodes.get("LUT_IMG"):
        try:
            img, n = luts.lut_image(s.lut, s.lut_path)
        except (OSError, ValueError) as e:
            print(f"[Render Finish] LUT: {e}")
            img, n = None, 0
        tree.nodes["LUT_IMG"].image = img
        if n:
            for nm in ("LUT_R", "LUT_G", "LUT_B"):
                _set(tree, nm, 1, n - 1.0)
            _set(tree, "LUT_B1", 1, n - 1.0)
            _set(tree, "LUT_V", 1, float(n))
            for j in (0, 1):
                _set(tree, f"LUT_U{j}a", 1, float(n))
                _set(tree, f"LUT_U{j}", 1, float(n * n))
        _set(tree, "LUT_MIX", 0, s.lut_strength if img else 0.0)

    # DOF
    _set(tree, "DOF_D", 1, s.dof_focus)
    _set(tree, "DOF_K", 1, s.dof_amount)
    _set(tree, "DOF_MAX", 1, s.dof_max)
    bk = tree.nodes.get("DOF_SHAPE")
    if bk and bk.bl_idname == "CompositorNodeBokehImage":
        flaps = {"CIRCLE": 16, "TRIANGLE": 3, "SQUARE": 4, "PENTAGON": 5, "HEXAGON": 6,
                 "OCTAGON": 8}.get(s.dof_shape, 6)
        bk.inputs["Flaps"].default_value = flaps
        bk.inputs["Angle"].default_value = s.dof_angle
        bk.inputs["Roundness"].default_value = 1.0 if s.dof_shape == "CIRCLE" else s.dof_roundness

    # Glow
    for nm, thr, stg, extra in (
            ("BLOOM", s.bloom_threshold, s.bloom_strength,
             {"Size": s.bloom_size, "Saturation": s.bloom_saturation}),
            ("STREAKS", s.streaks_threshold, s.streaks_strength,
             {"Streaks": s.streaks_count, "Streaks Angle": s.streaks_angle, "Fade": s.streaks_fade}),
            ("DIRT_GLOW", s.dirt_threshold, 1.0, {"Size": s.dirt_size})):
        if tree.nodes.get(nm):
            _set(tree, nm, "Threshold", thr)
            _set(tree, nm, "Strength", stg)
            for k, v in extra.items():
                _set(tree, nm, k, v)
    _set(tree, "DIRT_ADD", 1, (s.dirt_strength,) * 3)

    # Prism
    t = s.prism_threshold
    _set(tree, "PR_SUB", 1, (t, t, t))
    for nm, f in (("PR_SR", 1 + s.prism_spread), ("PR_SB", 1 - s.prism_spread)):
        _set(tree, nm, "X", f)
        _set(tree, nm, "Y", f)
    _set(tree, "PR_BLUR", "Size", (s.prism_blur, s.prism_blur))
    pr = tree.nodes.get("PR_PROT")
    if pr:
        pr.inputs["From Min"].default_value = 0.0
        pr.inputs["From Max"].default_value = max(s.prism_radius, 1e-3)
        pr.inputs["To Min"].default_value = 1.0 - s.prism_protect
        pr.inputs["To Max"].default_value = 1.0
    _set(tree, "PR_K", 1, s.prism_strength)
    _set(tree, "PR_RK", 1, s.prism_rays)
    if tree.nodes.get("PR_RAYS"):
        _set(tree, "PR_RAYS", "Sun Position", (*s.prism_ray_pos,))
        _set(tree, "PR_RAYS", "Size", s.prism_ray_size)
        _set(tree, "PR_RAYS", "Threshold", 0.0)
        _set(tree, "PR_RAYS", "Strength", 1.0)

    # Lens
    _set(tree, "LENS", "Distortion", s.lens_distortion)
    _set(tree, "LENS", "Dispersion", s.lens_dispersion)

    # Vignette
    vg = tree.nodes.get("VIG")
    if vg:
        vg.inputs["From Min"].default_value = s.vignette_inner
        vg.inputs["From Max"].default_value = max(s.vignette_outer, s.vignette_inner + 1e-3)
        vg.inputs["To Min"].default_value = 1.0
        vg.inputs["To Max"].default_value = 1.0 - s.vignette_amount

    # Grain
    _set(tree, "GR_NOISE", "W", float(s.grain_seed) + scene.frame_current * 0.37)
    gs = max(s.grain_size - 1.0, 0.0)
    if tree.nodes.get("GR_BLUR"):
        tree.nodes["GR_BLUR"].mute = gs <= 0
        _set(tree, "GR_BLUR", "Size", (gs, gs))
    # blur flattens the noise; scale back up so Amount means the same at any size
    a = s.grain_amount * 2 * (1 + gs)
    _set(tree, "GR_S", 1, (a, a, a))

    # Compare
    if tree.nodes.get("CMP_SPLIT"):
        _set(tree, "CMP_SPLIT", "Position", (st.compare_pos, 0.5))
        _set(tree, "CMP_SPLIT", "Rotation", math.pi / 2)  # vertical wipe (default is 45 deg)

    tree.update_tag()


# ----------------------------------------------------------------- looks

def switch_look(scene):
    st = scene.render_finish
    if 0 <= st.last_look < len(st.looks):
        store_curve(scene, st.looks[st.last_look])
    st.last_look = -1  # rebuild must not store into the new look
    rebuild(scene)


def sync_lightmix(scene):
    """Make every look list exactly the capture's light groups (keeping values)."""
    st = scene.render_finish
    groups = [g for g in st.lightgroups.split(",") if g]
    with suspended():
        for look in st.looks:
            lm = look.settings.lightmix
            keep = {i.name: (i.strength, tuple(i.tint), i.mute, i.solo) for i in lm}
            lm.clear()
            for g in groups:
                it = lm.add()
                it.name = g
                if g in keep:
                    it.strength, it.tint, it.mute, it.solo = keep[g]


def ensure_look(scene):
    st = scene.render_finish
    if not st.looks:
        with suspended():
            look = st.looks.add()
            look.name = "Base"
            st.active_look = 0
        sync_lightmix(scene)
    return active_look(scene)
