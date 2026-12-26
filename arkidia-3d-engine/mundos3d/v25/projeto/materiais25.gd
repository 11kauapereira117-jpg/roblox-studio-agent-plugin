# Materiais V2.5: sombra viva (grafite fosco com beirada clara, sempre legivel) e o elo que prende a pessoa ao chao.
const M18 := preload("res://materiais18.gd")
const C := M18.C
static var COD := {
	"m25_elo": C + "float f = pow(1.-clamp(dot(vv,n3),0.,1.),2.); ALBEDO = k*.55; EMISSION = vec3(.16,.20,.34)*f*.6; ROUGHNESS = .85; SPECULAR = .1; }"}
const BEIRA := "shader_type spatial; render_mode unshaded, blend_add, depth_draw_never, shadows_disabled; uniform vec3 tom = vec3(.34,.42,.66); uniform float forca = .62; void fragment(){ float f = pow(1.-clamp(dot(normalize(NORMAL),normalize(VIEW)),0.,1.),2.4); float cima = .55+.45*clamp((INV_VIEW_MATRIX*vec4(NORMAL,0.)).y,-.6,1.); ALBEDO = tom*f*forca*cima; }"
