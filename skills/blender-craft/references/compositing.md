# Compositing and finish

Merged from arjun988's compositing skill and what ran in Blender 5.3. (EL4CTEO has no compositing skill; `rendering.md` and `video-editing.md` cover the rest.)

## Passes

Render a multilayer EXR for archive or relighting, PNG/JPEG for review. Useful passes: Combined, DiffuseColor/Direct/Indirect, GlossDirect/Color,
Volume, Cryptomatte (object, material) for isolating things, and Mist for depth-based grade or fog. Enable only what the comp uses.

## Default beauty stack

```
Combined -> exposure / colour balance -> glare (bloom, subtle) -> lens distortion (subtle) -> vignette (subtle) -> output
```

Grade rules: fix exposure before any creative grade; prefer lift/gamma/gain or colour balance over crushed curves; keep product and skin hues plausible;
compare to the reference side by side. Looks: neutral product (exposure only), cinematic cool (slightly cyan shadows, warm highlights), neon night
(magenta/cyan contrast, controlled bloom), archviz clean (soft contrast, accurate whites).

## Blender 5.x API (differs from most tutorials)

- The compositor tree is `scene.compositing_node_group` (a node group of type `CompositorNodeTree`), not `scene.node_tree`; `scene.use_nodes` is deprecated.
- Socket and property names changed between versions, so set them in `try/except` and print what was skipped.
- The group needs an Image output: add one to `tree.interface` plus a Group Output node, or fall back to a Composite node.

This builds in 5.3 (checked headless: 6 nodes, 5 links; gentle bloom plus an ellipse-mask vignette). Tune the numbers on a real frame:

```python
tree = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
sc.compositing_node_group = tree
rl = tree.nodes.new("CompositorNodeRLayers"); gl = tree.nodes.new("CompositorNodeGlare")
gl.inputs["Type"].default_value = "Bloom"     # 5.x: Type is an input socket (4.x: gl.glare_type = "BLOOM")
for k, v in (("Threshold", 1.6), ("Strength", 0.22), ("Size", 0.55)):
    if k in gl.inputs: gl.inputs[k].default_value = v
tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
el = tree.nodes.new("CompositorNodeEllipseMask"); bl = tree.nodes.new("CompositorNodeBlur")   # soft mask for the vignette
tree.links.new(el.outputs[0], bl.inputs["Image"])
mix = tree.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 0.42
tree.links.new(gl.outputs["Image"], mix.inputs[6]); tree.links.new(bl.outputs[0], mix.inputs[7])
tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
out = tree.nodes.new("NodeGroupOutput"); tree.links.new(mix.outputs[2], out.inputs[0])
sc.render.use_compositing = True
```

Check one frame after adding a comp: glare can lift blacks, and a vignette that is too strong shows as a dark ring on a dark background.

## Delivery

Review stills: PNG sRGB. Archive: multilayer EXR. Web: compressed beauty plus a short MP4. For video and captions without an ffmpeg install, use
`scripts/film_assemble.py` (Blender's sequencer; text strips keep the frames clean).
