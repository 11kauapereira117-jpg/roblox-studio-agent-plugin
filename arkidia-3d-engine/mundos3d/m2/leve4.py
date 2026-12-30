"""Modo RAPIDO de desenho (opcao 2, aprovada pelo dono em 30/12/2026): sem borrao de movimento, sombra e detalhe leves. Ligado por MODO=rapido (padrao do faz4.sh); MODO=antigo desenha como antes."""
import bpy
def sem_ao(relevo=True):
    for q in bpy.data.materials:
        if not q.node_tree: continue
        t=q.node_tree
        for n in list(t.nodes):
            if n.bl_idname=="ShaderNodeAmbientOcclusion":
                for so,v in ((n.outputs["AO"],1.),(n.outputs["Color"],(1,1,1,1))):
                    for l in list(so.links):
                        d=l.to_socket; t.links.remove(l)
                        try: d.default_value=v
                        except Exception: d.default_value=(1,)*len(d.default_value)
            elif n.bl_idname=="ShaderNodeBump" and relevo:
                for l in list(n.outputs[0].links): t.links.remove(l)
def liga(s):                                                                 # chamar depois de montar a cena
    c = s.cycles; c.max_bounces = c.diffuse_bounces = 1; c.glossy_bounces = c.transmission_bounces = 0; c.denoising_quality = "FAST"; c.denoising_prefilter = "FAST"; sem_ao(); s.world.cycles.sampling_method = "NONE"; s.render.image_settings.compression = 15; s.render.use_motion_blur = False
