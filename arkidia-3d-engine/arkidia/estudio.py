"""Estudio neutro para as fotos de aprovacao."""
import math

import bpy
from mathutils import Vector


def cor(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1,)


def apontar(ob, alvo):
    ob.rotation_euler = (Vector(alvo) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def montar(amostras):
    c = bpy.context.scene
    col = bpy.data.collections.new("ESTUDIO")
    c.collection.children.link(col)
    for nome, loc, en, tam, h in (("Principal", (-2.6, -3.4, 3.6), 210, 1.3, "FFF1E0"),
                                  ("Preenchimento", (3.4, -3.2, 1.8), 55, 3.0, "D5E4FF"),
                                  ("Contorno_E", (2.4, 2.6, 2.8), 190, 1.0, "FFD2A0"),
                                  ("Contorno_D", (-2.6, 2.4, 2.2), 110, 1.0, "CFE0FF")):
        d = bpy.data.lights.new(nome, 'AREA')
        d.shape, d.size, d.energy, d.color = 'DISK', tam, en, cor(h)[:3]
        o = bpy.data.objects.new(nome, d)
        o.location = loc
        col.objects.link(o)
        apontar(o, (0, 0, 1.0))

    me = bpy.data.meshes.new("Piso")
    me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("Piso")
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = cor("5B626E"), .28
    me.materials.append(m)
    col.objects.link(bpy.data.objects.new("Piso", me))

    w = bpy.data.worlds.new("Ceu")
    c.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    tc, sx, rp = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
    nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    nt.links.new(sx.outputs["Z"], rp.inputs[0])
    nt.links.new(rp.outputs[0], bg.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, cor("A9BCD2")
    e[1].position, e[1].color = .42, cor("C9824F")
    n = e.new(.14)
    n.color = cor("E9CDB0")
    bg.inputs[1].default_value = .75

    d = bpy.data.cameras.new("Camera")
    d.sensor_fit, d.sensor_height, d.lens = 'VERTICAL', 24, 60
    cam = bpy.data.objects.new("Camera", d)
    col.objects.link(cam)
    c.camera = cam
    r = c.render
    r.engine, c.cycles.device, c.cycles.samples = 'CYCLES', 'CPU', amostras
    c.cycles.use_adaptive_sampling, c.cycles.adaptive_threshold = True, .015
    c.cycles.use_denoising = False                # o Blender do Ubuntu nao inclui OpenImageDenoise
    c.cycles.max_bounces, c.cycles.diffuse_bounces, c.cycles.glossy_bounces = 4, 2, 2
    c.cycles.sample_clamp_indirect = 2
    r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGB'
    c.view_settings.view_transform, c.view_settings.look = 'Standard', 'None'
    return cam


def foto(cam, caminho, tam, az, alvo, dist, alt=.12):
    r = bpy.context.scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = *tam, 100
    a = math.radians(az)
    cam.location = Vector(alvo) + Vector((math.sin(a) * dist, -math.cos(a) * dist, alt))
    apontar(cam, alvo)
    r.filepath = caminho
    bpy.ops.render.render(write_still=True)
