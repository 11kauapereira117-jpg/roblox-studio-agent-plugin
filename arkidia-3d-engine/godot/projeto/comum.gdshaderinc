// Funcoes equivalentes aos nos do Blender. As oitavas menores que um pixel somem aos poucos: sem chuvisco e mais rapido.
uniform sampler3D tabela : filter_linear, repeat_enable;      // ruido.py: 16 celulas do Perlin do Blender

float ruido(vec3 p, int detalhe) {
	float passo = max(length(dFdx(p)), length(dFdy(p)));
	float soma = 0.0, amp = 1.0, total = 0.0;
	for (int i = 0; i <= detalhe; i++) {
		float peso = 1.0 - smoothstep(0.35, 0.9, passo);
		if (peso > 0.0) {
			soma += textureLod(tabela, p / 16.0, 0.0).r * amp * peso;
		}
		total += amp;
		amp *= 0.5;
		p *= 2.0;
		passo *= 2.0;
	}
	return 0.5 * soma / total + 0.5;
}

vec3 luz_suave(vec3 a, vec3 b, float t) {
	vec3 tela = 1.0 - (1.0 - b) * (1.0 - a);
	return (1.0 - t) * a + t * ((1.0 - a) * b * a + a * tela);
}

float onda(vec3 p) {
	float n = (p.x + p.y + p.z) * 10.0;
	float some = 1.0 - smoothstep(1.2, 3.0, fwidth(n));
	return 0.5 + 0.5 * sin(n - 1.5707963) * some;
}

float acaso(uint n) {
	n = (n + 1013u) & 0x7fffffffu;
	n = (n >> 13u) ^ n;
	uint q = (n * (n * n * 60493u + 19990303u) + 1376312589u) & 0x7fffffffu;
	return 0.5 * (float(q) / 1073741824.0);
}

vec4 tijolo(vec3 p, float larg, float alt, float junta, float suave, float desloca, vec3 c1, vec3 c2, vec3 argamassa) {
	int linha = int(floor(p.y / alt));
	float d = (linha & 1) != 0 ? 0.0 : larg * desloca;
	int n = int(floor((p.x + d) / larg));
	float x = p.x + d - larg * float(n), y = p.y - alt * float(linha);
	float tom = clamp(acaso((uint(linha) << 16u) + (uint(n) & 0xFFFFu)), 0.0, 1.0);
	float m = min(min(x, y), min(larg - x, alt - y));
	// borda da junta com a largura de um pixel; junta menor que o pixel vira media, sem serrilhado
	float px = max(length(dFdx(p.xy)), length(dFdy(p.xy)));
	float l = max(junta, px);
	float f = (1.0 - smoothstep(l - max(junta * suave, px), l + px * 0.5, m)) * clamp(junta / px, 0.0, 1.0);
	return vec4(mix(mix(c1, c2, tom), argamassa, f), f * (1.0 - smoothstep(0.12, 0.5, px / junta)));      // de longe a junta e so cor, sem relevo
}

vec3 relevo(vec3 pos, vec3 n, float h, float forca, float dist) {
	vec3 px = dFdx(pos), py = dFdy(pos);
	vec3 rx = cross(py, n), ry = cross(n, px);
	float det = dot(px, rx);
	vec3 g = dFdx(h) * rx + dFdy(h) * ry;
	g *= min(1.0, 0.35 * length(px + py) / max(1e-6, dist * (abs(dFdx(h)) + abs(dFdy(h)))));      // degrau dentro de um pixel nao vira espelho
	vec3 r = abs(det) * n - dist * sign(det) * g;
	return normalize(mix(n, normalize(r + n * 1e-12), forca));
}
