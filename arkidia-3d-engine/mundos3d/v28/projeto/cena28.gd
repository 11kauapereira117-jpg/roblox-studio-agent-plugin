extends "res://cena27.gd"
# DIRETOR V2.8: tudo da V2.7 + quem ouve reage + camera firme. Por plano: "fala": "chave de quem fala" (senao: quem tem sente "fala_..."), "ouve": false desliga; por pessoa: "ouve": "sarcasmo" escolhe a reacao.
const CORPO28 := {"vergonha28": "vergonha28", "sarcasmo": "sarcasmo", "indignado28": "indignado28", "surpresa28": "surpresa28", "medo28": "medo28"}
func _quem_fala(P: Dictionary) -> String:
	if P.has("fala"): return P.fala
	for k in P.get("gente", {}):
		var q = P.gente[k].get("sente", ""); if (q is String and q.begins_with("fala")) or (q is Array and q.any(func(z): return String(z[1]).begins_with("fala"))): return k
	return ""
func elenco(P: Dictionary, dur: float) -> Dictionary:
	if not P.has("_o28"):
		P._o28 = true; Ator.macio28 = C.get("macio", true); if not P.has("mao_camera"): P.mao_camera = C.get("mao_camera", 0.0)   # tremor de camera so quando a cena pede
		var f := _quem_fala(P) if P.get("ouve", true) and C.get("ouve", true) else ""; var j := 0
		for k in P.get("gente", {}):
			var g: Dictionary = P.gente[k]
			if g.has("sente") and not g.has("faz") and not g.has("toca") and not g.has("livre") and not g.has("segura"):       # emocao forte sem gesto pedido: o corpo acompanha o rosto
				var L: Array = g.sente if g.sente is Array else [[0, g.sente]]; if L.any(func(z): return CORPO28.has(z[1])): g.faz = L.map(func(z): return [z[0], CORPO28.get(z[1], "solto"), .26])
			if f == "" or k == f or g.has("livre") or not g.get("ouve", true): continue
			if not g.has("olha"): g.olha = [[0, f + ".cabeca"]]
			if g.has("ouve") and g.ouve is String: var q: float = dur * .42 + .11 * j; g.sente = [[0, "ouve"], [q, g.ouve, .14]]; g.faz = [[0, "solto"], [q - .05, CORPO28.get(g.ouve, "cruza"), .26]]
			elif not g.has("sente"): g.sente = [[0, "ouve"], [dur * .45 + .13 * j, ["desconfia", "surpreso", "pensando"][j % 3], .16]]
			g._ouve = j; j += 1
	var novo := not P.has("_g"); var G := super.elenco(P, dur)
	if novo: for k in G: if G[k].has("_ouve"): _escuta(gente[P.nome + k], float(G[k]._ouve), float(P.t))
	return G
func _escuta(x: Ator, j: float, t0: float) -> void:                          # inclina para quem fala e concorda com a cabeca nas silabas fortes, com atraso; nunca balanca sem parar
	x.corpo21.append(func(z: float):
		var v := 0.0; var n := 0
		for i in 5: 
			var b := int((z + t0 - .18 - .06 * j - i * .033) * 30); if b >= 0 and b < Ator.voz.size(): v += Ator.voz[b]; n += 1
		v = v / maxi(1, n); var c: float = x.macio(.25 + .15 * j, .9 + .15 * j, z)
		torce(x, "torso", Vector3(.05 * c, 0, 0)); torce(x, "cabeca", Vector3(.10 * v * c, 0, (.07 if int(j) % 2 == 0 else -.07) * c)))
