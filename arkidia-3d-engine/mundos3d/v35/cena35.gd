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
# ================= CAMERA DIRIGIDA (candidata). camera.nome "DIRIGE" + "enq": {alvo, vista, az, el, lente, sobe} + "movs": [[t, dur, {so o que muda}]] + "foco35": [[t, alvo, dur]] ; escrever com camera35.py
# alvo = [x,y,z] | [[t,x,y,z]...] | "T.cabeca" | {segue: "T", y, atraso, frente, de: [x,y,z]} (camera pesada que acompanha quem anda)
func ponto35(q, P: Dictionary, s: float) -> Vector3:
	if q is Dictionary and q.has("segue"):
		var x: Ator = gente[P.nome + q.segue]; var at: float = q.get("macio", .30); var m := Vector3.ZERO
		for i in 9: m += x.lugar(maxf(0.0, s - float(q.get("atraso", .04)) + at * (i - 4) * .25)) / 9.0      # o caminho ja e conhecido: media do antes e do depois. Nao copia o passo e nao fica para tras
		var v := (x.lugar(s + .20) - x.lugar(maxf(0.0, s - .20))) / .4; v.y = 0; v = v.limit_length(1.6) / 1.6
		return Vector3(m.x, 0, m.z) + v * float(q.get("frente", .30)) + Vector3(0, q.get("y", 1.15), 0) + v3(q.get("de", [0, 0, 0]))
	if q is Dictionary: return ponto_de(q, P, s)
	return alvo_de(q, P, s)
func enq35(q: Dictionary, P: Dictionary, s: float) -> Dictionary:             # viagem entre enquadramentos: acelera e freia; o alvo que se mexe continua valendo durante a viagem
	var e: Dictionary = q.enq.duplicate(); var A := ponto35(e.alvo, P, s); var V := log(float(e.vista)); var az := float(e.az); var el := float(e.el); var fo := tan(deg_to_rad(LENTES[int(e.lente)]) / 2); var so := float(e.get("sobe", 0.0))
	for m in q.get("movs", []):
		var u := vai(m[0], m[0] + maxf(.05, m[1]), s); if u <= 0: continue
		var n: Dictionary = m[2]
		if n.has("alvo"): A = A.lerp(ponto35(n.alvo, P, s), u)
		if n.has("vista"): V = lerpf(V, log(float(n.vista)), u)
		if n.has("az"): az = lerpf(az, float(n.az), u)
		if n.has("el"): el = lerpf(el, float(n.el), u)
		if n.has("sobe"): so = lerpf(so, float(n.sobe), u)
		if n.has("lente"): fo = lerpf(fo, tan(deg_to_rad(LENTES[int(n.lente)]) / 2), u)
	return {"A": A, "V": exp(V) * (1.0 - float(q.get("deriva", .012)) * s), "az": az, "el": el, "fov": rad_to_deg(atan(fo) * 2), "sobe": so}
func camera17(q: Dictionary, s: float, dur: float) -> Array:
	if q.get("nome", "") != "DIRIGE": return super.camera17(q, s, dur)
	chicote = 0.0; var e := enq35(q, plano35(agora16), s); var c := olho(e.A, e.V, e.az, e.el, e.fov, e.sobe, deg_to_rad(q.get("rola", 0.0)))
	for i in q.get("impacto", []): c = zoom_comico(c, s, i[0], i[2] if i.size() > 2 else .90); c = pancada(c, s, i[0], i[1] * float(e.V) * .05)
	return c
func filma(c: Array, t := 0.0, mao := .010, desf := 1.6, fx := -1.0) -> void:
	super.filma(c, t, mao, desf, fx); var P := plano35(t); var K: Array = P.camera.get("foco35", [])
	if K.is_empty(): return
	var s: float = t - P.t; var fr: Vector3 = (c[1] - c[0]).normalized(); var d := func(q): return maxf(.25, (ponto35(q, P, s) - c[0]).dot(fr))
	var f: float = d.call(K[0][1])
	for i in range(1, K.size()): var u := vai(K[i][0], K[i][0] + maxf(.05, K[i][2]), s); if u > 0: f = lerpf(f, d.call(K[i][1]), u)
	foco = f; faixa = P.camera.get("faixa35", maxf(.16, f * .11))
