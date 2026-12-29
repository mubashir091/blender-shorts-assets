
import bpy, os, json, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
base = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(base, "assets_for_claude"); os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.image_settings.media_type = 'IMAGE'; sc.render.image_settings.file_format = 'PNG'
sc.render.resolution_x = 1296; sc.render.resolution_y = 2304
sc.eevee.taa_render_samples = 16
for o in bpy.data.objects:
    if o.animation_data: o.animation_data_clear()
for o in bpy.data.objects:
    if o.name.startswith(("Sam","Cap","Ov")): o.hide_render = True
sc.frame_set(1)
cd = bpy.data.cameras.new("AssetCam"); cd.lens = 30; cd.sensor_fit = 'VERTICAL'; cd.clip_end = 500
cam = bpy.data.objects.new("AssetCam", cd); sc.collection.objects.link(cam); sc.camera = cam
EX = 100
shots = {
 "cabin_wide":         ((1.3,-2.3,1.75), (-0.9,0,1.6)),
 "cabin_sam_close":    ((0.1,-1.7,1.85), (-0.9,0,1.75)),
 "cabin_macro_hole":   ((-0.8,0,1.40), (-1.51,0,1.38)),
 "cabin_macro_window": ((-0.6,0,1.6), (-1.5,0,1.65)),
 "exterior_plane_a":   ((EX+7.5,-9,1.0), (EX,-1,0)),
 "exterior_plane_b":   ((EX+6.5,-6,0.8), (EX,-2.5,0)),
}
pts = {"sam_head": Vector((-0.85,0,1.78)), "sam_hip": Vector((-0.85,0,0.55)), "hole": Vector((-1.51,0,1.38)), "window_center": Vector((-1.5,0,1.75))}
proj = {}
for name,(p,t) in shots.items():
    cam.location = p
    cam.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.update()
    info = {}
    right = cam.matrix_world.to_quaternion() @ Vector((1,0,0))
    for k,v in pts.items():
        a = world_to_camera_view(sc, cam, v); b = world_to_camera_view(sc, cam, v + right*0.3)
        info[k] = {"x": round(a.x,4), "y_from_bottom": round(a.y,4), "radius_x_per_0.3m": round(abs(b.x-a.x),4)}
    proj[name] = info
    sc.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)
json.dump(proj, open(os.path.join(out, "projections.json"), "w"), indent=1)
print("ALL DONE")
