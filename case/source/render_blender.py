# Stills of the case:  Blender -b -P render_blender.py   (run case.py first)
import bpy, math, os
from mathutils import Vector
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
def mat(rgb, rough=0.5):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m
def scene(flag, name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = 900
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.22, 0.22, 0.23, 1)
    col = {"shell": (0.015, 0.015, 0.017), "base": (0.015, 0.015, 0.017), "cup": (0.75, 0.5, 0.0), "cap": (0.5, 0.015, 0.01), flag: (0.75, 0.5, 0.0)}
    for n, c in col.items():
        bpy.ops.wm.stl_import(filepath=os.path.join(OUT, f"asm_{n}.stl"))
        bpy.context.object.data.materials.append(mat(c, 0.4))
    # lit OLED, a strip of emissive blocks standing in for the text
    ang = math.atan2(48, 34); L = math.hypot(34, 48) * 0.52
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.object; o.scale = (23.5, 12.5, 1)
    o.rotation_euler = (ang, 0, 0)
    o.location = (0, L * math.cos(ang) + 0.9 * math.sin(ang), 8 + L * math.sin(ang) - 0.9 * math.cos(ang))
    img = bpy.data.images.load(os.path.join(OUT, "screen.png"))
    f = bpy.data.materials.new("screen"); f.use_nodes = True
    nt = f.node_tree; nt.nodes.clear()
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = 2.5
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], out.inputs[0])
    o.data.materials.append(f)
    bpy.ops.mesh.primitive_plane_add(size=4000)
    bpy.context.object.data.materials.append(mat((0.35, 0.35, 0.36), 0.8))
    def aim(ob, pos, target=(0, 55, 55)):
        ob.location = pos
        ob.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    for i, (p, en) in enumerate((((-260, -240, 340), 2500000), ((300, -60, 260), 1200000), ((0, 320, 300), 1500000))):
        d = bpy.data.lights.new(f"l{i}", "AREA"); d.size = 160; d.energy = en
        ob = bpy.data.objects.new(f"l{i}", d); sc.collection.objects.link(ob); aim(ob, p)
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(c); sc.camera = c
    c.data.lens = 50; c.data.clip_end = 6000
    aim(c, (-175, -300, 215))
    sc.render.filepath = os.path.join(OUT, f"still_{name}.png")
    bpy.ops.render.render(write_still=True)
scene("flag_rest", "idle")
scene("flag", "pressed")
