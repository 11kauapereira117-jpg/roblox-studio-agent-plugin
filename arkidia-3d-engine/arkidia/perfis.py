"""Perfis de render: mesma cena e mesmos personagens, custos diferentes. 'aprovado' e o padrao visual de referencia."""
import hashlib

import bpy
import numpy as np

from . import acabamento
from .estudio import cor

# tam: largura x altura; am: amostras; lim: limiar adaptativo; rebate: rebatimentos difuso/brilho; nevoa: volume real ou por profundidade
PERFIS = {
    "aprovado": dict(motor="CYCLES", tam=(720, 1280), am=40, lim=.02, rebate=3, nevoa="volume", borrao=True, rapido=False),
    "cycles_medio": dict(motor="CYCLES", tam=(720, 1280), am=12, lim=.05, rebate=2, nevoa="profundidade", borrao=True, rapido=True),
    "cycles_rapido": dict(motor="CYCLES", tam=(540, 960), am=8, lim=.10, rebate=1, nevoa="profundidade", borrao=False, rapido=True),
    "cycles_minimo": dict(motor="CYCLES", tam=(432, 768), am=4, lim=.20, rebate=1, nevoa="profundidade", borrao=False, rapido=True),
    "eevee": dict(motor="EEVEE", tam=(720, 1280), am=48, traco=True, nevoa="profundidade", borrao=False, rapido=True),
    "eevee_rapido": dict(motor="EEVEE", tam=(720, 1280), am=8, traco=False, nevoa="profundidade", borrao=False, rapido=True),
    "gpu_aprovado": dict(motor="CYCLES", tam=(720, 1280), am=40, lim=.02, rebate=3, nevoa="volume", borrao=True, rapido=True),
    "gpu_medio": dict(motor="CYCLES", tam=(720, 1280), am=16, lim=.05, rebate=2, nevoa="profundidade", borrao=True, rapido=True),
    "gpu_rapido": dict(motor="CYCLES", tam=(720, 1280), am=8, lim=.10, rebate=1, nevoa="profundidade", borrao=False, rapido=True),
    "previa": dict(motor="EEVEE", tam=(216, 384), am=2, traco=False, nevoa="profundidade", borrao=False, rapido=True),
}


def instanciar():
    """Malhas identicas passam a dividir os mesmos dados. Devolve (objetos, malhas antes, malhas depois)."""
    vistos, n, antes = {}, 0, set()
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.modifiers or o.parent_type == 'ARMATURE' or o.data.shape_keys:
            continue
        me = o.data
        n += 1
        antes.add(me.name)
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        i = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", i)
        k = hashlib.sha1((np.round(v, 5) + 0.0).tobytes() + i.tobytes() + repr([m and m.name for m in me.materials]).encode()).digest()
        if k in vistos and vistos[k] != me:
            o.data = vistos[k]
        else:
            vistos[k] = me
    bpy.data.batch_remove([m for m in bpy.data.meshes if m.users == 0 and m.name in antes])      # de uma vez: um a um custa meio minuto
    return n, len(antes), len(vistos)


def ligar_gpu(tipo):
    """Cycles na placa de video. tipo: OPTIX ou CUDA. Falha com clareza se a placa nao aparecer."""
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = tipo
    pr.get_devices()
    placas = [d for d in pr.devices if d.type == tipo]
    if not placas:
        raise RuntimeError(f"Nenhuma placa {tipo} disponivel")
    for d in pr.devices:
        d.use = d.type == tipo
    bpy.context.scene.cycles.device = 'GPU'
    return placas[0].name


def ruido_integrado(gpu):
    """Redutor de ruido do proprio Blender (o oficial inclui; o do Ubuntu, nao). Devolve se foi possivel ligar."""
    cy = bpy.context.scene.cycles
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except TypeError:
        return False
    cy.use_denoising, cy.denoising_input_passes, cy.denoising_use_gpu = True, 'RGB_ALBEDO_NORMAL', gpu
    cy.denoising_prefilter = 'FAST'
    bpy.context.view_layer.cycles.denoising_store_passes = False
    return True


def aplicar(nome, ajustes, dispositivo="CPU"):
    """Configura a cena e devolve os argumentos de acabamento."""
    p = PERFIS[nome]
    c, r = bpy.context.scene, bpy.context.scene.render
    acabamento.configurar(*p["tam"], p["am"], ajustes["exposicao"], ajustes["look"])
    r.use_motion_blur, r.motion_blur_shutter = p["borrao"], .35
    acab = dict(ajustes["acab"], rapido=p["rapido"])
    if p["rapido"]:
        print("[ARKIDIA] instancias (objetos, malhas antes, depois)", instanciar())
    if p["motor"] == "EEVEE":
        r.engine = 'BLENDER_EEVEE'
        e = c.eevee
        e.taa_render_samples, e.use_raytracing, e.use_shadows = p["am"], p["traco"], True
        e.volumetric_tile_size, e.volumetric_samples = '8', 32
        e.shadow_ray_count, e.shadow_step_count = 2, 6
        bpy.context.view_layer.cycles.denoising_store_passes = False
    else:
        c.cycles.adaptive_threshold = p["lim"]
        c.cycles.diffuse_bounces = c.cycles.glossy_bounces = p["rebate"]
        c.cycles.max_bounces = p["rebate"] + 3
        if dispositivo != "CPU":
            print("[ARKIDIA] placa", ligar_gpu(dispositivo), "ruido integrado", ruido_integrado(True))
    if p["nevoa"] == "profundidade":
        for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0]
                  and o.data.materials[0].name.startswith("Neblina")]:
            v = next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'VOLUME_SCATTER')
            acab["nevoa"] = (v.inputs["Density"].default_value, "2C5A55")
            bpy.data.objects.remove(o)
        bpy.context.view_layer.use_pass_z = "nevoa" in acab
        if "nevoa" in acab:
            acab["nevoa"] = (acab["nevoa"][0], tuple(cor(acab["nevoa"][1])[:3]))
    return acab
