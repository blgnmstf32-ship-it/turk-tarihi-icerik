"""Render neutral sunscreen props with water-resistance or storage examples."""
import argparse
from pathlib import Path
import sys

import bpy
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "preview_15n1"))
from blender_scene import product, text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label", choices=("40", "80", "storage"))
    parser.add_argument("output", type=Path)
    opts = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 14
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.render.resolution_x, scene.render.resolution_y = 432, 768
    scene.render.resolution_percentage, scene.render.fps = 100, 5
    scene.render.image_settings.file_format = "PNG"
    scene.frame_start, scene.frame_end = 1, 15 if opts.label == "storage" else 12
    scene.world = bpy.data.worlds.new("Ambient sky")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value = .32
    scene.view_settings.view_transform = "AgX"
    product(scene, scene.frame_end)
    for name in ("BROAD SPECTRUM", "SPF 30", "UVA  +  UVB"):
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    graphite = bpy.data.materials["Graphite ink"]
    font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    if opts.label == "storage":
        text("SAKLAMA", (0, -.248, 2.19), .14, graphite, font)
        text("AŞIRI SICAKTAN", (0, -.249, 1.88), .075, graphite, font)
        text("VE GÜNEŞTEN KORU", (0, -.25, 1.72), .075, graphite, font)
        bpy.data.lights["Rim softbox"].color = (.64, .82, 1)
        bpy.data.lights["Broad window"].energy = 225
        bpy.data.materials["Paper sweep"].node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.13,.19,.17,1)
    else:
        text("WATER RESISTANT", (0, -.235, 2.24), .078, graphite, font)
        text(f"{opts.label} MIN", (0, -.247, 1.82), .161, graphite, font)
    if opts.label == "80":
        bpy.data.lights["Rim softbox"].color = (.63, .87, 1)
        bpy.data.lights["Broad window"].color = (1, .87, .73)
        bpy.data.materials["Paper sweep"].node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = .46
    opts.output.mkdir(exist_ok=True, parents=True)
    scene.render.filepath = str(opts.output / "frame-")
    bpy.ops.wm.save_as_mainfile(filepath=str(opts.output / "product.blend"))
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
