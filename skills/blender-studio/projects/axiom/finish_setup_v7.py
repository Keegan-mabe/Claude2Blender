# --setup for finish_shot.py on 5B_v7_product.blend: the studio still state from stills_v7_render.py
# (V7S_Studio lights at their saved energies, dust on, 5B_World, sweep, final samples). Shot exposure
# is the scene's "expo" minus 0.35 (the hero was "too bright"). CAMERA is set by finish_shot.py.
sc = bpy.context.scene
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"; prefs.get_devices()
for d in prefs.devices: d.use = (d.type == "OPTIX")
sc.cycles.device = "GPU"
for n in ("V7S_Brand", "V7S_R1", "V7S_R2", "V7S_R3", "V7S_R4", "V7S_R5"):
    if n in bpy.data.collections: bpy.data.collections[n].hide_render = True
bpy.data.collections["V7S_Studio"].hide_render = False
for n, e in dict(sc["lights"]).items(): bpy.data.objects[n].data.energy = e
bpy.data.objects["5B_DustMotes"].hide_render = False
sc.world = bpy.data.worlds["5B_World"]; sc.render.film_transparent = False
sc.view_settings.exposure = sc["expo"] - 0.35
sw = bpy.data.objects["5B_Sweep"]; sw.hide_render = False; sw.is_shadow_catcher = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
sc.cycles.samples = 812; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.003
sc.cycles.use_denoising = False
