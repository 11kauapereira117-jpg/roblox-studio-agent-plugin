extends "res://base20.gd"
# DIRETOR V2.0: mesmo arquivo de cenas da V1.8 + "mundo", "move" (objeto que anda), e por pessoa: "toca", "segura", "livre", "preso", "pendura". Formato em v20/LEIA.md
var movidos := {}
func _ready() -> void:
	super._ready(); Ator.voz = PackedFloat32Array(C.get("voz", []))
func eu(q: Array) -> Basis: return Basis.from_euler(Vector3(deg_to_rad(q[1]), deg_to_rad(q[0]), deg_to_rad(q[2])))       # giro, inclina, rola em graus
func ponto_de(q, P: Dictionary, s: float) -> Vector3:                        # [x,y,z] ou {quem, osso, de, onda:[ax,ay,vezes por segundo]} ou {move, de}
	if q is Array: return v3(q)
	var d := v3(q.get("de", [0, 0, 0])); if q.has("onda"): d += Vector3(q.onda[0] * sin(s * TAU * q.onda[2]), q.onda[1] * cos(s * TAU * q.onda[2] * .5), 0)
	if q.has("move"): return movidos.get(q.move, Transform3D()) * d
	return gente[P.nome + q.quem].ponto(q.get("osso", "cabeca"), d)
func elenco(P: Dictionary, dur: float) -> Dictionary:
	var novo := not P.has("_g"); var G := super.elenco(P, dur)
	if novo: for k in G: if G[k].has("toca"): gente[P.nome + k].toca(G[k].toca.map(func(q): return [q[0], q[1], q[2], func(z): return ponto_de(q[3], P, z)]))
	return G
func leva_um(x: Ator, L: Dictionary, pin: Vector3, s: float) -> void:
	var z: float = s - L.t; var b := Basis(Vector3.RIGHT, .22 * sin(z * 7.0) * exp(-z * .8) + L.get("tomba", 0.0)) * Basis(Vector3(0, 0, 1), .30 * sin(z * 9.0 + .6) * exp(-z * .5)) * Basis(Vector3.UP, x.no("g", s) + L.get("roda", 0.0) * z)
	var es := 1 + .14 * exp(-z * 6) * sin(minf(z * 16, PI)); b = b * Basis.from_scale(Vector3(1 / sqrt(es), es, 1 / sqrt(es)) * x.e_corpo); x.raiz.transform = Transform3D(b, pin - b * Vector3(0, L.get("alto", 1.92), L.get("frente", 0.0)))
func pose(t: float) -> void:
	if a.has("lista"): t = int(a.lista.split(",")[mini(quadro, a.lista.split(",").size() - 1)]) / 30.0
	limpar(); agora16 = t; em_cena = []; movidos = {}; var i := 0
	while i < C.planos.size() - 1 and t >= C.planos[i + 1].t - .001: i += 1
	var P: Dictionary = C.planos[i]; P.nome = "P%d_" % i; var s: float = t - P.t; var dur: float = (C.planos[i + 1].t if i < C.planos.size() - 1 else C.dur) - P.t; Ator.voz0 = P.t
	var W: String = P.get("mundo", "geladeira"); var v: Array = P.get("cenario", MUNDOS[W].cenario).duplicate(); v.append_array(P.get("mais", [])); for k in P.get("menos", []): v.erase(k)
	reflexo = "neve"; entra(W, v, curva(P.get("porta", C.porta), t)[0], P.get("luz", {}), P.get("feixe", .0065)); cinema(P.get("cinema", .7), {"reflexo": "neve", "separa": P.get("separa", .35)})
	for k in P.get("move", {}): var m: Dictionary = P.move[k]; var c_ := curva(m.chaves, s); var T := Transform3D(eu([c_[3], c_[4], c_[5]]) * Basis.from_scale(Vector3.ONE * m.get("esc", 1.0) * (maxf(.001, c_[6]) if c_.size() > 6 else 1.0)), Vector3(c_[0], c_[1], c_[2])); movidos[k] = T; for p in m.peca if m.peca is Array else [m.peca]: var o := ob(p, Vector3.ZERO); o.transform = T; if m.get("sombra", true): assenta(o, m.get("chao", .062), .5)
	var G := elenco(P, dur); var q: Dictionary = P.camera.duplicate(); q.alvo = alvo_de(q.alvo, P, s); if q.has("alvo2"): q.alvo2 = alvo_de(q.alvo2, P, s)
	var c := camera17(q, s, dur); camera_de = c[0]; if W == "geladeira": fachadas(s, t, 99)
	letreiros(); var pin := Vector3.ZERO; var quer := []
	if P.has("mao"): var m: Dictionary = P.mao; var k := curva(m.chaves, s); pin = Vector3(k[0], k[1], k[2]); mao18(pin, k[3], k[4], k[5], k[6], v3(m.get("ombro", [-7, 13, 34])), m.get("esc", 1.0)); if m.has("leva"): quer = m.leva if m.leva is Array else [m.leva]
	if P.has("gigante"): var g: Dictionary = P.gigante; var k := curva(g.chaves, s); var o := curva(g.olha, s); gigante20(g.get("base", 0.0), Vector3(k[0], k[1], k[2]), k[3], k[4], k[5], Vector3(o[0], o[1], o[2]), curva(g.get("pisca", [[0, .9]]), s)[0], passo(g.get("boca", [[0, "riso"]]), s), curva(g.get("sobr", [[0, 0.0]]), s)[0], g.get("esc", 1.0))
	for k in G:
		var x: Ator = gente[P.nome + k]; var g: Dictionary = G[k]; var antes := marcas.size(); x.viver(s); var solta := false
		if g.has("amassa"): for am_ in ([g.amassa] if not g.amassa[0] is Array else g.amassa): var z: float = s - am_[0]; if z > 0: var am: float = am_[1] * exp(-z * 9) * cos(z * 26); x.raiz.scale = Vector3(1 + am * .5, 1 - am, 1 + am * .5) * x.e_corpo
		if g.has("livre") and s >= g.livre[0][0] - .001 and s <= g.get("livre_ate", 99.0): var c_ := curva(g.livre, s); var b := eu([c_[3], c_[4], c_[5]]) * Basis.from_scale(Vector3.ONE * x.e_corpo); x.raiz.transform = Transform3D(b, Vector3(c_[0], c_[1], c_[2]) - b * Vector3(0, .82, 0)); solta = c_[1] > 1.15
		if g.has("preso") and s >= g.preso.get("t", 0.0): var T: Transform3D = movidos[g.preso.em]; var b := T.basis.orthonormalized() * eu(g.preso.get("rot", [0, 0, 0])) * Basis.from_scale(Vector3.ONE * x.e_corpo); x.raiz.transform = Transform3D(b, T * v3(g.preso.de)); solta = true
		for L in quer: if L.quem == k and s >= L.t: leva_um(x, L, pin, s); solta = pin.y - 1.9 * x.e_corpo > .35
		if g.has("pendura") and s >= g.pendura.t:                             # agarrado: a mao dele fica exatamente no ponto (braco de outra pessoa, saco...)
			var pe_: Dictionary = g.pendura; var z: float = s - pe_.t; var al := ponto_de(pe_.em, P, s); x.raiz.transform.basis = Basis(Vector3(0, 0, 1), pe_.get("bal", .30) * sin(z * 6.5 + .4) * exp(-z * .45) + pe_.get("rola", 0.0)) * Basis(Vector3.RIGHT, pe_.get("tomba", .12) + .16 * sin(z * 5.2) * exp(-z * .4)) * Basis(Vector3.UP, x.no("g", s)) * Basis.from_scale(Vector3.ONE * x.e_corpo)
			var pega_ := (x.ponto("maoE", Vector3(0, -.06, 0)) + x.ponto("maoD", Vector3(0, -.06, 0))) * .5; x.raiz.position += al - pega_; solta = x.raiz.position.y > .4
		if solta: marcas.resize(mini(marcas.size(), antes)); alturas16.resize(mini(alturas16.size(), antes))
		for e in g.get("segura", []):                                        # [peca, osso, [x,y,z], [giro,inclina,rola], tamanho, de, ate]
			if s < (e[5] if e.size() > 5 else -1.0) or s > (e[6] if e.size() > 6 else 999.0): continue
			var o := ob(e[0], Vector3.ZERO); var B0: Transform3D = x.raiz.transform * x.quadril.transform; var cad := []; var n_: String = e[1]
			while n_ != "": cad.push_front(n_); n_ = Ator.PAI[n_]
			for z in cad: B0 = B0 * x.p[z].transform
			o.transform = B0 * Transform3D(eu(e[3]) * Basis.from_scale(Vector3.ONE * e[4]), v3(e[2]))
		validade(x, g.get("data", []), s, t); if g.get("foco", false): em_cena.append(P.nome + k)
	for o in P.get("coisas", []): assenta(ob(o[0], v3([o[1], o[2], o[3]]), Vector3(0, o[4] if o.size() > 4 else 0.0, 0), o[5] if o.size() > 5 else 1.0), .062, .5)
	for o in P.get("tortas", []): var z := ob(o[0], Vector3.ZERO); z.transform = Transform3D(eu([o[4], o[5], o[6]]) * Basis.from_scale(Vector3.ONE * o[7]), v3([o[1], o[2], o[3]]))
	for q_ in P.get("textos", []): texto(q_[0], v3([q_[1], q_[2], q_[3]]), q_[4], q_[5], Color(q_[6]))
	for f in P.get("fx", []): call("fx_" + f.nome, f, P, s, t)
	filma(c, t, P.get("mao_camera", .010), P.get("desfoque", 1.6), P.get("faixa", -1.0))
	if P.has("frente"): borda(P.nome, P.frente, camera17(_no_meio(P, dur), dur * .5, dur)); camera17(q, s, dur)
	fechar20(t)
# ---------- efeitos novos
func fx_neve(f: Dictionary, _P: Dictionary, _s: float, t: float) -> void:     # flocos caindo em volta do alvo da camera
	var n := int(f.get("n", 70)); var r_: float = f.get("r", 6.0); var o0 := v3(f.get("em", [0, 0, 0]))
	for i in n: var y := fposmod(h(i, 3) - t * (.10 + .08 * h(i, 5)) * f.get("v", 1.0), 1.0); var o := ob("floco", o0 + Vector3((h(i, 1) - .5) * 2 * r_ + .4 * sin(t * .9 + i), y * r_ * 1.3, (h(i, 2) - .5) * 2 * r_ + .3 * cos(t * .7 + i * 2)), Vector3.ZERO, (.014 + .028 * pow(h(i, 4), 3)) * f.get("e", 1.0)); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func fx_estouro(f: Dictionary, P: Dictionary, s: float, _t: float) -> void:   # pedacos que pulam de um ponto: {peca, em, t, n, forca, e, vida, chao, para:[x,y,z]}
	var z: float = s - f.get("t", 0.0); if z < 0 or z > f.get("vida", 1.2): return
	var p := ponto_de(f.em, P, minf(s, f.get("t", 0.0) + .01)); var F: float = f.get("forca", 2.0); var d := v3(f.get("para", [0, 0, 0]))
	for i in int(f.get("n", 18)): var an := TAU * h(i, 31); var v := Vector3(cos(an) * h(i, 32), .5 + h(i, 33), sin(an) * h(i, 34)) * F + d; var q := p + v * z + Vector3(0, -4.4 * z * z, 0); q.y = maxf(q.y, f.get("chao", .08)); var o := ob(f.get("peca", "caco"), q, Vector3(h(i, 35) * 6 + z * 7 * h(i, 36), h(i, 37) * 6, z * 5 * h(i, 38)), f.get("e", .06) * (.5 + h(i, 39)) * (1 - .6 * smoothstep(.6, 1.0, z / f.get("vida", 1.2)))); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func fx_bafo(f: Dictionary, P: Dictionary, s: float, t: float) -> void:       # respiracao no frio
	for j in 3:
		var u := fposmod(t * .55 + j / 3.0 + f.get("fase", 0.0), 1.0); var x: Ator = gente[P.nome + f.em]; var g: float = x.no("g", s); var p := x.ponto("cabeca", Vector3(0, .10, .24)) + Vector3(sin(g), .35, cos(g)) * .42 * u
		var o: MeshInstance3D = pega("oVAPOR", func(): var q := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2(2, 2); q.mesh = m; q.material_override = material("poeira").duplicate(); q.material_override.render_priority = 118; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; q.extra_cull_margin = 5; cid.add_child(q); return q)
		o.visible = true; o.position = p; o.scale = Vector3.ONE * (.07 + .16 * u); o.material_override.set_shader_parameter("tom", Vector3(.86, .93, 1.0)); o.material_override.set_shader_parameter("sem", h(j, 6)); o.material_override.set_shader_parameter("opaco", .34 * sin(PI * u))
func fx_teia(f: Dictionary, _P: Dictionary, _s: float, _t: float) -> void: var o := ob("teia", Vector3.ZERO); o.transform = Transform3D(eu(f.get("rot", [0, 0, 0])) * Basis.from_scale(Vector3.ONE * f.get("e", 1.0)), v3(f.em))
