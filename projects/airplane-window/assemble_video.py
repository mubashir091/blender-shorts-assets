
import bpy, os, sys, glob
base = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else os.path.join(base, "Airplane_Window_Short.mp4")
files = sorted(glob.glob(os.path.join(base, "frames", "f_*.png")))
n = len(files)
print("frames found:", n)
bpy.ops.wm.read_homefile(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24
sc.render.resolution_x = 540; sc.render.resolution_y = 960
sc.frame_start = 1; sc.frame_end = n
sc.sequence_editor_create()
se = sc.sequence_editor
strips = se.strips if hasattr(se, "strips") else se.sequences
st = strips.new_image("Frames", files[0], 1, 1)
for f in files[1:]:
    st.elements.append(os.path.basename(f))
snd = strips.new_sound("Voice", os.path.join(base, "voice.wav"), 2, 1)
sc.render.image_settings.media_type = 'VIDEO'
sc.render.image_settings.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
sc.render.ffmpeg.constant_rate_factor = 'HIGH'
sc.render.ffmpeg.audio_codec = 'AAC'; sc.render.ffmpeg.audio_bitrate = 192
sc.render.filepath = out
bpy.ops.render.render(animation=True)
print("DONE ->", out)
