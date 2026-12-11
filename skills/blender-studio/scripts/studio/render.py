"""Approved render settings (see render/settings.md)."""
import os
import time

import bpy

PRESETS = {
    # the user's stated settings: GPU only, 812 samples, noise threshold 0.003, denoise off
    "final": dict(samples=812, threshold=0.003, denoise=False),
    # same samples, looser threshold: accepted for stills when the user complained about hours of rendering. Say so when you use it.
    "speed": dict(samples=812, threshold=0.03, denoise=False),
    # asked for on one social set: every pixel gets all the samples
    "social": dict(samples=1200, threshold=None, denoise=False),
    # look checks only, never delivered
    "preview": dict(samples=48, threshold=0.05, denoise=True),
}


def gpu_only():
    """Cycles on the GPU, never the CPU. Raises when no GPU is found instead of falling back."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == kind]
        if gpus:
            for d in prefs.devices:
                d.use = d.type == kind
            sc.cycles.device = "GPU"
            return kind, [d.name for d in gpus]
    raise RuntimeError("No GPU found. The user's rule is GPU only: not rendering on the CPU.")


def colour(look="Medium High Contrast"):
    """Filmic, Medium High Contrast."""
    vs = bpy.context.scene.view_settings
    vs.view_transform = "Filmic"
    for name in (look, "Filmic - " + look):
        try:
            vs.look = name
            return
        except TypeError:
            pass
    raise RuntimeError(f"Look '{look}' is not available with Filmic in this Blender build.")


def settings(preset="final", animation=False, samples=None, threshold=None):
    """Apply a preset. animation=True adds motion blur (shutter 0.4) and persistent data."""
    p = dict(PRESETS[preset])
    if samples is not None:
        p["samples"] = samples
    if threshold is not None:
        p["threshold"] = threshold
    device = gpu_only()
    colour()
    sc = bpy.context.scene
    cy = sc.cycles
    cy.samples = p["samples"]
    cy.use_adaptive_sampling = p["threshold"] is not None
    if p["threshold"] is not None:
        cy.adaptive_threshold = p["threshold"]
        cy.adaptive_min_samples = 0
    cy.use_denoising = p["denoise"]
    if p["denoise"]:
        cy.denoiser = "OPENIMAGEDENOISE"
    sc.render.use_motion_blur = animation
    if animation:
        sc.render.motion_blur_shutter = 0.4
    sc.render.use_persistent_data = animation
    print("SETTINGS", preset, p, "animation" if animation else "still", device)
    return p


def clear_world_volume(world=None):
    """Unlink a fog volume from the world (it made stills hazy, slow and cutouts opaque). Returns a restore function."""
    world = world or bpy.context.scene.world
    removed = []
    if world and world.node_tree:
        for n in world.node_tree.nodes:
            if n.type == "OUTPUT_WORLD":
                for link in list(n.inputs["Volume"].links):
                    removed.append((link.from_socket, link.to_socket))
                    world.node_tree.links.remove(link)

    def restore():
        for a, b in removed:
            world.node_tree.links.new(a, b)

    return restore


def still(path, camera=None, size=None, skip=True):
    """Render one PNG. Writes <path>.part first and renames, so a crash never leaves a half image.
    skip=True keeps an existing finished file (resumable batches). To re-render, move the old file aside."""
    sc = bpy.context.scene
    path = os.path.abspath(path)
    if not path.lower().endswith(".png"):
        path += ".png"
    if skip and os.path.exists(path) and os.path.getsize(path) > 0:
        print("SKIP exists", path, flush=True)
        return None
    if camera:
        sc.camera = camera
    if size:
        sc.render.resolution_x, sc.render.resolution_y = size
        sc.render.resolution_percentage = 100
    img = sc.render.image_settings
    img.file_format = "PNG"
    img.color_mode = "RGBA" if sc.render.film_transparent else "RGB"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old_path, old_ext = sc.render.filepath, sc.render.use_file_extension
    sc.render.use_file_extension = False
    sc.render.filepath = path + ".part"
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(path + ".part", path)
    sc.render.filepath, sc.render.use_file_extension = old_path, old_ext
    seconds = round(time.time() - t0, 1)
    print("RENDERED", path, seconds, "s", flush=True)
    return seconds
