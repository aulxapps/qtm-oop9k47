"""Procedural 3D 'Plop' mascot for Poop Machine, built and rendered with Blender (bpy) only.

Usage: python3 plop.py <out.png> [expression] [size] [samples] [yaw_degrees]
expressions: wink, happy, surprised, sleepy, giggle
"""
import bpy, bmesh, math, sys, addon_utils
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/plop.png"
EXPR = sys.argv[2] if len(sys.argv) > 2 else "wink"
SIZE = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
SAMPLES = int(sys.argv[4]) if len(sys.argv) > 4 else 96
YAW = float(sys.argv[5]) if len(sys.argv) > 5 else -18.0

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("cycles", default_set=True)
scene = bpy.context.scene


def hexcol(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)


def material(name, color, rough=0.45, sss=0.0, coat=0.0, emit=None, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexcol(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.4, 0.25, 0.15)
        b.inputs["Subsurface Scale"].default_value = 0.15
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    if emit:
        b.inputs["Emission Color"].default_value = hexcol(emit)
        b.inputs["Emission Strength"].default_value = 1.0
    return m


def smooth(obj, levels=2):
    for p in obj.data.polygons:
        p.use_smooth = True
    mod = obj.modifiers.new("sub", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    return obj


def sphere(name, loc, scale, mat, segs=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def tube(name, pts, radius, mat, taper=None, res=24):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 8
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        w = taper[i] if taper else 1.0
        sp.points[i].co = (p[0], p[1], p[2], 1)
        sp.points[i].radius = w
    sp.order_u = min(4, len(pts))
    sp.use_endpoint_u = True
    sp.resolution_u = res
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


# ---------- materials (Poop Machine palette) ----------
M_BODY = material("caramel", "#93552B", rough=0.38, sss=0.25, coat=0.55)
M_BODY_LIGHT = material("caramel_light", "#C4844A", rough=0.4, sss=0.25, coat=0.5)
M_WHITE = material("eye_white", "#FFFFFF", rough=0.12, coat=1.0)
M_IRIS = material("iris", "#3A2A4A", rough=0.15, coat=1.0)
M_SHINE = material("shine", "#FFFFFF", rough=0.1, emit="#FFFFFF")
M_MOUTH = material("mouth", "#5C1E2C", rough=0.55)
M_TONGUE = material("tongue", "#FF8FA0", rough=0.35, sss=0.3)
M_CHEEK = material("cheek", "#FF9FB0", rough=0.6, sss=0.4)
M_FLOOR = material("floor", "#FFF6E8", rough=0.85, spec=0.2)
M_BACK = material("backdrop", "#E6F2FF", rough=0.9, spec=0.1)
M_LID = material("lid", "#A9692F", rough=0.4, sss=0.2, coat=0.4)

# ---------- body: a soft swirl built from a tapering spiral tube ----------
turns, n = 2.9, 120
pts, tap = [], []
for i in range(n + 1):
    t = i / n
    ang = t * turns * 2 * math.pi + math.pi * 0.5
    r = 0.86 * (1 - t) ** 0.85 + 0.04
    z = 0.55 + 2.0 * (t ** 0.9)
    pts.append((r * math.cos(ang), r * math.sin(ang), z))
    tap.append(0.56 * (1 - t) ** 0.6 + 0.12)
body = tube("swirl", pts, 0.9, M_BODY, taper=tap, res=6)
bpy.context.view_layer.objects.active = body
body.select_set(True)
bpy.ops.object.convert(target="MESH")
body = bpy.context.object
smooth(body, 1)
core = sphere("core", (0, 0, 1.05), (0.95, 0.9, 0.95), M_BODY)
smooth(core, 1)
# tip curl
tip = tube("tip", [(0.0, 0.0, 2.4), (0.02, -0.02, 2.66), (0.18, -0.04, 2.82), (0.34, -0.02, 2.78), (0.38, 0.0, 2.64)], 0.15, M_BODY,
           taper=[1.0, 0.85, 0.65, 0.45, 0.3])
# soft highlights (lighter swirl sheen)

# ---------- face: every feature snapped to the real body surface ----------
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
TREES = [BVHTree.FromObject(o, dg) for o in (body, core)]  # snapshot of the body surface only


def surf(x, z, out=0.0):
    best = None
    for tr in TREES:
        loc, nor, idx, d = tr.ray_cast(Vector((x, -6, z)), Vector((0, 1, 0)))
        if loc is not None and (best is None or d < best[2]):
            best = (loc, nor, d)
    if best is None:
        return Vector((x, -1.4, z)), Vector((0, -1, 0))
    nor = best[1].normalized()
    return best[0] + nor * out, nor


def place(name, x, z, scale, mat, out=0.0, sink=0.0):
    p, nrm = surf(x, z, out)
    p = p - nrm * sink
    o = sphere(name, p, scale, mat)
    o.rotation_euler = nrm.to_track_quat("-Y", "Z").to_euler()
    return o


eye_z = 1.3
eye_dx = 0.36


def open_eye(x, look=(0.03, -0.02), big=1.0):
    place("eyeW", x, eye_z, (0.27 * big, 0.16, 0.31 * big), M_WHITE, sink=0.05)
    place("iris", x + look[0], eye_z + look[1], (0.17 * big, 0.06, 0.19 * big), M_IRIS, out=0.08)
    place("shine1", x + 0.07, eye_z + 0.09, (0.055, 0.02, 0.06), M_SHINE, out=0.13)
    place("shine2", x - 0.06, eye_z - 0.08, (0.025, 0.01, 0.025), M_SHINE, out=0.13)


def closed_eye(x, smile=True):
    s_ = 1 if smile else -1
    pts = []
    for dx, dz in ((-0.2, -0.03 * s_), (0, 0.11 * s_), (0.2, -0.03 * s_)):
        p, nrm = surf(x + dx, eye_z + dz, 0.03)
        pts.append(tuple(p))
    tube("lid", pts, 0.04, M_IRIS)


def mouth(kind):
    if kind == "open":
        m = place("mouth", 0, 0.86, (0.3, 0.16, 0.22), M_MOUTH, sink=0.09)
        p, nrm = surf(0, 1.0, 0.0)
        cutter = sphere("cut", p, (0.46, 0.5, 0.17), M_MOUTH)
        b = m.modifiers.new("cut", "BOOLEAN")
        b.object = cutter
        b.operation = "DIFFERENCE"
        cutter.hide_render = True
        cutter.hide_viewport = True
        place("tongue", 0.05, 0.76, (0.14, 0.06, 0.08), M_TONGUE, out=-0.03)
    elif kind == "o":
        place("mouth", 0, 0.8, (0.13, 0.08, 0.16), M_MOUTH, sink=0.02)
    elif kind == "smile":
        pts = [tuple(surf(dx, z, 0.02)[0]) for dx, z in ((-0.22, 0.9), (0, 0.76), (0.22, 0.9))]
        tube("smile", pts, 0.04, M_MOUTH)


def cheeks():
    for x in (-0.66, 0.66):
        place("cheek", x, 1.02, (0.16, 0.05, 0.1), M_CHEEK, sink=0.02)


if EXPR == "wink":
    open_eye(-eye_dx)
    closed_eye(eye_dx)
    mouth("open")
elif EXPR == "happy":
    open_eye(-eye_dx)
    open_eye(eye_dx)
    mouth("open")
elif EXPR == "surprised":
    open_eye(-eye_dx, look=(0, 0), big=1.18)
    open_eye(eye_dx, look=(0, 0), big=1.18)
    mouth("o")
elif EXPR == "sleepy":
    closed_eye(-eye_dx, smile=False)
    closed_eye(eye_dx, smile=False)
    mouth("smile")
elif EXPR == "giggle":
    closed_eye(-eye_dx)
    closed_eye(eye_dx)
    mouth("open")
cheeks()

# little arms waving
tube("armL", [(-1.1, -0.35, 0.95), (-1.38, -0.45, 1.12), (-1.48, -0.5, 1.38)], 0.15, M_BODY, taper=[1, 0.95, 0.9])
sphere("handL", (-1.5, -0.52, 1.46), (0.21, 0.2, 0.21), M_BODY)
tube("armR", [(1.1, -0.35, 0.85), (1.34, -0.47, 0.72), (1.46, -0.52, 0.68)], 0.15, M_BODY, taper=[1, 0.95, 0.9])
sphere("handR", (1.52, -0.54, 0.68), (0.21, 0.2, 0.21), M_BODY)
# little feet
sphere("footL", (-0.42, -0.62, 0.3), (0.27, 0.32, 0.17), M_BODY)
sphere("footR", (0.42, -0.62, 0.3), (0.27, 0.32, 0.17), M_BODY)

# ---------- studio: cyclorama, soft 3-point light ----------
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
floor = bpy.context.object
floor.data.materials.append(M_FLOOR)
bm = bmesh.new()
# curved backdrop sweep
verts = []
for i in range(25):
    a = i / 24 * (math.pi / 2)
    y = 4 + 3 * math.sin(a)
    z = 3 - 3 * math.cos(a)
    verts.append((y, z))
me = bpy.data.meshes.new("sweep")
coords, faces = [], []
for i, (y, z) in enumerate(verts):
    coords += [(-20, y, z), (20, y, z)]
for i in range(len(verts) - 1):
    faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
coords += [(-20, 7, 3), (20, 7, 3), (20, 7, 20), (-20, 7, 20)]
k = len(coords) - 4
faces.append((k, k + 1, k + 2, k + 3))
me.from_pydata(coords, [], faces)
sw = bpy.data.objects.new("sweep", me)
bpy.context.collection.objects.link(sw)
sw.data.materials.append(M_BACK)
for p in sw.data.polygons:
    p.use_smooth = True


def area(name, loc, energy, size, color="#FFFFFF"):
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.data.energy = energy
    L.data.size = size
    L.data.color = hexcol(color)[:3]
    direction = Vector((0, 0, 1.1)) - Vector(loc)
    L.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return L


area("key", (-3.5, -4.5, 5.0), 900, 4.0, "#FFF4E6")
area("fill", (4.5, -3.5, 2.5), 300, 5.0, "#E6F0FF")
area("rim", (2.5, 4.0, 4.5), 650, 2.5, "#FFE9F2")

world = bpy.data.worlds.new("world")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = hexcol("#EAF4FF")
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
scene.world = world

# ---------- camera ----------
yaw = math.radians(YAW)
dist = 7.2
cam_loc = Vector((dist * math.sin(yaw), -dist * math.cos(yaw), 2.3))
bpy.ops.object.camera_add(location=cam_loc)
cam = bpy.context.object
target = Vector((0, 0, 1.4))
cam.rotation_euler = (target - cam_loc).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 58
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = (target - cam_loc).length
cam.data.dof.aperture_fstop = 5.6
scene.camera = cam

# ---------- render ----------
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.render.resolution_x = SIZE
scene.render.resolution_y = SIZE
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.film_transparent = False
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("rendered", OUT)
