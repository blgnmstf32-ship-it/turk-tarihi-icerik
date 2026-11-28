"""Original, unbranded cosmetic product photography rendered in Blender."""
from math import radians, sin, cos, tau, pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector

output, frames, take = sys.argv[sys.argv.index("--") + 1:]
frames = int(frames)
profile = take == "paired_spoolies"
folder = Path(output)
folder.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, color, roughness, metallic=0):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    shader = result.node_tree.nodes.get("Principled BSDF")
    for key, value in (("Base Color", (*color, 1)), ("Roughness", roughness), ("Metallic", metallic)):
        shader.inputs[key].default_value = value
    return result


lacquer = material("Satin black", (.025, .013, .019), .26, .45)
rose = material("Brushed copper", (.58, .29, .20), .25, .79)
fiber = material("Soft black", (.014, .007, .010), .49)
stage = material("Rose backdrop", (.25, .068, .10) if profile else (.65, .35, .37), .54)


def rod(a, b, radius, surface, side_count=24, parent=None):
    start, finish = Vector(a), Vector(b)
    axis = finish - start
    bpy.ops.mesh.primitive_cylinder_add(vertices=side_count, radius=radius, depth=axis.length,
                                       location=(start + finish) / 2)
    result = bpy.context.object
    result.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
    result.data.materials.append(surface)
    result.parent = parent
    for polygon in result.data.polygons:
        polygon.use_smooth = len(polygon.vertices) == 4


def spoolie(x, tilt, z=0):
    anchor=bpy.data.objects.new("Unbranded cosmetic applicator", None)
    scene.collection.objects.link(anchor)
    rod((0,0,-.94),(0,0,-.01),.114,lacquer,parent=anchor)
    rod((0,0,-.03),(0,0,.18),.072,rose,parent=anchor)
    rod((0,0,.16),(0,0,.62),.027,lacquer,parent=anchor)
    rod((0,0,.55),(0,0,1.25),.034,fiber,parent=anchor)
    for row in range(17):
        height = .56 + row*.041
        reach = .115 + .066*sin(pi*(row+1)/18)
        for tooth in range(9):
            angle = tooth*tau/9+row*.43
            rod((0,0,height),(reach*cos(angle),reach*sin(angle),height+.047),.0077,fiber,5,anchor)
    anchor.location = (x,0,z)
    anchor.rotation_euler = (0,radians(tilt),radians(3))


if profile:
    spoolie(-.30, -11, .15)
    spoolie(.32, 22, -.33)
else:
    spoolie(-.15, -30)
bpy.ops.mesh.primitive_plane_add(size=140, location=(0,1.12,0), rotation=(pi/2,0,0))
bpy.context.object.data.materials.append(stage)


def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def light(name, location, intensity, size, color):
    data=bpy.data.lights.new(name,"AREA")
    data.energy,data.shape,data.size,data.color=intensity,"DISK",size,color
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.location=location
    aim(obj,(0,0,.18))


light("Porcelain key",(-3.1,-3,3.7),410,3.2,(1,.86,.77))
light("Rose fill",(2.52,-2,-.55),154,2.8,(1,.70,.81))
light("Cool edge",(1.1,.6,2.65),135,1.2,(.83,.90,1))
scene.world=bpy.data.worlds.new("Studio")
scene.world.color=(.17,.17,.17)
camera=bpy.data.objects.new("Product macro",bpy.data.cameras.new("Product macro"))
scene.collection.objects.link(camera)
scene.camera=camera
camera.data.lens=56 if profile else 66
for number,loc in ((1,(.37,-3.65,.51)),(frames,(-.27,-3.40,.63))):
    camera.location=loc
    aim(camera,(.08 if profile else -.19,0,.33))
    for key in ("location","rotation_euler"):
        camera.keyframe_insert(data_path=key,frame=number)
scene.render.engine="CYCLES"
scene.cycles.device="CPU"
scene.cycles.samples=12
scene.cycles.use_denoising=False
scene.render.threads_mode,scene.render.threads="FIXED",3
scene.render.resolution_x,scene.render.resolution_y=324,576
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.filepath=str(folder.resolve())+"/product-"
scene.frame_end=frames
scene.view_settings.view_transform="AgX"
bpy.ops.render.render(animation=True)
