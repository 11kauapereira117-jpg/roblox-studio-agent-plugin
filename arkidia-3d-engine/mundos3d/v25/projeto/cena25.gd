extends "res://cena24.gd"
# DIRETOR V2.5: tudo da V2.4 + sombras vivas (pessoa com "q" S_...) e "elo" (o vinculo no chao). Formato em v25/LEIA.md
var pronto25 := -1.0
func pose(t: float) -> void: pronto25 = -1.0; super.pose(t)
func elenco(P: Dictionary, dur: float) -> Dictionary:
	var G := super.elenco(P, dur)
	for k in P.get("gente", {}): if String(P.gente[k].q).begins_with("S_") and gente.has(P.nome + k): veste_sombra(gente[P.nome + k])
	return G
func fx_elo(f: Dictionary, P: Dictionary, s: float, t: float) -> void:        # {de, para (quem, [x,y,z] ou {move}), rompe: t, nasce: t, larg}: fita escura viva no chao entre os pes
	var a_ := pe25(f.de, P, s); var b_ := pe25(f.para, P, s); var z: float = s - f.get("rompe", 999.0); var y: float = f.get("y", .075); a_.y = y + sobe25(P, a_.z); b_.y = y + sobe25(P, b_.z)
	var L := a_.distance_to(b_); if L < .05: return
	var d := (b_ - a_) / L; var la := Vector3(-d.z, 0, d.x); var n := maxi(6, int(L / .055)); var w: float = f.get("larg", .125); var fica := 1.0 if z < 0 else pow(maxf(0, 1 - z / .32), 2.0); var tenso: float = clampf((z + .45) / .45, 0, 1)
	var na: float = clampf((s - f.get("nasce", -9.0)) / .5, 0, 1); na = 1 - pow(1 - na, 3)
	if fica > .01:
		for i in n + 1:
			var u := float(i) / n; if u > na: break
			var meio_ := .5 - absf(u - .5)                                       # 0 nas pontas, .5 no meio
			if z >= 0 and meio_ > .5 * fica: continue
			var fino: float = lerpf(1.0, .30, tenso * smoothstep(.0, .5, meio_)); var on := .10 * sin(u * 9.0 + t * 3.0) * smoothstep(0, .25, meio_) * (1 - tenso)
			var pp := a_ + d * L * u; pp.y = y + sobe25(P, pp.z); var o := ob("elo25", pp + la * on, Vector3.ZERO, w * fino * (1.0 + .35 * smoothstep(.12, 0.0, meio_))); o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if z >= 0 and z < .9:                                                      # pedacinhos que pulam quando arrebenta
		for i in 16: var v := Vector3((h(i, 91) - .5) * 3.0, 2.2 + 2.4 * h(i, 92), (h(i, 93) - .5) * 3.0); var p := a_.lerp(b_, .5) + v * z + Vector3(0, -5.5 * z * z, 0); if p.y > .05: ob("elo25", p, Vector3(z * 9 + i, i, 0), .085 * (1 - z) * (.5 + h(i, 94)))
func sobe25(P: Dictionary, z: float) -> float: return .11 if String(P.get("mundo", "")).begins_with("rua") and (z < -.12 or z > 9.1) else 0.0    # calcada mais alta que o asfalto
func pe25(q, P: Dictionary, s: float) -> Vector3:
	if q is String: return (ponto_de({"quem": q, "osso": "peE"}, P, s) + ponto_de({"quem": q, "osso": "peD"}, P, s)) * .5
	return ponto_de(q, P, s)
