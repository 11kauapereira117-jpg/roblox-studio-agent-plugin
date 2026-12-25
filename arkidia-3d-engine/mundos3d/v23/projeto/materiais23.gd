# Materiais V2.3: relva e rocha em escala de gigante (tres tamanhos de desenho, para servir de perto e de longe), pelo de musgo do monstro.
const M18 := preload("res://materiais18.gd")
const M := preload("res://materiais16.gd")
const C := M18.C
const T := M.TRI
const W := "shader_type spatial; render_mode diffuse_lambert_wrap; "
static var COD := {
	"m23_relva": (C + "float v = texture(ruido, w.xz*.011).r; float g = texture(ruido, w.xz*.13).r; float fi = texture(ruido, w.xz*vec2(1.7,.8)).r; float fo = texture(ruido, w.xz*vec2(5.1,2.3)).r; vec3 c = k*mix(vec3(.62,.74,.58),vec3(1.06,.98,.76),v)*(.58+.34*g+.22*fi+.16*fo); ALBEDO = c*contato(); EMISSION = k*fr*.05; ROUGHNESS = .95; SPECULAR = .06; }").replace("shader_type spatial; ", W),
	"m23_terra": (C + "float v = texture(ruido, w.xz*.03).r; float g = texture(ruido, w.xz*.5).r; float fi = texture(ruido, w.xz*3.1).r; ALBEDO = k*(.62+.26*v+.22*g+.14*fi)*contato(); ROUGHNESS = .95; SPECULAR = .06; }").replace("shader_type spatial; ", W),
	"m23_rocha": (C + T + "float v = texture(ruido, w.xy*.02+w.z*.017).r; float g = texture(ruido, vec2(w.x+w.z, w.y*2.6)*.05).r; float fi = texture(ruido, vec2(w.x-w.z, w.y*1.7)*.33).r; ALBEDO = k*(.50+.34*v+.32*(g-.3)+.16*fi)*mix(.70,1.12,smoothstep(-.5,.8,n3.y)); EMISSION = k*fr*.05; ROUGHNESS = .93; SPECULAR = .1; }").replace("shader_type spatial; ", W),
	"m23_copa": (C + T + "float v = texture(ruido, w.xz*.05+w.y*.03).r; float g = texture(ruido, vec2(w.x+w.z*.6, w.y)*.30).r; float fi = texture(ruido, vec2(w.x-w.z, w.y*1.2)*1.1).r; ALBEDO = k*(.34+.34*v+.50*g+.30*(fi-.3))*mix(.58,1.16,smoothstep(-.7,.8,n3.y)); EMISSION = k*(.03+.14*fr); ROUGHNESS = .85; SPECULAR = .12; }").replace("shader_type spatial; ", W),
	"m23_musgo": (C + T + "float g = texture(ruido, vec2(o.x*1.3+o.z*1.1, o.y*.34)*1.25).r; float fi = texture(ruido, vec2(o.x*2.9-o.z*2.3, o.y*.8)*1.6).r; float v = texture(ruido, o.xy*.35+o.z*.2).r; float nu = clamp(dot(vv,n3),0.,1.); vec3 c = k*(.42+.40*v+.62*(g-.28)+.34*(fi-.38)); ALBEDO = c*mix(.60,1.10,smoothstep(-.8,.6,n3.y)); EMISSION = k*pow(1.-nu,2.4)*(.22+.25*fi); ROUGHNESS = .9; SPECULAR = .15; }").replace("shader_type spatial; ", W),
	"m23_brilha": C + "ALBEDO = k*.35; EMISSION = k*.80; ROUGHNESS = .3; }"}
