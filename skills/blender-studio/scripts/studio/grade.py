"""Clean studio grade in the Blender 5.x compositor (see post/grade.md)."""
import bpy

PRESETS = {
    # the film look the user chose over a warm desk-photo grade
    "film": dict(bloom=0.25, dispersion=0.012, vignette=True),
    # stills: crisp. Bloom veil and colour fringing read as blur
    "still": dict(bloom=0.06, dispersion=0.0, vignette=True),
    # LED-glow and silhouette shots, where a glow is the point
    "glow": dict(bloom=0.25, dispersion=0.0, vignette=True),
}


def clean_studio(size, preset="still", **overrides):
    """size = render (width, height): blur and vignette are sized from it, so call again after changing resolution."""
    p = {**PRESETS[preset], **overrides}
    w, h = size
    sc = bpy.context.scene
    name = "ST_CleanStudio"
    old = bpy.data.node_groups.get(name)
    if old:
        bpy.data.node_groups.remove(old)
    ng = bpy.data.node_groups.new(name, "CompositorNodeTree")
    sc.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    link = ng.links.new
    rl = ng.nodes.new("CompositorNodeRLayers")
    glare = ng.nodes.new("CompositorNodeGlare")
    for key, value in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", 1.0), ("Strength", p["bloom"]), ("Size", 0.5)):
        glare.inputs[key].default_value = value
    link(rl.outputs["Image"], glare.inputs["Image"])
    curve = ng.nodes.new("CompositorNodeCurveRGB")
    c = curve.mapping.curves[3]
    c.points[0].location = (0.0, 0.012)
    c.points[1].location = (1.0, 1.0)
    c.points.new(0.25, 0.215)
    c.points.new(0.75, 0.785)
    curve.mapping.update()
    link(glare.outputs["Image"], curve.inputs["Image"])
    image = curve.outputs["Image"]
    if p["dispersion"]:
        lens = ng.nodes.new("CompositorNodeLensdist")
        lens.inputs["Dispersion"].default_value = p["dispersion"]
        link(image, lens.inputs["Image"])
        image = lens.outputs["Image"]
    if p["vignette"]:
        # an ellipse shaped to the frame with a very soft edge: a fixed circle showed as a halo on plain walls
        mask = ng.nodes.new("CompositorNodeEllipseMask")
        mask.inputs["Size"].default_value = (1.05, 1.05 * h / w)
        blur = ng.nodes.new("CompositorNodeBlur")
        blur.inputs["Size"].default_value = (0.24 * max(w, h),) * 2
        link(mask.outputs["Mask"], blur.inputs["Image"])
        remap = ng.nodes.new("ShaderNodeMapRange")
        remap.inputs[3].default_value = 0.84
        remap.inputs[4].default_value = 1.0
        link(blur.outputs["Image"], remap.inputs[0])
        mult = ng.nodes.new("ShaderNodeMix")
        mult.data_type = "RGBA"
        mult.blend_type = "MULTIPLY"
        mult.inputs[0].default_value = 1.0
        link(image, mult.inputs[6])
        link(remap.outputs[0], mult.inputs[7])
        image = mult.outputs[2]
    out = ng.nodes.new("NodeGroupOutput")
    link(image, out.inputs[0])
    sc.render.use_compositing = True
    return ng
