"""Runs the real panel in a real Blender window and saves its own screenshots at every state."""
import os,sys,json,time,importlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import setup_gpu; from bpy_extras.view3d_utils import location_3d_to_region_2d as l2r
OUT=H+'/../ui/'; s=bpy.context.scene; c=s.camera; wm=bpy.context.window_manager; st=wm.claude2blender; O=bpy.data.objects
pf=bpy.context.preferences; pf.system.use_online_access=True; pf.view.ui_scale=1.12; pf.view.show_splash=False; pf.view.show_statusbar_stats=False
m=[x.module for x in pf.addons if 'claude2blender' in x.module][0]; cli=importlib.import_module(m+'.claude_cli')
setup_gpu.gpu(s); s.cycles.preview_samples=160; s.cycles.use_preview_denoising=True; s.cycles.preview_denoiser='OPENIMAGEDENOISE'
lamp=opal(); lamp.default_value=1.6
T=Vector((0,0,.132)); P=sph(T,.915,0,5); c.rotation_mode='XYZ'; c.location=P; c.rotation_euler=(T-P).to_track_quat('-Z','Y').to_euler(); c.data.lens=75; c.data.passepartout_alpha=.82
for o in O: o.select_set(o.name in('Foot','Body','Dimmer','Diffuser','Post','Shade','Cap'))
bpy.context.view_layer.objects.active=O['Body']; st.modes={'COMPOSITION'}; st.prompt='Exploded view, even gaps'
log=[]; W=lambda: wm.windows[0]
def area_(): return max((a for a in W().screen.areas if a.type=='VIEW_3D'),key=lambda a:a.width*a.height)
def rg(t): return [r for r in area_().regions if r.type==t][0]
def ov(): return bpy.context.temp_override(window=W(),screen=W().screen,area=area_(),region=rg('WINDOW'))
def shot(n):
    a=area_(); r=rg('WINDOW'); sp=a.spaces.active; fr=[c.matrix_world@v for v in c.data.view_frame(scene=s)]
    q=[l2r(r,sp.region_3d,v) for v in fr]; u=rg('UI')
    with ov(): bpy.ops.screen.screenshot(filepath=OUT+n+'.png')
    log.append(dict(name=n,win=[W().width,W().height],region=[r.x,r.y,r.width,r.height],ui=[u.x,u.y,u.width,u.height],frame=[[r.x+p.x,r.y+p.y] for p in q],status=st.status,gen=[st.gen_status,st.gen_outcome,st.gen_title,st.gen_detail],
      z={n_:round(O[n_].location.z,5) for n_ in('Dimmer','Diffuser','Post','Shade','Cap')},cam=[list(c.location),list(c.rotation_euler),c.data.lens]))
    json.dump(log,open(OUT+'log.json','w'),indent=1); print('SHOT',n,flush=True)
def place_cam():
    """Blender refreshes view matrices on redraw, so adjust, wait for a redraw, measure."""
    r=rg('WINDOW'); R=area_().spaces.active.region_3d; vw=rg('UI').x-r.x; fz=lambda z:(math.sqrt(2)+z/50)**2/4
    def fr():
        q=[l2r(r,R,c.matrix_world@v) for v in c.data.view_frame(scene=s)]; xs=[p.x for p in q]; ys=[p.y for p in q]
        return min(xs),max(xs),min(ys),max(ys)
    def wait(): area_().tag_redraw(); return .6
    R.view_camera_offset=(0,0); R.view_camera_zoom=0; yield wait()
    for _ in range(3):
        a=fr(); k=fz(R.view_camera_zoom)*vw*.97/(a[1]-a[0]); R.view_camera_zoom=(math.sqrt(4*k)-math.sqrt(2))*50; yield wait()
    for _ in range(4):
        a=fr(); R.view_camera_offset[0]+=.05; R.view_camera_offset[1]+=.05; yield wait()
        b=fr(); kx=(b[0]-a[0])/.05; ky=(b[2]-a[2])/.05
        R.view_camera_offset[0]+=(vw/2-(b[0]+b[1])/2)/kx; R.view_camera_offset[1]+=((r.height-110)/2-(b[2]+b[3])/2)/ky; yield wait()
    print('FRAME',fr(),vw,r.height,flush=True)
def scroll(n):
    with bpy.context.temp_override(window=W(),screen=W().screen,area=area_(),region=rg('UI')):
        for _ in range(abs(n)): (bpy.ops.view2d.scroll_down if n>0 else bpy.ops.view2d.scroll_up)(deltay=40)
def seq():
    yield 1.5
    with ov(): bpy.ops.screen.screen_full_area(use_hide_panels=False)
    yield 1.5
    a=area_(); sp=a.spaces.active; sp.show_region_ui=True; sp.show_region_toolbar=False; sp.overlay.show_overlays=False; sp.show_gizmo=False; sp.region_3d.view_perspective='CAMERA'
    yield 1
    rg('UI').active_panel_category='Claude'; sp.shading.type='RENDERED'
    yield from place_cam()
    yield 45
    shot('01_ready')
    with ov(): bpy.ops.claude2blender.generate()
    yield 6
    shot('02_processing'); n=0
    while cli.busy() and n<200: n+=1; yield 2
    yield 30
    shot('03_staged')
    with ov(): bpy.ops.claude2blender.preview_proposal()
    sp=area_().spaces.active; sp.shading.type='RENDERED'
    yield 45
    shot('04_preview'); scroll(12)
    yield 2
    shot('04b_preview')
    for i,(n,lab) in enumerate((('05_original','ORIGINAL'),('06_proposed','PROPOSED'))):
        with ov(): bpy.ops.claude2blender.compare_preview(show_original=(lab=='ORIGINAL'))
        yield 45
        shot(n)
    with ov(): bpy.ops.claude2blender.apply_proposal()
    yield 1
    area_().spaces.active.shading.type='RENDERED'
    yield 45
    shot('07_applied'); bpy.ops.wm.save_as_mainfile(filepath=BL+'/ui_exploded.blend',copy=True)
    yield 1
    bpy.ops.wm.quit_blender()
G=seq()
def tick():
    try: return next(G)
    except StopIteration: return None
    except Exception:
        import traceback; traceback.print_exc(); shot('err'); bpy.ops.wm.quit_blender()
bpy.app.timers.register(tick,first_interval=2)
