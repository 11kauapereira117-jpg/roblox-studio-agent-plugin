# ================= DIRETOR V3.5. Por pessoa: "corpo", "cresce", "rasga", "maos". Por plano: "luzes35": [{em:[x,y,z] | {quem,osso,de} | {move,de}, cor, forca: n | [[t,n],...], alcance, sombra}]
var omni35 := []
func veste35(x: Ator, g: Dictionary) -> void:
	x.k_corpo = g.get("corpo", []); x.k_cresce = g.get("cresce", {}); x.k_rasga = g.get("rasga", {}); x.k_maos = g.get("maos", [])
func plano35(t: float) -> Dictionary:
	var i := 0
	while i < C.planos.size() - 1 and t >= C.planos[i + 1].t - .001: i += 1
	return C.planos[i]
func luz35_antes(_t: float) -> void:
	for l in omni35: l.visible = false
func luz35(t: float) -> void:
	var P := plano35(t); var s: float = t - P.t; var i := 0
	for q in P.get("luzes35", []):
		if i >= omni35.size(): var l := OmniLight3D.new(); l.omni_attenuation = 1.1; l.light_specular = .08; add_child(l); omni35.append(l)
		var l: OmniLight3D = omni35[i]; i += 1; var f: float = curva(q.forca, s)[0] if q.forca is Array else float(q.forca); l.visible = f > .001; l.position = ponto_de(q.em, P, s); l.light_color = Color(q.get("cor", "FFD0A0")); l.light_energy = f * (1 + q.get("pisca", 0.0) * (sin(t * 47) * .5 + sin(t * 31 + 1) * .5)); l.omni_range = q.get("alcance", 4.0); l.shadow_enabled = q.get("sombra", false)
	if P.has("calma35") or C.has("calma35"):                                    # luz com direcao: preenche menos, contorna mais
		var k: float = P.get("calma35", C.get("calma35", 1.0)); frente.light_energy *= lerpf(1, 1.55, k); amb.ambient_light_energy *= lerpf(1, 1.22, k); recorte.light_energy *= lerpf(1, 1.35, k); amb.adjustment_saturation = lerpf(amb.adjustment_saturation, 1.04, k); amb.adjustment_contrast = lerpf(amb.adjustment_contrast, 1.03, k); sol.light_energy *= lerpf(1, 1.05, k)
	apaga35(t)
func apaga35(t: float) -> void:                                              # "escurece35": [[t, k]] baixa a luz geral do plano (0 = so as luzes locais)
	var P := plano35(t)
	if P.has("escurece35"): var k: float = curva(P.escurece35, t - P.t)[0]; frente.light_energy *= k; recorte.light_energy *= lerpf(k, 1.0, .5); amb.ambient_light_energy *= lerpf(k, 1.0, .25); sol.light_energy *= k
func mede35(t: float) -> void:                                                # ferramenta: ARK_MEDE=arquivo escreve onde esta cada ponto pedido em "mede" [[quem, osso, [x,y,z]]]
	var arq := OS.get_environment("ARK_MEDE"); if arq == "": return
	var P := plano35(t); var L := []
	for q in P.get("mede", []): var x: Ator = gente[P.nome + q[0]]; var v := x.ponto(q[1], v3(q[2])); L.append([q[0], q[1], snappedf(v.x, .001), snappedf(v.y, .001), snappedf(v.z, .001)])
	var f := FileAccess.open(arq + "_%d" % int(round(t * 30)), FileAccess.WRITE); f.store_string("%.2f %s" % [t - P.t, JSON.stringify(L)]); f.close()
func alvo_de(q, P: Dictionary, s: float) -> Vector3:                          # camera pode seguir um caminho: "alvo": [[t, x, y, z], ...]
	if q is Array and q[0] is Array: var c := curva(q, s); return Vector3(c[0], c[1], c[2])
	return super.alvo_de(q, P, s)
