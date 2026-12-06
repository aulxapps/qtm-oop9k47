"""Original procedural Blender 4.3 candidate sprites; no external assets.

Renders the Ultimate Poop Machine hopper lid, its eight-frame chomp clip, and
the flush handle.  Every visible pixel comes from geometry/materials defined in
this file.  Pillow is used only to place the transparent Blender renders on the
exact game canvases with the required clear margin/anchor.
"""
import bpy
import hashlib
import json
import math
import os
import shutil
import tempfile
from mathutils import Vector
from PIL import Image

OUT = os.environ.get("UPM_RENDER_OUT", "art/review/flagships/ultimatePoopMachine")
os.makedirs(OUT, exist_ok=True)


def material(name, colour, metallic=0.0, roughness=0.27):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour, 1.0)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*colour, 1.0)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Coat Weight"].default_value = 0.35
    shader.inputs["Coat Roughness"].default_value = 0.20
    return mat


def finish(obj, bevel_width=0.10):
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    bevel = obj.modifiers.new("Soft molded edges", "BEVEL")
    bevel.width = bevel_width
    bevel.segments = 6
    normals = obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    normals.keep_sharp = True
    return obj


def rounded_box(name, location, scale, mat, bevel_width=0.12, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return finish(obj, bevel_width)


def cylinder(name, radius, depth, location, mat, rotation=(0, 0, 0), bevel_width=0.06):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=96, radius=radius, depth=depth, location=location, rotation=rotation
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return finish(obj, bevel_width)


def sphere(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def look_at(obj, point=(0, 0, 0)):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def studio(resolution):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.render.resolution_x = resolution
    scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("Pastel studio")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.80, 0.88, 0.91, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.65

    bpy.ops.object.camera_add(location=(0.2, -8.4, 5.3))
    camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 5.8
    look_at(camera, (0, 0, 0.15))
    scene.camera = camera

    for name, location, energy, size, colour in (
        ("Large softbox", (-4.0, -3.5, 7.0), 900, 5.0, (1.0, 0.95, 0.88)),
        ("Mint bounce", (4.0, -1.5, 4.0), 520, 4.0, (0.75, 1.0, 0.91)),
        ("Sky rim", (1.0, 4.5, 5.5), 650, 3.0, (0.73, 0.89, 1.0)),
    ):
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.name = name
        light.data.energy = energy
        light.data.shape = "DISK"
        light.data.size = size
        light.data.color = colour
        look_at(light)
    return scene


def add_lid(angle_degrees):
    mint = material("Mint enamel", (0.28, 0.71, 0.50))
    sky = material("Sky trim", (0.53, 0.77, 0.92))
    cream = material("Warm porcelain", (0.94, 0.88, 0.72), roughness=0.31)
    pink = material("Soft mouth", (0.96, 0.58, 0.66), roughness=0.34)
    silver = material("Pearl hinge", (0.78, 0.86, 0.89), metallic=0.18)

    # Fixed lower tray and hinge.  The hinge is deliberately the leftmost and
    # lowest visible geometry so the post-processing anchor is stable.
    rounded_box("Lower mint tray", (0.05, 0.0, -0.45), (1.75, 0.72, 0.23), mint, 0.20)
    rounded_box("Porcelain tray lip", (0.18, -0.04, -0.19), (1.52, 0.64, 0.08), cream, 0.08)
    rounded_box("Friendly mouth pad", (0.22, -0.07, -0.09), (1.38, 0.54, 0.055), pink, 0.05)
    cylinder("Hinge axle", 0.24, 1.72, (-1.77, 0.0, -0.47), silver,
             rotation=(math.pi / 2, 0, 0), bevel_width=0.055)
    sphere("Left hinge pearl", (-1.77, -0.90, -0.47), (0.27, 0.20, 0.27), cream)
    sphere("Right hinge pearl", (-1.77, 0.90, -0.47), (0.27, 0.20, 0.27), cream)
    # A visible fixed end-stop remains the left edge throughout the chomp.  It
    # prevents scale/position pumping when the moving shell reaches full open.
    rounded_box("Hinge end-stop bridge", (-2.05, -0.88, -0.47), (0.30, 0.17, 0.17), silver, 0.12)
    sphere("Hinge end-stop pearl", (-2.34, -0.88, -0.47), (0.28, 0.22, 0.28), cream)

    # The upper shell is parented to a pivot at the hinge, so every frame is a
    # genuine 3D articulation rather than a 2D distortion.
    pivot = bpy.data.objects.new("Lid hinge pivot", None)
    bpy.context.collection.objects.link(pivot)
    pivot.location = (-1.77, 0.0, -0.25)
    top = rounded_box("Glossy hopper lid", (0.02, 0.0, 0.48), (1.78, 0.76, 0.25), sky, 0.22)
    cap = rounded_box("Mint lid inlay", (0.10, -0.02, 0.77), (1.46, 0.61, 0.055), mint, 0.055)
    brow = rounded_box("Porcelain smile rail", (0.26, -0.72, 0.36), (1.16, 0.055, 0.08), cream, 0.07)
    for child in (top, cap, brow):
        child.parent = pivot
        child.matrix_parent_inverse = pivot.matrix_world.inverted()
    pivot.rotation_euler[1] = math.radians(-angle_degrees)


def add_handle():
    cream = material("Warm porcelain", (0.94, 0.88, 0.72), roughness=0.30)
    mint = material("Mint enamel", (0.28, 0.71, 0.50))
    sky = material("Sky enamel", (0.53, 0.77, 0.92))
    silver = material("Pearl silver", (0.76, 0.84, 0.88), metallic=0.22)
    cylinder("Round porcelain backplate", 1.08, 0.30, (-0.28, 0.12, 0.0), cream,
             rotation=(math.pi / 2, 0, 0), bevel_width=0.08)
    cylinder("Mint inset ring", 0.82, 0.20, (-0.28, -0.08, 0.0), mint,
             rotation=(math.pi / 2, 0, 0), bevel_width=0.06)
    cylinder("Pearl axle", 0.36, 0.36, (-0.28, -0.28, 0.0), silver,
             rotation=(math.pi / 2, 0, 0), bevel_width=0.05)
    lever = rounded_box("Easy press lever", (0.72, -0.36, -0.28), (1.02, 0.24, 0.22), sky, 0.18,
                        rotation=(0, math.radians(-18), math.radians(-8)))
    sphere("Large toddler grip", (1.62, -0.40, -0.62), (0.48, 0.34, 0.48), mint)
    sphere("Grip highlight", (1.48, -0.62, -0.44), (0.16, 0.07, 0.12), cream)


def render_raw(path, kind, angle=0):
    scene = studio(768)
    if kind == "lid":
        add_lid(angle)
    else:
        add_handle()
        scene.camera.data.ortho_scale = 5.0
        scene.camera.location = (0.35, -8.6, 4.6)
        look_at(scene.camera, (0.15, 0, -0.05))
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def alpha_box(image):
    return image.getchannel("A").getbbox()


def composite_group(raw_paths, output_names, size, anchor=False):
    images = [Image.open(path).convert("RGBA") for path in raw_paths]
    boxes = [alpha_box(image) for image in images]
    union = (
        min(box[0] for box in boxes), min(box[1] for box in boxes),
        max(box[2] for box in boxes), max(box[3] for box in boxes),
    )
    target_w, target_h = size[0] - 48, size[1] - 48
    scale = min(target_w / (union[2] - union[0]), target_h / (union[3] - union[1]))
    crop_w = round((union[2] - union[0]) * scale)
    crop_h = round((union[3] - union[1]) * scale)
    left = 24 if anchor else (size[0] - crop_w) // 2
    top = size[1] - 24 - crop_h if anchor else (size[1] - crop_h) // 2
    for image, name in zip(images, output_names):
        crop = image.crop(union).resize((crop_w, crop_h), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", size, (0, 0, 0, 0))
        canvas.alpha_composite(crop, (left, top))
        canvas.save(os.path.join(OUT, name), format="PNG", optimize=True)


def write_manifest(names):
    rows = []
    for name in names:
        path = os.path.join(OUT, name)
        rows.append({
            "file": name,
            "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(),
            "source": "Original procedural Blender 4.3 render; scripts/render_upm_lid_handle.py; no external assets",
        })
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as handle:
        json.dump({"files": rows}, handle, indent=2)
        handle.write("\n")


def main():
    temp_dir = tempfile.mkdtemp(prefix="oopsy-upm-lid-")
    try:
        # Closed -> open -> closed, with eased-looking symmetric steps.
        angles = (8, 18, 34, 52, 52, 34, 18, 8)
        lid_raw = []
        for index, angle in enumerate(angles):
            path = os.path.join(temp_dir, f"lid-{index:02d}.png")
            render_raw(path, "lid", angle)
            lid_raw.append(path)
        lid_names = [f"upm_hopper_chomp_{index:02d}.png" for index in range(8)]
        composite_group(lid_raw, lid_names, (512, 320), anchor=True)
        # The fixed hinge end-stop makes frame 0 share the union's anchor, so
        # the still and animation begin at exactly the same scale and position.
        shutil.copyfile(os.path.join(OUT, lid_names[0]), os.path.join(OUT, "upm_hopper_lid.png"))

        handle_raw = os.path.join(temp_dir, "handle.png")
        render_raw(handle_raw, "handle")
        composite_group([handle_raw], ["upm_flush_handle.png"], (256, 256), anchor=False)
        names = ["upm_hopper_lid.png", *lid_names, "upm_flush_handle.png"]
        write_manifest(names)
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
