import bpy
def gpu(scene,samples=96,res=(1080,1350),pct=100):
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=(d.type=='METAL')
    scene.render.engine='CYCLES'; c=scene.cycles; c.device='GPU'
    c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.015
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True
    c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'
    c.max_bounces=14; c.transmission_bounces=12; c.transparent_max_bounces=12; c.glossy_bounces=6; c.diffuse_bounces=4
    c.sample_clamp_indirect=6; c.blur_glossy=.4; c.caustics_refractive=False; c.caustics_reflective=False
    scene.render.use_persistent_data=True
    r=scene.render; r.resolution_x,r.resolution_y=res; r.resolution_percentage=pct; r.fps=30
    r.image_settings.file_format='PNG'; r.image_settings.color_depth='8'
    scene.view_settings.view_transform='AgX'
