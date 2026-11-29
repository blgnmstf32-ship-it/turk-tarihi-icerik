"""Render the Ptolemaic setting and the unbranded label prop with Cycles on CPU."""
import argparse
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector


def material(name, color, *, roughness=.6, variation=0, bump=.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    base = nodes.get("Principled BSDF")
    base.inputs["Base Color"].default_value = (*color, 1)
    base.inputs["Roughness"].default_value = roughness
    if variation:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 26
        noise.inputs["Detail"].default_value = 3
        grain = nodes.new("ShaderNodeValToRGB")
        ramp = grain.color_ramp
        for point, level, position in zip(ramp.elements, (1 - variation, 1 + variation), (.18, .82)):
            point.position = position
            point.color = (*(min(.99, value * level) for value in color), 1)
        links.new(noise.outputs["Fac"], grain.inputs["Fac"])
        links.new(grain.outputs["Color"], base.inputs["Base Color"])
        if bump:
            relief = nodes.new("ShaderNodeBump")
            relief.inputs["Strength"].default_value = .28
            relief.inputs["Distance"].default_value = bump
            links.new(noise.outputs["Fac"], relief.inputs["Height"])
            links.new(relief.outputs["Normal"], base.inputs["Normal"])
    return mat


def finish(obj, name, mat, bevel=0):
    obj.name = name
    obj.data.materials.append(mat)
    if bevel:
        modifier = obj.modifiers.new("Soft edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        obj.modifiers.new("Corner normals", "WEIGHTED_NORMAL")
    return obj


def box(name, position, size, mat, bevel=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    obj = bpy.context.object
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, name, mat, bevel)


def cylinder(name, position, size, mat, vertices=48, bevel=.025):
    bottom, top, height = size
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=bottom, radius2=top,
                                    depth=height, location=position)
    obj = finish(bpy.context.object, name, mat, bevel)
    for polygon in obj.data.polygons:
        polygon.use_smooth = abs(polygon.normal.z) < .12
    return obj


def oval(name, position, size, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=position)
    obj = finish(bpy.context.object, name, mat)
    obj.scale = size
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def limb(name, start, end, sizes, mat):
    head, tail = Vector(start), Vector(end)
    obj = oval(name, (head + tail) / 2, (*sizes, (tail - head).length * .58), mat)
    obj.rotation_euler = (tail - head).to_track_quat("Z", "Y").to_euler()
    return obj


def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z", "Y").to_euler()


def light(name, position, point, energy, size, color):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.shape, data.size, data.color = energy, "DISK", size, color
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    aim(obj, point)


def camera(scene, start, end, look_from, look_to, length, lens):
    bpy.ops.object.camera_add()
    obj = bpy.context.object
    scene.camera, obj.data.lens = obj, lens
    for frame, location, target in ((1, start, look_from), (length, end, look_to)):
        obj.location = location
        aim(obj, target)
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("rotation_euler", frame=frame)
    return obj


def figure(x, y, height, linen, skin, hair, writing=None):
    def transform(a, b, c):
        return x+a*height, y+b*height, c*height

    for offset in (-.07, .07):
        oval("Sandaled foot", transform(offset,-.049,.038), (.055*height,.104*height,.032*height), skin)
        limb("Calf", transform(offset,0,.055), transform(offset,.017,.34), (.05*height,.05*height), skin)
    skirt = cylinder("Folded linen wrap", transform(0,.012,.466), (.169*height,.127*height,.38*height),
                     linen, vertices=28, bevel=.02)
    skirt.scale.y = .61
    oval("Linen upper body", transform(0,.015,.699), (.141*height,.085*height,.174*height), linen)
    oval("Neck", transform(0,-.002,.835), (.048*height,.047*height,.062*height), skin)
    oval("Head in profile", transform(.006,-.01,.934), (.068*height,.064*height,.086*height), skin)
    oval("Close cropped hair", transform(.005,.022,.971), (.068*height,.051*height,.051*height), hair)
    oval("Profile", transform(.023,-.063,.928), (.023*height,.023*height,.027*height), skin)
    for side in (-1, 1):
        shoulder=transform(.117*side, .001, .77)
        elbow=transform(.154*side, -.058, .62)
        hand=transform(.079*side, -.205, .72) if writing else transform(.163*side,-.03,.465)
        limb("Upper arm", shoulder, elbow, (.041*height,.046*height), skin)
        limb("Forearm", elbow, hand, (.03*height,.033*height), skin)
        oval("Hand", hand, (.035*height,.037*height,.043*height), skin)
    if writing:
        sheet = box("Uninscribed papyrus", transform(0,-.213,.721),
                    (.218*height,.014*height,.172*height), writing, .007)
        sheet.rotation_euler.x = -.64


def temple(scene, length):
    stone = material("Weathered limestone", (.46,.30,.166), variation=.54, bump=.11)
    dark = material("Aged sandstone", (.36,.219,.114), variation=.56, bump=.08)
    ochre = material("Ochre stone", (.55,.38,.21), variation=.42, bump=.085)
    clay = material("Dust and floor", (.37,.242,.148), variation=.42, bump=.035)
    linen = material("Unbleached linen", (.67,.566,.392), variation=.24, bump=.012)
    mantle = material("Ivory folded linen", (.53,.439,.292), variation=.27, bump=.008)
    skin = material("Warm skin", (.238,.119,.063), roughness=.52)
    hair = material("Close hair", (.025,.015,.009))
    papyrus = material("Papyrus sheet", (.54,.374,.184), variation=.19, bump=.018)
    rng = random.Random(41)
    for row in range(12):
        for col in range(7):
            slab = box("Floor slab", (col*1.48-4.4,row*1.43-5.2,-.108), (1.46,1.405,.19),
                       rng.choice((stone,clay,clay,dark)), .023)
            slab.rotation_euler.z = rng.uniform(-.012,.012)
    for y in (-3.4,-.2,3,6.2,9.4):
        for x in (-3.85,-1.94,1.94,3.85):
            box("Square column plinth", (x,y,.12), (1.25,1.25,.24), dark, .048)
            cylinder("Column base", (x,y,.35), (.65,.52,.26), stone, bevel=.05)
            for i in range(4):
                z=.51+i*1.08
                cylinder("Column drum", (x,y,z+.54), (.484-i*.026,.466-i*.025,1.073),
                         rng.choice((stone,stone,ochre)), bevel=.011)
            for i in range(12):
                ang=math.tau*i/12
                petal=oval("Papyriform capital detail",
                           (x+math.cos(ang)*.42,y+math.sin(ang)*.42,5.01), (.18,.19,.51), ochre)
                petal.rotation_euler.z=ang
            cylinder("Flared capital", (x,y,5.04), (.39,.62,.68), ochre, bevel=.035)
            box("Capital abacus", (x,y,5.51), (1.28,1.27,.30), stone, .035)
            box("Stone architrave", (x,y+.15,5.96), (1.29,3.32,.58), dark, .03)
    for row in range(8):
        z=.37+row*.73
        for side in (-1,1):
            for col in range(12):
                if side == 1 and row>3 and col in (2,3,6,7):
                    continue
                box("Stone masonry", (side*5.15,-5.75+col*1.48+(row%2)*.3,z),
                    (.72,1.45,.708), rng.choice((stone,dark,ochre)), .022)
    box("Distant sanctuary wall", (0,12.4,3.14), (10, .7,6.28), dark)
    box("Sanctuary portal", (0,11.83,2.3), (2.38,.22,4.6), ochre, .065)
    box("Portal shadow", (0,11.68,2.06), (1.78,.13,4.12), hair, .022)
    for index,y in enumerate((-3.55,-1.28,1.01,5.57,7.86,10.15)):
        box("Roof slab", (0,y,6.11),(9.95,2.27,.46),stone,.045)
    figure(-.49,2.15,1.66,linen,skin,hair,papyrus)
    figure(.86,3.29,1.72,mantle,skin,hair)
    figure(-.72,5.75,1.6,mantle,skin,hair)
    figure(.73,7.15,1.69,linen,skin,hair,papyrus)
    light("Sun across the court", (3.6,.0,4.8),(-1.1,3.5,.1),2400,1.62,(1,.77,.54))
    light("Open sky bounce", (-1.2,-5.5,3.8),(0,.9,1.8),620,4.2,(.66,.77,1))
    light("Inner court reflection", (2.1,8.3,5.8),(-.4,6.5,1),2400,3.1,(1,.68,.38))
    cam=camera(scene,(.36,-5.9,1.78),(-.22,-4.75,1.86),(0.2,4.8,2.13),
               (.05,4.3,2.02),length,29)
    cam.data.dof.use_dof=True
    cam.data.dof.focus_distance=7.5
    cam.data.dof.aperture_fstop=7.0


def text(body, location, size, mat, font):
    data=bpy.data.curves.new(body,"FONT")
    data.body,data.size,data.align_x=body,size,"CENTER"
    data.font=font
    data.materials.append(mat)
    obj=bpy.data.objects.new(body,data)
    bpy.context.collection.objects.link(obj)
    obj.location=location
    obj.rotation_euler.x=math.pi/2


def product(scene, length):
    ivory=material("Ivory satin tube", (.78,.695,.545), roughness=.29, variation=.06, bump=.003)
    cap=material("Tumbled graphite cap", (.105,.108,.096), roughness=.28, variation=.13, bump=.006)
    floor=material("Paper sweep", (.28,.245,.179), roughness=.71, variation=.13, bump=.009)
    letter=material("Graphite ink", (.019,.030,.026), roughness=.57)
    amber=material("Olive foil", (.240,.195,.086), roughness=.49)
    profiles=((.43,.316,.18),(.48,.425,.195),(.66,.465,.227),(1.02,.55,.241),
              (2.40,.563,.21),(2.94,.592,.130),(3.24,.621,.073),(3.28,.616,.056))
    sides=96
    verts=[(w*math.cos(angle), thickness*math.sin(angle), z)
           for z,w,thickness in profiles for angle in (math.tau*i/sides for i in range(sides))]
    faces=[(row*sides+i,row*sides+(i+1)%sides,(row+1)*sides+(i+1)%sides,(row+1)*sides+i)
           for row in range(len(profiles)-1) for i in range(sides)]
    faces.extend((tuple(reversed(range(sides))),tuple((len(profiles)-1)*sides+i for i in range(sides))))
    mesh=bpy.data.meshes.new("Tube profile")
    mesh.from_pydata(verts, [], faces); mesh.update()
    obj=bpy.data.objects.new("Unbranded sunscreen prop",mesh)
    bpy.context.collection.objects.link(obj)
    finish(obj,"Unbranded sunscreen prop",ivory,.044)
    for p in mesh.polygons:p.use_smooth=True
    cylinder("Cap", (0,0,.217), (.357,.359,.423), cap, vertices=96, bevel=.034)
    for i in range(42):
        angle=i*math.tau/42
        grip=box("Fine cap grip", (.354*math.cos(angle),.354*math.sin(angle),.219), (.020,.018,.325), cap,.003)
        grip.rotation_euler.z=angle
    box("Paper sweep", (0,0,-.06),(200,200,.11),floor,.01)
    box("Warm backdrop", (0,3.6,5),(30,.15,12),floor,.025)
    reg=bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    bold=bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    text("BROAD SPECTRUM",(0,-.218,2.35),.089,letter,bold)
    text("SPF 30",(0,-.237,1.82),.168,letter,bold)
    text("UVA  +  UVB",(0,-.238,1.47),.086,amber,reg)
    light("Broad window",(-3.1,-4.4,6.2),(0,0,1.7),320,4.6,(1,.82,.63))
    light("Rim softbox",(2.3,1.5,4.9),(0,0,1.75),410,3.4,(.81,.91,1))
    light("Label bounce",(.8,-3.65,2.95),(0,0,1.55),76,2.9,(1,.92,.82))
    cam=camera(scene,(-.22,-5.25,1.98),(.17,-4.65,1.94),(0,0,1.83),
               (0,0,1.94),length,58)
    cam.data.dof.use_dof=True
    cam.data.dof.focus_distance=4.75
    cam.data.dof.aperture_fstop=12


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("shot",choices=("temple","product"))
    parser.add_argument("output",type=Path)
    parser.add_argument("--frames",type=int,required=True)
    parser.add_argument("--still",action="store_true")
    opt=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=10 if opt.shot=="temple" else 15
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=4
    scene.render.threads_mode,scene.render.threads="FIXED",5
    scene.render.resolution_x,scene.render.resolution_y = (432,768) if opt.shot=="temple" else (486,864)
    scene.render.resolution_percentage, scene.render.fps = 100,6
    scene.render.image_settings.file_format="PNG"
    scene.frame_start,scene.frame_end=1,opt.frames
    scene.world=bpy.data.worlds.new("Ambient sky")
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value=(.28,.32,.40,1)
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.35
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    opt.output.mkdir(exist_ok=True,parents=True)
    scene.render.filepath=str(opt.output/"frame-")
    if opt.shot=="temple":
        temple(scene,opt.frames)
    else:
        product(scene,opt.frames)
    if opt.still:
        scene.frame_set(opt.frames//2)
        scene.render.filepath=str(opt.output/"check.png")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.wm.save_as_mainfile(filepath=str(opt.output/(opt.shot+".blend")))
        bpy.ops.render.render(animation=True)


if __name__=="__main__":
    main()
