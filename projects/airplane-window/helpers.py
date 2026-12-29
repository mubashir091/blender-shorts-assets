
import bpy, math, random
from mathutils import Vector, Euler

def mat(name, col, rough=0.55, emit=0.0, alpha=1.0, metal=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return m

def prim(kind, loc=(0,0,0), scale=(1,1,1), rot=(0,0,0), m=None, name=None, bevel=0.0, parent=None, smooth=True):
    o = bpy.ops.mesh
    if kind == 'cube': o.primitive_cube_add(size=1, location=loc)
    elif kind == 'sphere': o.primitive_uv_sphere_add(radius=0.5, location=loc, segments=32, ring_count=16)
    elif kind == 'cyl': o.primitive_cylinder_add(radius=0.5, depth=1, location=loc, vertices=32)
    elif kind == 'cone': o.primitive_cone_add(radius1=0.5, depth=1, location=loc, vertices=32)
    elif kind == 'plane': o.primitive_plane_add(size=1, location=loc)
    elif kind == 'torus': o.primitive_torus_add(location=loc, major_radius=0.5, minor_radius=0.06)
    ob = bpy.context.active_object
    ob.scale = scale
    ob.rotation_euler = rot
    if name: ob.name = name
    if m: ob.data.materials.append(m)
    if smooth and kind in ('sphere','cyl','cone','torus'):
        bpy.ops.object.shade_smooth()
    if bevel > 0:
        bv = ob.modifiers.new("Bevel", 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    if parent: ob.parent = parent
    return ob

def empty(name, loc=(0,0,0), parent=None, rot=(0,0,0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc; e.rotation_euler = rot
    if parent: e.parent = parent
    return e

def txt(s, loc=(0,0,0), size=0.3, m=None, name=None, extrude=0.0, rot=(math.pi/2,0,0), align='CENTER'):
    cu = bpy.data.curves.new(name or "txt", 'FONT')
    cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude
    ob = bpy.data.objects.new(name or "txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot
    if m: cu.materials.append(m)
    return ob

C = dict(
    white=(0.95,0.95,0.95), black=(0.02,0.02,0.03), teal=(0.05,0.55,0.5), skin=(0.98,0.97,0.95),
    navy=(0.02,0.04,0.12), sky=(0.35,0.62,0.95), cabin=(0.78,0.8,0.84), carpet=(0.12,0.2,0.35),
    seat=(0.12,0.25,0.5), red=(0.9,0.12,0.1), orange=(1.0,0.5,0.1), yellow=(1.0,0.82,0.1),
    green=(0.1,0.8,0.35), blue=(0.15,0.5,1.0), grey=(0.5,0.52,0.56), darkgrey=(0.12,0.13,0.16))

def M(n, rough=0.55, emit=0.0, alpha=1.0, metal=0.0):
    return mat("M_"+n, C[n], rough, emit, alpha, metal)

def make_sam(loc=(0,0,0), prefix="Sam"):
    root = empty(prefix, loc)
    body = prim('cyl', (0,0,0.55), (0.42,0.3,0.6), m=M('teal'), name=prefix+"_Body", parent=root)
    prim('sphere', (0,0,0.25), (0.42,0.3,0.4), m=M('teal'), name=prefix+"_Hip", parent=root)
    prim('sphere', (0,0,0.85), (0.42,0.3,0.3), m=M('teal'), name=prefix+"_Shoulder", parent=root)
    head = empty(prefix+"_HeadPivot", (0,0,1.2), root)
    prim('sphere', (0,0,0.28), (0.62,0.55,0.6), m=M('skin', rough=0.4), name=prefix+"_Head", parent=head)
    prim('sphere', (0,0.02,0.52), (0.58,0.5,0.22), m=M('black'), name=prefix+"_Hair", parent=head)
    eyes = []
    for sx in (-1, 1):
        w = prim('sphere', (sx*0.13,-0.25,0.32), (0.17,0.08,0.2), m=M('white', emit=0.3), name=prefix+"_EyeW", parent=head)
        p = prim('sphere', (sx*0.13,-0.3,0.31), (0.07,0.04,0.09), m=M('black'), name=prefix+"_Pupil", parent=head)
        eyes.append((w,p))
    mouth = prim('sphere', (0,-0.28,0.1), (0.14,0.05,0.04), m=M('black'), name=prefix+"_Mouth", parent=head)
    arms = []
    for sx in (-1, 1):
        sh = empty(prefix+"_ArmPivot", (sx*0.24,0,0.85), root)
        prim('cyl', (0,0,-0.27), (0.07,0.07,0.55), m=M('black'), name=prefix+"_Arm", parent=sh)
        prim('sphere', (0,0,-0.55), (0.13,0.13,0.13), m=M('skin'), name=prefix+"_Hand", parent=sh)
        arms.append(sh)
    legs = []
    for sx in (-1, 1):
        hp = empty(prefix+"_LegPivot", (sx*0.12,0,0.2), root)
        legs.append(hp)
    return dict(root=root, head=head, eyes=eyes, mouth=mouth, arms=arms, legs=legs, body=body)

def seated_legs(sam, pre="Sam"):
    for l in sam['legs']:
        l.rotation_euler = (math.radians(-90),0,0)
        prim('cyl', (0,0,-0.2), (0.09,0.09,0.4), m=M('black'), name=pre+"_Thigh", parent=l)
        knee = empty(pre+"_Knee", (0,0,-0.4), l, rot=(math.radians(90),0,0))
        prim('cyl', (0,0,-0.22), (0.09,0.09,0.44), m=M('black'), name=pre+"_Calf", parent=knee)
        prim('sphere', (0,-0.07,-0.46), (0.17,0.28,0.1), m=M('darkgrey'), name=pre+"_Shoe", parent=knee)

def setup_render(w=720, h=1280, fps=24, samples=24):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.fps = fps
    try: sc.eevee.taa_render_samples = samples
    except Exception: pass
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.media_type = 'VIDEO'
    sc.render.image_settings.file_format = 'FFMPEG'
    sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'MEDIUM'
    sc.render.ffmpeg.audio_codec = 'AAC'; sc.render.ffmpeg.audio_bitrate = 192
