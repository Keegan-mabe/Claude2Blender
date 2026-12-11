"""blender -b -P encode.py -- frames_dir sound.wav out.mp4"""
import bpy,sys,os
d,snd,o=sys.argv[sys.argv.index('--')+1:]; s=bpy.context.scene; fs=sorted(x for x in os.listdir(d) if x.endswith('.png') and x[:4].isdigit())
se=s.sequence_editor_create(); st=se.sequences.new_image('v',os.path.join(d,fs[0]),1,1)
for f in fs[1:]: st.elements.append(f)
se.sequences.new_sound('a',snd,2,1); s.frame_start=1; s.frame_end=len(fs)
s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.sequencer_colorspace_settings.name='sRGB'; s.display_settings.display_device='sRGB'
r=s.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1350,100; r.fps=30; r.use_sequencer=True; r.dither_intensity=0
r.image_settings.file_format='FFMPEG'; f=r.ffmpeg; f.format='MPEG4'; f.codec='H264'; f.constant_rate_factor='HIGH'; f.ffmpeg_preset='BEST'; f.gopsize=30; f.audio_codec='AAC'; f.audio_bitrate=256; f.audio_mixrate=48000
r.filepath=o; bpy.ops.render.render(animation=True); print('ENCODED',len(fs))
