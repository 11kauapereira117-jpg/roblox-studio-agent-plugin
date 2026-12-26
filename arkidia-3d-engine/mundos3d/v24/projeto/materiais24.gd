# Materiais V2.4: asfalto que abre buraco, calcada portuguesa, giz e parede do poco (escurece com a fundura).
const M18 := preload("res://materiais18.gd")
const M := preload("res://materiais16.gd")
const C := M18.C
const T := M.TRI
const W := "shader_type spatial; render_mode diffuse_lambert_wrap; "
const FURO := "for(int i=0;i<3;i++){ vec2 q = w.xz-furo[i].xy; float a = atan(q.y,q.x); if(furo[i].z>.01 && length(q)<furo[i].z*(1.+.018*sin(a*7.+float(i)*2.)+.015*sin(a*13.))) discard; } "
static func u(s: String) -> String: return s.replace("shader_type spatial;", "shader_type spatial; uniform vec4 furo[3];")
static var COD := {
	"m24_asfalto": u((C + FURO + "float v = texture(ruido, w.xz*.07).r; float g = texture(ruido, w.xz*2.7).r; float fi = texture(ruido, w.xz*vec2(7.3,6.1)).r; float r_ = smoothstep(.016,.0,abs(texture(ruido, w.xz*.045+v*.2).r-.5)); ALBEDO = k*(.60+.30*v+.30*(g-.42)+.30*(fi-.42))*(1.-.20*r_)*contato(); ROUGHNESS = .92; SPECULAR = .15; }")),
	"m24_calcada": (C + "float on_ = sin(w.x*2.6+sin(w.z*3.2)*1.15)*.5+.5; vec2 q = w.xz*7.; vec2 id = floor(q+vec2(.5*mod(floor(q.y),2.),0.)); vec2 f_ = fract(q+vec2(.5*mod(floor(q.y),2.),0.)); float ju = smoothstep(.0,.14,min(min(f_.x,1.-f_.x),min(f_.y,1.-f_.y))); float h_ = fract(sin(dot(id,vec2(12.98,78.2)))*43758.5); float e = smoothstep(.47,.53,on_+(h_-.5)*.16); float v = texture(ruido, w.xz*.11).r; vec3 c = mix(vec3(.17,.18,.22), k, e)*(.70+.22*h_+.20*v)*mix(.62,1.,ju); ALBEDO = c*contato(); ROUGHNESS = .7; SPECULAR = .25; }"),
	"m24_giz": C + "float g = texture(ruido, w.xz*3.1+w.y*2.).r; float fi = texture(ruido, w.xz*11.+w.y*7.).r; if(g*.55+fi*.55<.40) discard; ALBEDO = k*.80; EMISSION = k*.26; ROUGHNESS = 1.; SPECULAR = 0.; }",
	"m24_gizluz": C + "ALBEDO = k*.6; EMISSION = k*1.25; ROUGHNESS = 1.; }",
	"m24_grao": C + "ALBEDO = k*.85; EMISSION = k*.30; ROUGHNESS = 1.; }",
	"m24_terra": (C + T + "float v = texture(ruido, p*.35).r; float g = texture(ruido, p*2.1).r; float f_ = exp(min(0.,w.y)*.22); ALBEDO = k*(.50+.42*v+.40*(g-.4))*mix(.04,1.,f_); EMISSION = k*(.10*f_+.015); ROUGHNESS = .95; SPECULAR = .05; }").replace("shader_type spatial; ", W)}
# giz por cima do objeto enquanto ele vira coisa de verdade: branco riscado que vai embora
const CASCA := "shader_type spatial; render_mode unshaded, depth_draw_never, blend_mix; uniform sampler2D ruido; uniform float quanto = 0.; varying vec3 o; void vertex(){ o = VERTEX; VERTEX += NORMAL*.012; } void fragment(){ float f = pow(1.-abs(dot(NORMAL,VIEW)),1.6); float g = texture(ruido, vec2(o.x*1.7+o.z*1.3, o.y*1.9-o.z*.8)).r; float ri = smoothstep(.30,.75, .5+.5*sin((o.x+o.y*.8+o.z*.6)*46.)); float m = clamp(f*1.1+ri*.55,0.,1.)*smoothstep(1.-quanto*1.15, 1.02-quanto*.8, g+.25); ALBEDO = vec3(1.,.99,.95); ALPHA = clamp(m*min(1.,quanto*1.6),0.,1.); }"
