"""probe_sphere_light - Blender scene. All motion is a function of time in this file.

Run through tools/render.py, or directly:
  blender -b --factory-startup -noaudio --python scene.py -- --frame 1 --out x.png

Rule 2: light before detail - one warm key light from the side, low fill only.
Rule 4: every moving value is f(t), with t = (frame - 1) / fps.
"""
import argparse
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
FPS = 60
FRAMES = 180
DURATION = FRAMES / FPS          # 3.0 s
WIDTH, HEIGHT = 1920, 1080
ENGINE = os.environ.get("MOTION_ENGINE", "EEVEE")   # EEVEE | CYCLES

# ---------------------------------------------------------------- motion f(t)

def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3.0 - 2.0 * u)


def light_pos(t):
    """Key light sweeps from the left side to the right side."""
    u = t / DURATION
    return Vector((-2.1 + 4.2 * smooth(u), -0.95, 1.55))


def light_target(t):
    return Vector((0.0, 0.0, 0.36))


def camera_pos(t):
    """Very slow push in while the light moves."""
    u = t / DURATION
    return Vector((0.0, -3.55 + 0.35 * smooth(u), 1.02 - 0.04 * smooth(u)))


def camera_target(t):
    return Vector((0.0, 0.05, 0.44))


LIGHT_COLOR = (1.0, 0.84, 0.68)
LIGHT_POWER = 260.0            # W, area light 0.9 x 0.6 m
LIGHT_SIZE = (0.9, 0.6)


# ---------------------------------------------------------------- scene build

def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for x in list(block):
            if x.users == 0:
                block.remove(x)


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def make_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes["Principled BSDF"]


def build_table():
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 0.0, 0.0))
    tbl = bpy.context.object
    tbl.name = "Table"
    tbl.scale = (3.4, 2.2, 1.0)
    mat, bsdf = make_material("TableWood")
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.5
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.055, 0.032, 0.020, 1.0)
    ramp.color_ramp.elements[1].position = 0.70
    ramp.color_ramp.elements[1].color = (0.135, 0.080, 0.048, 1.0)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.01
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.42
    tbl.data.materials.append(mat)
    return tbl


def build_backdrop():
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 1.75, 1.6), rotation=(math.radians(90), 0, 0))
    wall = bpy.context.object
    wall.name = "Backdrop"
    wall.scale = (7.0, 3.6, 1.0)
    mat, bsdf = make_material("BackdropCharcoal")
    bsdf.inputs["Base Color"].default_value = (0.028, 0.030, 0.036, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.9
    wall.data.materials.append(mat)
    return wall


def build_sphere():
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=0.32, location=(0.0, 0.0, 0.32))
    sph = bpy.context.object
    sph.name = "Sphere"
    bpy.ops.object.shade_smooth()
    mat, bsdf = make_material("CeramicRed")
    bsdf.inputs["Base Color"].default_value = (0.42, 0.018, 0.012, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Clearcoat" in bsdf.inputs:
        bsdf.inputs["Clearcoat"].default_value = 0.7
        bsdf.inputs["Clearcoat Roughness"].default_value = 0.06
    sph.data.materials.append(mat)
    return sph


def build_light():
    ld = bpy.data.lights.new("KeyLight", "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = LIGHT_SIZE
    ld.energy = LIGHT_POWER
    ld.color = LIGHT_COLOR
    ob = bpy.data.objects.new("KeyLight", ld)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def build_camera(sphere):
    cd = bpy.data.cameras.new("Camera")
    cd.lens = 50.0
    cd.sensor_width = 36.0
    cd.dof.use_dof = True
    cd.dof.focus_object = sphere
    cd.dof.aperture_fstop = 2.4
    cam = bpy.data.objects.new("Camera", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    return cam


def setup_world():
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.010, 0.011, 0.014, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    bpy.context.scene.world = w


def setup_render():
    scene = bpy.context.scene
    scene.render.resolution_x = WIDTH
    scene.render.resolution_y = HEIGHT
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 15
    scene.render.film_transparent = False

    if ENGINE == "CYCLES":
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 48
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.max_bounces = 4
    else:
        scene.render.engine = "BLENDER_EEVEE"
        e = scene.eevee
        e.taa_render_samples = 64
        e.use_soft_shadows = True
        e.use_gtao = True
        e.gtao_distance = 0.35
        e.use_ssr = True
        e.ssr_quality = 0.5
        e.ssr_max_roughness = 0.5
        e.ssr_thickness = 0.2
        e.use_bloom = True
        e.bloom_threshold = 1.0
        e.bloom_intensity = 0.03
        e.use_shadow_high_bitdepth = True

    try:
        scene.view_settings.view_transform = "Filmic"
        scene.view_settings.look = "Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0


def apply_time(scene, objs, frame):
    t = (frame - 1) / FPS
    objs["light"].location = light_pos(t)
    look_at(objs["light"], light_target(t))
    objs["camera"].location = camera_pos(t)
    look_at(objs["camera"], camera_target(t))
    return t


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)

    clear_scene()
    setup_world()
    setup_render()
    sphere = build_sphere()
    build_table()
    build_backdrop()
    light = build_light()
    cam = build_camera(sphere)
    objs = {"light": light, "camera": cam}

    scene = bpy.context.scene
    t = apply_time(scene, objs, a.frame)
    scene.frame_set(a.frame)
    # apply again so the rendered state matches the time exactly
    apply_time(scene, objs, a.frame)

    out = Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    print(f"WROTE {out} frame={a.frame} t={t:.3f}s engine={scene.render.engine}")


if __name__ == "__main__":
    main()
