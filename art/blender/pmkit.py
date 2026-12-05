"""OOPSY Blender toolkit (formerly Poop Machine): palette, materials, shape helpers, reusable characters and props.

Everything is procedural (no downloaded assets), so all art is original and free to use.
"""
import bpy, bmesh, math, random, addon_utils
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree

PALETTE = {
    "cream": "#FFF6E8", "white": "#FFFFFF", "sky": "#BFE3FA", "mint": "#A7E3C0", "peach": "#FFC9A8",
    "lavender": "#C9B6FF", "lemon": "#FFE08A", "pink": "#FFB3C1", "coral": "#FF9F86", "caramel": "#93552B",
    "plum": "#3A2A4A", "grass": "#9FDDA8", "grass2": "#BEEBC2", "leaf": "#7CCB8A", "trunk": "#C8936A",
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("cycles", default_set=True)
    return bpy.context.scene


def lin(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)


_MATS = {}


def mat(color, rough=0.45, sss=0.0, coat=0.0, emit=0.0, spec=0.5, name=None):
    key = (color, rough, sss, coat, emit, spec)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name or f"m_{color}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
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
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = emit
    _MATS[key] = m
    return m


def toy(color):  # soft plastic toy look
    return mat(color, rough=0.32, sss=0.08, coat=0.45)


def clay(color):  # matte clay look for scenery
    return mat(color, rough=0.7, sss=0.05, spec=0.35)


def _finish(o, m, smooth=True):
    if m:
        o.data.materials.append(m)
    if smooth and o.type == "MESH":
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def sphere(loc, scale, m, segs=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, location=loc)
    o = bpy.context.object
    o.scale = scale if hasattr(scale, "__len__") else (scale, scale, scale)
    return _finish(o, m)


def box(loc, size, m, bevel=0.08, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width = bevel
        b.segments = 4
        b.limit_method = "NONE"
    return _finish(o, m, smooth=False)


def cyl(loc, r, depth, m, rot=(0, 0, 0), verts=48, bevel=0.03):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width = bevel
        b.segments = 3
        b.limit_method = "ANGLE"
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    return _finish(o, m, smooth=False)


def cone(loc, r1, r2, depth, m, rot=(0, 0, 0), verts=48):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    return _finish(bpy.context.object, m)


def torus(loc, R, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=64, minor_segments=16)
    return _finish(bpy.context.object, m)


def tube(pts, radius, m, taper=None, res=12):
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p[0], p[1], p[2], 1)
        sp.points[i].radius = taper[i] if taper else 1.0
    sp.order_u = min(4, len(pts))
    sp.use_endpoint_u = True
    sp.resolution_u = res
    o = bpy.data.objects.new("tube", cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def group(objs, loc=(0, 0, 0), scale=1.0, rot_z=0.0, name="group"):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    for o in objs:
        o.parent = e
    e.location = loc
    e.scale = (scale, scale, scale)
    e.rotation_euler = (0, 0, rot_z)
    return e


class Collector:
    """Remembers every object created inside a `with` block, so a builder can group them."""

    def __enter__(self):
        self.before = set(bpy.data.objects)
        return self

    def __exit__(self, *a):
        self.objs = [o for o in bpy.data.objects if o not in self.before and o.parent is None]


# ------------------------------------------------------------------ characters
def build_plop(loc=(0, 0, 0), scale=1.0, expr="wink", rot_z=0.0):
    """The poop mascot. Built at the origin, face snapped to the body, then grouped and placed."""
    body_m = mat("#93552B", rough=0.38, sss=0.25, coat=0.55)
    white, iris = mat("#FFFFFF", rough=0.12, coat=1.0), mat("#3A2A4A", rough=0.15, coat=1.0)
    shine = mat("#FFFFFF", rough=0.1, emit=1.0)
    mouth_m, tongue_m, cheek_m = mat("#5C1E2C", rough=0.55), mat("#FF8FA0", rough=0.35, sss=0.3), mat("#FF9FB0", rough=0.6, sss=0.4)
    with Collector() as c:
        n, turns = 120, 2.9
        pts, tap = [], []
        for i in range(n + 1):
            t = i / n
            a = t * turns * 2 * math.pi + math.pi * 0.5
            r = 0.86 * (1 - t) ** 0.85 + 0.04
            pts.append((r * math.cos(a), r * math.sin(a), 0.55 + 2.0 * t ** 0.9))
            tap.append(0.56 * (1 - t) ** 0.6 + 0.12)
        body = tube(pts, 0.9, body_m, taper=tap, res=6)
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = body
        body.select_set(True)
        bpy.ops.object.convert(target="MESH")
        body = bpy.context.object
        for p in body.data.polygons:
            p.use_smooth = True
        body.modifiers.new("sub", "SUBSURF").levels = 1
        core = sphere((0, 0, 1.05), (0.95, 0.9, 0.95), body_m)
        core.modifiers.new("sub", "SUBSURF").levels = 1
        tube([(0, 0, 2.4), (0.02, -0.02, 2.66), (0.18, -0.04, 2.82), (0.34, -0.02, 2.78), (0.38, 0, 2.64)], 0.15, body_m,
             taper=[1, 0.85, 0.65, 0.45, 0.3])
        dg = bpy.context.evaluated_depsgraph_get()
        trees = [BVHTree.FromObject(o, dg) for o in (body, core)]

        def surf(x, z, out=0.0):
            best = None
            for tr in trees:
                p, nr, _, d = tr.ray_cast(Vector((x, -6, z)), Vector((0, 1, 0)))
                if p is not None and (best is None or d < best[2]):
                    best = (p, nr.normalized(), d)
            if best is None:
                return Vector((x, -1.4, z)), Vector((0, -1, 0))
            return best[0] + best[1] * out, best[1]

        def place(x, z, sc, m, out=0.0, sink=0.0):
            p, nr = surf(x, z, out)
            o = sphere(p - nr * sink, sc, m)
            o.rotation_euler = nr.to_track_quat("-Y", "Z").to_euler()
            return o

        ez, edx = 1.3, 0.36

        def open_eye(x, big=1.0, look=(0.03, -0.02)):
            place(x, ez, (0.27 * big, 0.16, 0.31 * big), white, sink=0.05)
            place(x + look[0], ez + look[1], (0.17 * big, 0.06, 0.19 * big), iris, out=0.08)
            place(x + 0.07, ez + 0.09, (0.055, 0.02, 0.06), shine, out=0.13)
            place(x - 0.06, ez - 0.08, (0.025, 0.01, 0.025), shine, out=0.13)

        def closed_eye(x, smile=True):
            s = 1 if smile else -1
            tube([tuple(surf(x + dx, ez + dz, 0.03)[0]) for dx, dz in ((-0.2, -0.03 * s), (0, 0.11 * s), (0.2, -0.03 * s))], 0.04, iris)

        def grin():
            m = place(0, 0.86, (0.3, 0.16, 0.22), mouth_m, sink=0.09)
            p, _ = surf(0, 1.0)
            cutter = sphere(p, (0.46, 0.5, 0.17), mouth_m)
            b = m.modifiers.new("cut", "BOOLEAN")
            b.object = cutter
            b.operation = "DIFFERENCE"
            cutter.hide_render = cutter.hide_viewport = True
            place(0.05, 0.76, (0.14, 0.06, 0.08), tongue_m, out=-0.03)

        if expr in ("wink", "happy"):
            open_eye(-edx)
            open_eye(edx) if expr == "happy" else closed_eye(edx)
            grin()
        elif expr == "surprised":
            open_eye(-edx, 1.18, (0, 0))
            open_eye(edx, 1.18, (0, 0))
            place(0, 0.8, (0.13, 0.08, 0.16), mouth_m, sink=0.02)
        elif expr == "giggle":
            closed_eye(-edx)
            closed_eye(edx)
            grin()
        elif expr == "sleepy":
            closed_eye(-edx, False)
            closed_eye(edx, False)
            tube([tuple(surf(dx, z, 0.02)[0]) for dx, z in ((-0.22, 0.9), (0, 0.76), (0.22, 0.9))], 0.04, mouth_m)
        for x in (-0.66, 0.66):
            place(x, 1.02, (0.16, 0.05, 0.1), cheek_m, sink=0.02)
        tube([(-1.1, -0.35, 0.95), (-1.38, -0.45, 1.12), (-1.48, -0.5, 1.38)], 0.15, body_m, taper=[1, 0.95, 0.9])
        sphere((-1.5, -0.52, 1.46), (0.21, 0.2, 0.21), body_m)
        tube([(1.1, -0.35, 0.85), (1.34, -0.47, 0.72), (1.46, -0.52, 0.68)], 0.15, body_m, taper=[1, 0.95, 0.9])
        sphere((1.52, -0.54, 0.68), (0.21, 0.2, 0.21), body_m)
        sphere((-0.42, -0.62, 0.3), (0.27, 0.32, 0.17), body_m)
        sphere((0.42, -0.62, 0.3), (0.27, 0.32, 0.17), body_m)
    return group(c.objs, loc, scale, rot_z, "plop")


# ------------------------------------------------------------------ scenery props
def tree(loc, scale=1.0, leaf="#8AD39A", seed=0):
    rnd = random.Random(seed)
    with Collector() as c:
        cyl((0, 0, 0.6), 0.16, 1.2, clay("#C8936A"))
        for i in range(5):
            a = i / 5 * math.tau + rnd.random()
            sphere((0.35 * math.cos(a), 0.35 * math.sin(a), 1.45 + rnd.random() * 0.3), 0.55 + rnd.random() * 0.15, clay(leaf))
        sphere((0, 0, 1.95), 0.6, clay(leaf))
    return group(c.objs, loc, scale)


def cloud(loc, scale=1.0, seed=0):
    rnd = random.Random(seed)
    m = mat("#FFFFFF", rough=0.9, sss=0.3, spec=0.1)
    with Collector() as c:
        for i in range(6):
            sphere(((i - 2.5) * 0.45, rnd.uniform(-0.15, 0.15), rnd.uniform(0, 0.35) + (0.25 if 1 < i < 4 else 0)),
                   (0.55 + rnd.random() * 0.25, 0.45, 0.45 + rnd.random() * 0.2), m)
    return group(c.objs, loc, scale)


def flower(loc, petal="#FFB3C1", scale=1.0):
    with Collector() as c:
        cyl((0, 0, 0.25), 0.025, 0.5, clay("#6DBF7B"), bevel=0)
        for i in range(5):
            a = i / 5 * math.tau
            sphere((0.1 * math.cos(a), 0.1 * math.sin(a) - 0.02, 0.52), (0.08, 0.05, 0.08), toy(petal))
        sphere((0, -0.03, 0.52), 0.06, toy("#FFE08A"))
    return group(c.objs, loc, scale)


def letter_block(loc, ch, color, scale=1.0, rot_z=0.0):
    with Collector() as c:
        box((0, 0, 0.3), (0.6, 0.6, 0.6), toy(color), bevel=0.08)
        bpy.ops.object.text_add(location=(0, -0.31, 0.3), rotation=(math.pi / 2, 0, 0))
        t = bpy.context.object
        t.data.body = ch
        t.data.align_x = "CENTER"
        t.data.align_y = "CENTER"
        t.data.size = 0.45
        t.data.extrude = 0.03
        t.data.materials.append(toy("#FFFFFF"))
    return group(c.objs, loc, scale, rot_z)


def studio_world(color="#EAF4FF", strength=0.7):
    w = bpy.data.worlds.new("world")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = lin(color)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = strength
    bpy.context.scene.world = w


def area_light(loc, target, energy, size, color="#FFFFFF"):
    bpy.ops.object.light_add(type="AREA", location=loc)
    L = bpy.context.object
    L.data.energy, L.data.size, L.data.color = energy, size, lin(color)[:3]
    L.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return L


def sun(direction_euler, energy=3.0, color="#FFF2DE", angle=8.0):
    bpy.ops.object.light_add(type="SUN")
    L = bpy.context.object
    L.data.energy, L.data.color, L.data.angle = energy, lin(color)[:3], math.radians(angle)
    L.rotation_euler = direction_euler
    return L


def camera(loc, target, lens=50, fstop=None):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    if fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (Vector(target) - Vector(loc)).length
        cam.data.dof.aperture_fstop = fstop
    bpy.context.scene.camera = cam
    return cam


def render(path, w, h, samples=64):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = w, h
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
