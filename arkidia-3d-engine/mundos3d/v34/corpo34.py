"""V3.4 na COPIA do projeto: python3 corpo34.py PASTA. Tudo so age em quem pede (perna, modo, limite) ou em volta das poses; sem as chaves novas o episodio antigo sai igual, menos a vida das poses (chave `vida` 0 desliga)."""
import sys; p=sys.argv[1]; a=open(p+"/ator.gd").read(); n=a.count
def tr(x,y):
    global a
    assert a.count(x)==1,(a.count(x),x[:60]); a=a.replace(x,y)
tr("var ate := 0.0\n","var ate := 0.0\nvar perna_k := 1.0\nvar modo_j := \"\"\nvar fase0 := 0.0\nvar lev := {}\nconst RJ := .171\nvar vida34 := 0.0\n")
tr("var W := []; var F := []; var f := 0.0","var W := []; var F := []; var f := fase0")
tr('f += s * PASSO / (2 * passada(s))','f += s * PASSO / (2 * (passada(s) if modo_j == "" else .20 + .11 * s))')
i=a.index("	var alvo := {}\n	for l in [\"E\", \"D\"]: alvo[l] = pe(l, t)"); j=a.index("	# 4. mao que encosta"); b=a[i:j]
a=a[:i]+"	if modo_j != \"\": joelhos(t, g)\n	else:\n"+"".join("	"+l+"\n" for l in b.rstrip("\n").split("\n"))+a[j:]
tr("	quadril.quaternion = R.hq; quadril.position = Vector3(R.hx, .62, R.hz)\n","	quadril.quaternion = R.hq; quadril.position = Vector3(R.hx, .62, R.hz)\n	vive34(t)\n")
tr("	var o := olhar_em(t)\n	p.torso","	var o := olhar_em(t) + salto34(t)\n	p.torso")
tr("var A := .275; var B := .255; var d := alvo - o;","var A := .275 * perna_k; var B := .255 * perna_k; var d := alvo - o;")
a+='''
# andar de joelhos. O joelho que apoia fica preso no mundo; o quadril passa por cima dele (sobe e desce como peso de verdade); o outro joelho sai do chao pela bacia.
func joelhos(t: float, g: float) -> void:
	var A := .275 * perna_k; var B := .255 * perna_k; var inv := raiz.transform.affine_inverse()
	if modo_j == "levanta":
		var q0: Array = lev.k[0]; var q1: Array = q0; var u := 0.0
		for i in range(1, lev.k.size()):
			q0 = lev.k[i - 1]; q1 = lev.k[i]
			if t < q1[0]: break
		u = clampf((t - q0[0]) / maxf(.001, q1[0] - q0[0]), 0, 1); u = u * u * (3 - 2 * u); var y := lerpf(q0[1], q1[1], u); var z := lerpf(q0[2], q1[2], u); var s := lerpf(q0[3], q1[3], u)
		var vy: float = (q1[1] - q0[1]) / maxf(.05, q1[0] - q0[0]) * 4 * u * (1 - u)              # subir joga o peito para a frente; cair joga para tras e a cabeca chega depois
		p.torso.quaternion = Quaternion(Vector3.RIGHT, clampf(vy * .16, -.16, .24)) * p.torso.quaternion; p.cabeca.quaternion = Quaternion(Vector3.RIGHT, clampf(-vy * .10, -.14, .12)) * p.cabeca.quaternion
		quadril.position = Vector3(quadril.position.x, y, z)
		perna("E", Vector3(base.coxaE.x, 0, lev.fr), 0.0, 0.0); perna("D", Vector3(base.coxaD.x, 0, lev.tr), 0.0, s); return
	var P := {"E": pe("E", t), "D": pe("D", t)}; var L := {}; var al := .045 * e_corpo
	for l in ["E", "D"]: L[l] = 0.0 if P[l][3] else clampf((P[l][0].y - raiz.position.y) / maxf(.02, al * 1.6), 0, 1)
	var K_ := {}; var H := {}
	for l in ["E", "D"]:                                                     # altura que cada lado da bacia precisa para o joelho dele encostar (ou sair) do chao
		var a: Vector3 = inv * (P[l][0] as Vector3); a.y = RJ; a.x += (.05 if l == "E" else -.05) * L[l]; K_[l] = a
		var q: Vector3 = quadril.basis * (base["coxa" + l] as Vector3); var hz := Vector2(a.x - quadril.position.x - q.x, a.z - quadril.position.z - q.z).length(); H[l] = RJ + .055 * L[l] + sqrt(maxf(.01, A * A - hz * hz))
	var rola := asin(clampf((H.E - H.D) / (2 * base.coxaE.x), -.34, .34)); var e_ := quadril.basis.get_euler(); quadril.basis = Basis.from_euler(Vector3(e_.x, e_.y, rola))
	p.torso.quaternion = Quaternion(Vector3.BACK, -rola * .55) * p.torso.quaternion; p.cabeca.quaternion = Quaternion(Vector3.BACK, -rola * .30) * p.cabeca.quaternion
	quadril.position.y = (H.E + H.D) * .5 - desce21
	for l in ["E", "D"]: p["uarm" + l].quaternion = Quaternion(Vector3.BACK, (.13 if l == "E" else -.13)) * p["uarm" + l].quaternion      # de joelhos o tronco balanca mais: braco abre para nao entrar na roupa
	for l in ["E", "D"]:
		var o: Vector3 = quadril.transform * (base["coxa" + l] as Vector3); var a: Vector3 = K_[l]; var hz := Vector2(a.x - o.x, a.z - o.z).length()
		a.y = o.y - sqrt(maxf(.01, A * A - hz * hz))
		var gg := Basis(Vector3.UP, P[l][1] - g); var ha: float = .135 + .05 * L[l]; var an := a + gg * Vector3(0, 0, -sqrt(B * B - (ha - a.y) * (ha - a.y))); an.y = ha
		var b1 := base_de(o - a, gg * Vector3(0, 0, 1)); var b2 := base_de(a - an, gg * Vector3(0, -1, 0)); var qb := quadril.basis.orthonormalized(); var sb := gg * Basis(Vector3.RIGHT, 1.22 + .25 * L[l])
		p["coxa" + l].basis = qb.inverse() * b1; p["canela" + l].basis = b1.inverse() * b2; p["pe" + l].basis = b2.inverse() * sb
func vive34(t: float) -> void:                                                # cada junta deriva no seu ritmo: a pose segurada respira e os dois lados nunca ficam iguais
	if vida34 <= 0: return
	var n := 0
	for k in ["uarmE", "uarmD", "farmE", "farmD", "maoE", "maoD", "torso"]:
		n += 1; var a := (.018 if k == "torso" else .034) * vida34; var f1 := 1.1 + .23 * n; var s1 := sem * (1.7 + n) + n * 2.1
		p[k].quaternion = p[k].quaternion * Quaternion.from_euler(Vector3(sin(t * f1 + s1) + .5 * sin(t * f1 * 2.3 + s1 * 1.9), .5 * sin(t * f1 * .8 + s1 * 2.7), (0.0 if k == "torso" else (.5 + .5 * sin(t * f1 * 1.3 + s1 * .6)) * (1.0 if k.ends_with("E") else -1.0))) * a)
func salto34(t: float) -> Vector2:                                           # olhar humano nao fica colado: pula 1 a 3 graus e para
	if vida34 <= 0: return Vector2.ZERO
	var x := t / .83 + sem * 3.7; var i := floorf(x); var u := macio(0, .10, x - i); var r := func(q: float) -> Vector2: return Vector2(fposmod(sin(q * 12.9898) * 43758.5, 1.0) - .5, (fposmod(sin(q * 78.233) * 12543.1, 1.0) - .5) * .5) * .085 * vida34
	return (r.call(i - 1) as Vector2).lerp(r.call(i), u)
func contato34(t: float) -> Dictionary:                                       # medida, nao desenho: erro em metros do que deveria estar encostado
	var d := {"pe": 0.0, "joelho": 0.0, "mao": 0.0, "corpo": 0.0, "fundo": 9.0}; var inv := raiz.transform
	for l in ["E", "D"]:
		var q := pe(l, t)
		if modo_j == "":
			if q[3] and k_pula.is_empty() and desce21 == 0.0: var al := inv * tornozelo(inv.affine_inverse() * (q[0] as Vector3), q[1] - raiz.rotation.y, q[2]); d.pe = maxf(d.pe, ponto("pe" + l).distance_to(al))
		elif modo_j == "anda":
			var k := ponto("canela" + l); d.fundo = minf(d.fundo, (k.y - raiz.position.y) / e_corpo)
			if q[3]: d.joelho = maxf(d.joelho, Vector2(k.x - q[0].x, k.z - q[0].z).length())
	for l in ["E", "D"]: d.corpo = maxf(d.corpo, dentro(ponto("mao" + l, Vector3(0, -.07, 0)), 0.0))      # palma enterrada no proprio tronco
	for q in k_toca:
		if t > q[0] + .02 and t < q[1] - .02 and not firme: var al: Vector3 = q[3].call(t) if q[3] is Callable else q[3]; d.mao = maxf(d.mao, ponto("mao" + q[2]).distance_to(al))
	return d
'''
open(p+"/ator.gd","w").write(a)
c=open(p+"/cena30.gd").read()
def tc(x,y):
    global c
    assert c.count(x)==1,(c.count(x),x[:50]); c=c.replace(x,y)
tc("	super.pose(t)\n","	super.pose(t)\n	limite(agora16)\n	medir34(agora16)\n"); open(p+"/cena30.gd","w").write(c+'''
var chapa: MeshInstance3D; var rot_: Array = []
func ator(chave: String, tipo: String, semente := 0.0) -> Ator:
	var x := super.ator(chave, tipo, semente)
	for P in C.planos:
		if not P.has("nome") or not chave.begins_with(P.nome): continue
		var g: Dictionary = P.gente.get(chave.trim_prefix(P.nome), {})
		x.vida34 = g.get("vida", C.get("vida", 1.0))
		if g.has("perna"): x.perna_k = g.perna; x.modo_j = g.get("modo", "anda"); x.fase0 = g.get("fase", 0.0); x.lev = g.get("lev", {})
	return x
func limite(t: float) -> void:                                               # a linha do ar: chapa translucida a 2 m do chao, mais forte de raspao; brilha em volta de quem fura
	var i := 0; while i < C.planos.size() - 1 and t >= C.planos[i + 1].t - .001: i += 1
	var P: Dictionary = C.planos[i]; var s: float = t - P.t
	if chapa == null:
		chapa = MeshInstance3D.new(); var m := PlaneMesh.new(); m.size = Vector2(60, 9); m.subdivide_width = 30; chapa.mesh = m; var h_ := Shader.new(); h_.code = """shader_type spatial; render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 furo = vec3(0.0); uniform float forca = 0.0; uniform float tempo = 0.0; varying vec3 w;
void vertex(){ w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment(){ float r = 1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))); vec2 g = abs(fract(w.xz / 2.4 + vec2(tempo * .025, 0.0)) - .5); vec2 d = fwidth(w.xz / 2.4) * 1.1 + .003; float l = max(smoothstep(.5 - d.x, .5, g.x), smoothstep(.5 - d.y, .5, g.y)); float q = length(w.xz - furo.xz); float an = smoothstep(.10, .0, abs(q - .34 - .25 * (1.0 - forca))) * forca + .55 * smoothstep(.6, .1, q) * forca;
 float borda = smoothstep(.10, .0, 4.5 - abs(w.z - furo.y)); ALBEDO = mix(vec3(.25, .78, 1.0), vec3(1.0, .42, .28), clamp(an, 0.0, 1.0)); ALPHA = clamp(.10 + .40 * pow(r, 3.0) + .22 * l * smoothstep(16.0, 4.0, -VERTEX.z) + .8 * borda + an * .8, 0.0, .92); }"""
		var mt := ShaderMaterial.new(); mt.shader = h_; mt.render_priority = 110; chapa.material_override = mt; chapa.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; chapa.extra_cull_margin = 20; add_child(chapa)
	chapa.visible = P.has("limite"); if not chapa.visible: return
	for q in rot_: q.visible = false
	for n in P.limite.get("rotulos", []).size():
		if n >= rot_.size(): var l := Label3D.new(); l.font = load("res://fonte30.ttf") if ResourceLoader.exists("res://fonte30.ttf") else fonte30; l.font_size = 150; l.outline_size = 36; l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.shaded = false; l.alpha_cut = Label3D.ALPHA_CUT_DISCARD; l.modulate = Color("8FE4FF"); l.outline_modulate = Color("123A5A"); l.pixel_size = .0016; add_child(l); rot_.append(l)
		var q: Array = P.limite.rotulos[n]; rot_[n].visible = true; rot_[n].text = P.limite.get("texto", "2 m"); rot_[n].pixel_size = .0016 * (q[2] if q.size() > 2 else 1.0); rot_[n].position = Vector3(q[0], P.limite.y + .16, q[1])
	var L: Dictionary = P.limite; chapa.position = Vector3(0, L.y, L.get("z", 0.0)); chapa.material_override.set_shader_parameter("tempo", t); var f := 0.0; var pf := Vector3(0, chapa.position.z, 0)
	if L.has("quem"):
		var x: Ator = gente[P.nome + L.quem]; var topo := x.ponto("cabeca", Vector3(0, .50, 0)); pf = Vector3(topo.x, chapa.position.z, topo.z); f = clampf((topo.y - L.y) / .12, 0, 1)
	chapa.material_override.set_shader_parameter("furo", pf); chapa.material_override.set_shader_parameter("forca", f)
func medir34(t: float) -> void:                               # --medir 1: uma linha por pessoa e quadro; regressao34.py le
	if not a.has("medir"): return
	var i := 0; while i < C.planos.size() - 1 and t >= C.planos[i + 1].t - .001: i += 1
	var P: Dictionary = C.planos[i]; var s: float = t - P.t
	var L := []
	for k in P.get("gente", {}):
		if not gente.has(P.nome + k) or P.gente[k].has("preso") or P.gente[k].has("livre"): continue
		var x: Ator = gente[P.nome + k]; var d := x.contato34(s); d.quem = k; d.plano = P.t; d.t = snappedf(s, .001); d.q = [x.ponto("torso").x, x.ponto("torso").y, x.ponto("torso").z]; d.esc = x.e_corpo; print("MEDE34 ", JSON.stringify(d)); L.append(x)
''')
