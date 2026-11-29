import math
import os

import bpy
from mathutils import Vector


ROOT = r"D:\Jeana-blog"
ASSETS = os.path.join(ROOT, "assets")
BLEND_PATH = os.path.join(ASSETS, "jeana-studio.blend")
GLB_PATH = os.path.join(ASSETS, "jeana-studio.glb")
RENDER_PATH = os.path.join(ASSETS, "studio-render.png")
ART_OBJECTS = []


def material(name, color, roughness=0.38, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return mat


def remember(obj, mat, name=None):
    if name:
        obj.name = name
    if mat:
        obj.data.materials.append(mat)
    ART_OBJECTS.append(obj)
    return obj


def sphere(name, location, scale, mat, segments=40, rings=24):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segments, ring_count=rings, location=location
    )
    obj = bpy.context.object
    obj.scale = scale
    bpy.ops.object.shade_smooth()
    return remember(obj, mat, name)


def cylinder_between(name, start, end, radius, mat, vertices=32):
    start = Vector(start)
    end = Vector(end)
    direction = end - start
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=direction.length,
        location=(start + end) / 2,
    )
    obj = bpy.context.object
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    bpy.ops.object.shade_smooth()
    return remember(obj, mat, name)


def curve_between(name, points, bevel, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = bevel
    curve.bevel_resolution = 4
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, coordinate in zip(spline.bezier_points, points):
        point.co = coordinate
        point.handle_left_type = "AUTO"
        point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    return remember(obj, mat)


def torus(name, location, major, minor, mat):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor, major_segments=48, minor_segments=12,
        location=location,
    )
    obj = bpy.context.object
    bpy.ops.object.shade_smooth()
    return remember(obj, mat, name)


def build():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for collection in list(bpy.data.collections):
        if collection.name == "Jeana Studio":
            bpy.data.collections.remove(collection)

    coral = material("Guava coral", (0.78, 0.22, 0.15), 0.28)
    persimmon = material("Soft persimmon", (0.95, 0.48, 0.22), 0.3)
    butter = material("Butter yellow", (0.95, 0.72, 0.34), 0.32)
    leaf = material("Sage leaf", (0.27, 0.39, 0.29), 0.4)
    leaf_light = material("Pale sage", (0.49, 0.61, 0.43), 0.4)
    cream = material("Warm porcelain", (0.94, 0.86, 0.69), 0.24)
    ivory = material("Flower ivory", (0.98, 0.93, 0.79), 0.3)
    wood = material("Pencil cedar", (0.49, 0.29, 0.17), 0.36)
    gold = material("Brushed brass", (0.67, 0.43, 0.17), 0.24, 0.62)
    blue = material("Quiet blue", (0.34, 0.53, 0.58), 0.3)

    # A softly bevelled wooden palette is the floating centre of the composition.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.15))
    palette = bpy.context.object
    palette.dimensions = (4.4, 2.8, 0.34)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = palette.modifiers.new("Hand-rounded edges", "BEVEL")
    bevel.width = 0.32
    bevel.segments = 8
    bevel.profile = 0.5
    palette.modifiers.new("Soft weighted corners", "WEIGHTED_NORMAL")
    bpy.ops.object.shade_smooth()
    remember(palette, cream, "Porcelain painter palette")

    # The thumb rest and bright pools of paint make the silhouette readable.
    torus("Palette thumb ring", (1.77, -0.05, 0.34), 0.28, 0.055, gold)
    sphere("Paint pool · coral", (-1.43, 0.69, 0.38), (0.28, 0.22, 0.10), coral)
    sphere("Paint pool · green", (-0.65, 0.82, 0.38), (0.27, 0.22, 0.10), leaf)
    sphere("Paint pool · yellow", (0.16, 0.80, 0.38), (0.28, 0.22, 0.10), butter)
    sphere("Paint pool · blue", (0.91, 0.63, 0.38), (0.27, 0.21, 0.10), blue)
    sphere("Paint pool · peach", (-1.41, -0.70, 0.38), (0.29, 0.21, 0.10), persimmon)
    sphere("Paint pool · ivory", (-0.60, -0.78, 0.38), (0.29, 0.21, 0.10), ivory)

    # A diagonal brush with brass ferrule and tapered painted tip.
    brush_start = (-0.38, -1.06, 0.58)
    brush_end = (1.30, -0.03, 1.18)
    cylinder_between("Cedar brush handle", brush_start, brush_end, 0.075, wood)
    axis = Vector(brush_end) - Vector(brush_start)
    axis.normalize()
    ferrule_start = Vector(brush_end) - axis * 0.28
    cylinder_between("Brush brass ferrule", ferrule_start, brush_end, 0.092, gold)
    bristle_end = Vector(brush_end) + axis * 0.31
    cylinder_between("Soft bristle tip", brush_end, bristle_end, 0.05, ivory)

    # A small hand-thrown vase and a ceramic flower, held above the palette.
    sphere("Little ceramic vase", (-1.55, 0.23, 0.80), (0.43, 0.42, 0.50), cream)
    cylinder_between("Vase neck", (-1.55, 0.23, 1.10), (-1.55, 0.23, 1.43), 0.18, cream)
    torus("Vase lip", (-1.55, 0.23, 1.43), 0.18, 0.045, ivory)
    curve_between(
        "Flower stem",
        [(-1.55, 0.23, 1.40), (-1.44, 0.24, 1.82), (-1.30, 0.22, 2.12)],
        0.035,
        leaf,
    )
    sphere("Flower centre", (-1.30, 0.22, 2.14), (0.14, 0.14, 0.12), butter)
    for index in range(7):
        angle = math.tau * index / 7
        x = -1.30 + math.cos(angle) * 0.23
        y = 0.22 + math.sin(angle) * 0.23
        petal = sphere(
            "Porcelain petal %02d" % index,
            (x, y, 2.14),
            (0.17, 0.11, 0.10),
            ivory,
        )
        petal.rotation_euler[2] = angle

    # A few sculptural droplets hover over the palette like suspended pigment.
    sphere("Floating coral pigment", (1.04, 0.80, 1.38), (0.16, 0.16, 0.24), coral)
    sphere("Floating golden pigment", (0.58, 1.03, 1.12), (0.10, 0.10, 0.15), butter)
    sphere("Floating sage pigment", (-0.25, 0.42, 1.42), (0.11, 0.11, 0.18), leaf_light)
    sphere("Tiny blue pigment", (1.45, 0.30, 0.96), (0.08, 0.08, 0.12), blue)

    # A leaf sprig adds a hand-drawn gesture beside the vase.
    curve_between(
        "Sage sprig",
        [(-1.53, 0.2, 1.48), (-1.84, 0.18, 1.85), (-2.03, 0.17, 2.03)],
        0.022,
        leaf,
    )
    for index, point in enumerate(((-1.70, 0.18, 1.65), (-1.86, 0.18, 1.83))):
        leaf_obj = sphere(
            "Sage sprig leaf %02d" % index,
            point,
            (0.19, 0.075, 0.09),
            leaf_light,
        )
        leaf_obj.rotation_euler[1] = -0.42

    # A tiny sketch card carries a hand-drawn campus gate into the still life.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.43, 0.92, 1.39))
    sketch_card = bpy.context.object
    sketch_card.dimensions = (1.28, 0.09, 1.18)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    card_bevel = sketch_card.modifiers.new("Rounded sketchbook corners", "BEVEL")
    card_bevel.width = 0.07
    card_bevel.segments = 4
    sketch_card.modifiers.new("Soft paper normals", "WEIGHTED_NORMAL")
    remember(sketch_card, ivory, "Campus gate sketch card")
    sketch_y = 0.865
    curve_between(
        "Pencil line · campus gate arch",
        [
            (0.92, sketch_y, 1.05),
            (0.92, sketch_y, 1.60),
            (1.12, sketch_y, 1.88),
            (1.43, sketch_y, 1.96),
            (1.74, sketch_y, 1.88),
            (1.94, sketch_y, 1.60),
            (1.94, sketch_y, 1.05),
        ],
        0.014,
        blue,
    )
    curve_between(
        "Pencil line · gate crossbar",
        [(0.96, sketch_y - 0.01, 1.42), (1.43, sketch_y - 0.01, 1.42), (1.90, sketch_y - 0.01, 1.42)],
        0.012,
        wood,
    )
    for index in range(5):
        x = 1.08 + index * 0.175
        curve_between(
            "Pencil line · gate rail %02d" % index,
            [(x, sketch_y - 0.02, 1.08), (x, sketch_y - 0.02, 1.41)],
            0.009,
            wood,
        )

    bpy.ops.object.select_all(action="DESELECT")
    for obj in ART_OBJECTS:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = palette

    # Save the editable scene and a compact GLB for the website viewer.
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    if not hasattr(bpy.ops.export_scene, "gltf"):
        raise RuntimeError("Blender glTF export operator is unavailable.")
    bpy.ops.export_scene.gltf(
        filepath=GLB_PATH,
        export_format="GLB",
        use_selection=True,
        export_materials="EXPORT",
    )

    # Set up a softbox render for a site preview and fallback poster.
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.object.camera_add(location=(6.1, -8.0, 6.2))
    camera = bpy.context.object
    camera.rotation_euler = (Vector((0, 0, 0.85)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 6.8
    bpy.context.scene.camera = camera

    bpy.ops.object.light_add(type="AREA", location=(0.5, -4.5, 7.0))
    key = bpy.context.object
    key.data.energy = 850
    key.data.shape = "DISK"
    key.data.size = 5.0
    key.rotation_euler = (Vector((0, 0, 0.7)) - key.location).to_track_quat("-Z", "Y").to_euler()

    bpy.ops.object.light_add(type="AREA", location=(-4.0, 1.0, 3.8))
    fill = bpy.context.object
    fill.data.energy = 450
    fill.data.size = 4.0
    fill.rotation_euler = (Vector((0, 0, 0.9)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    world = bpy.context.scene.world
    world.color = (0.68, 0.64, 0.56)
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.68, 0.64, 0.56, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45

    scene = bpy.context.scene
    # Blender 版本不同，Eevee 的引擎标识不同，逐个尝试可用的那个。
    for engine_name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine_name
            break
        except TypeError:
            continue
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = RENDER_PATH
    scene.camera.data.lens = 52
    scene.view_settings.view_transform = "AgX"
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print("Created:", BLEND_PATH, GLB_PATH, RENDER_PATH)


build()
