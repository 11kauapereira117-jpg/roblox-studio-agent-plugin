"""Traduz materiais de nos do Blender em shaders do Godot 4, sem textura intermediaria.

Cobre os nos usados por arkidia/pecas.py. No desconhecido gera erro: nunca vira cor errada em silencio."""
import re

CABECA = """shader_type spatial;
%s
#include "res://comum.gdshaderinc"
varying vec3 ob;
uniform bool junto = false;      // cenario unido: a posicao original de cada peca vem nas UVs
uniform float pulso = 1.0;
void vertex() { ob = junto ? vec3(UV.x, 1.0 - UV.y, UV2.x) : vec3(VERTEX.x, -VERTEX.z, VERTEX.y); }
void fragment() {
%s}
"""


def _f(v):
    return repr(round(float(v), 6)) if abs(v) >= 1e-4 or v == 0 else f"{float(v):.8f}"


def _v(c):
    return "vec3(%s)" % ", ".join(_f(x) for x in c[:3])


class Tradutor:
    def __init__(self, m):
        self.m, self.linhas, self.feitos = m, [], {}

    def novo(self, tipo, expr):
        n = f"v{len(self.linhas)}"
        self.linhas.append(f"\t{tipo} {n} = {expr};")
        return n

    def ler(self, s, tipo):
        """Valor de um soquete de entrada como 'float' ou 'vec3'."""
        if s.is_linked:
            t, n = self.no(s.links[0].from_node, s.links[0].from_socket)
        else:
            v = s.default_value
            t, n = ("float", _f(v)) if isinstance(v, (int, float)) else ("vec3", _v(v))
        if t == tipo:
            return n
        return f"vec3({n})" if tipo == "vec3" else f"dot({n}, vec3(0.2126, 0.7152, 0.0722))"

    def no(self, n, saida):
        k = (n.name, saida.identifier)
        if k not in self.feitos:
            fn = getattr(self, "n_" + n.type.lower(), None)
            if fn is None:
                raise NotImplementedError(f"No {n.type} no material {self.m.name}")
            self.feitos[k] = fn(n, saida)
        return self.feitos[k]

    def n_tex_coord(self, n, s):
        if s.name != "Object":
            raise NotImplementedError("Coordenada " + s.name)
        return "vec3", "ob"

    def n_mapping(self, n, s):
        if any(n.inputs["Rotation"].default_value):
            raise NotImplementedError("Mapping com rotacao")
        return "vec3", self.novo("vec3", f"{self.ler(n.inputs['Vector'], 'vec3')} * {_v(n.inputs['Scale'].default_value)} + {_v(n.inputs['Location'].default_value)}")

    def n_tex_noise(self, n, s):
        if s.name not in ("Fac", "Factor") or n.noise_type != 'FBM' or n.noise_dimensions != '3D':
            raise NotImplementedError("Ruido " + n.noise_type)
        return "float", self.novo("float", f"ruido({self.ler(n.inputs['Vector'], 'vec3')} * {_f(n.inputs['Scale'].default_value)}, {round(n.inputs['Detail'].default_value)})")

    def n_valtorgb(self, n, s):
        e = sorted(n.color_ramp.elements, key=lambda q: q.position)
        if n.color_ramp.interpolation != 'LINEAR':
            raise NotImplementedError("Rampa " + n.color_ramp.interpolation)
        x = self.novo("float", self.ler(n.inputs[0], "float"))
        r = _v(e[0].color)
        for a, b in zip(e, e[1:]):
            r = f"mix({r}, {_v(b.color)}, clamp(({x} - {_f(a.position)}) / {_f(max(1e-4, b.position - a.position))}, 0.0, 1.0))"
        return "vec3", self.novo("vec3", r)

    def n_mix(self, n, s):
        if n.data_type != 'RGBA':
            raise NotImplementedError("Mix " + n.data_type)
        t = f"clamp({self.ler(n.inputs[0], 'float')}, 0.0, 1.0)"
        a, b = self.ler(n.inputs[6], "vec3"), self.ler(n.inputs[7], "vec3")
        f = {'MIX': "mix", 'SOFT_LIGHT': "luz_suave"}[n.blend_type]
        return "vec3", self.novo("vec3", f"{f}({a}, {b}, {t})")

    def n_math(self, n, s):
        a, b, c = (self.ler(n.inputs[i], "float") for i in range(3))
        ex = {'ADD': f"{a} + {b}", 'SUBTRACT': f"{a} - {b}", 'MULTIPLY': f"{a} * {b}", 'MULTIPLY_ADD': f"{a} * {b} + {c}",
              'FRACT': f"fract({a})", 'GREATER_THAN': f"{a} > {b} ? 1.0 : 0.0"}[n.operation]
        return "float", self.novo("float", ex)

    def n_sepxyz(self, n, s):
        return "float", f"{self.ler(n.inputs[0], 'vec3')}.{s.name.lower()}"

    def n_combxyz(self, n, s):
        return "vec3", self.novo("vec3", "vec3(%s)" % ", ".join(self.ler(n.inputs[i], "float") for i in range(3)))

    def n_tex_brick(self, n, s):
        i, k = n.inputs, f"t{n.name.replace('.', '').replace(' ', '')}"
        if (n.name, "t") not in self.feitos:
            self.feitos[(n.name, "t")] = 1
            self.linhas.append(f"\tvec4 {k} = tijolo({self.ler(i['Vector'], 'vec3')} * {_f(i['Scale'].default_value)}, {_f(i['Brick Width'].default_value)}, "
                               f"{_f(i['Row Height'].default_value)}, {_f(i['Mortar Size'].default_value)}, {_f(i['Mortar Smooth'].default_value)}, {_f(n.offset)}, "
                               f"{self.ler(i['Color1'], 'vec3')}, {self.ler(i['Color2'], 'vec3')}, {self.ler(i['Mortar'], 'vec3')});")
        return ("vec3", k + ".rgb") if s.name == "Color" else ("float", k + ".a")

    def n_tex_wave(self, n, s):
        if n.wave_type != 'BANDS' or n.bands_direction != 'DIAGONAL' or n.wave_profile != 'SIN' or n.inputs["Distortion"].default_value:
            raise NotImplementedError("Onda")
        v = self.novo("float", f"onda({self.ler(n.inputs['Vector'], 'vec3')} * {_f(n.inputs['Scale'].default_value)})")
        return ("vec3", f"vec3({v})") if s.name == "Color" else ("float", v)

    def n_bump(self, n, s):
        h = self.novo("float", self.ler(n.inputs["Height"], "float"))
        return "vec3", self.novo("vec3", f"relevo(VERTEX, NORMAL, {h}, {_f(n.inputs['Strength'].default_value)}, {_f(n.inputs['Distance'].default_value)})")

    def shader(self):
        p = next(n for n in self.m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        i, modos, L = p.inputs, ["diffuse_burley"], self.linhas
        L.append(f"\tALBEDO = {self.ler(i['Base Color'], 'vec3')};")
        L.append(f"\tROUGHNESS = {self.ler(i['Roughness'], 'float')};")
        L.append(f"\tMETALLIC = {_f(i['Metallic'].default_value)};")
        # F0 do Blender = .08 * nivel; o do Godot = .16 * SPECULAR^2
        L.append(f"\tSPECULAR = {_f((i['Specular IOR Level'].default_value / 2) ** .5)};")
        if i["Normal"].is_linked:
            L.append(f"\tNORMAL = {self.ler(i['Normal'], 'vec3')};")
        if i["Emission Strength"].default_value:
            L.append(f"\tEMISSION = {self.ler(i['Emission Color'], 'vec3')} * {_f(i['Emission Strength'].default_value)} * pulso;")
        if i["Subsurface Weight"].default_value:
            L.append(f"\tSSS_STRENGTH = {_f(i['Subsurface Weight'].default_value)};")
        if i["Transmission Weight"].default_value:
            L.append(f"\tALPHA = {_f(1 - .85 * i['Transmission Weight'].default_value)};")
        return CABECA % ("render_mode " + ", ".join(modos) + ";", "\n".join(L) + "\n")


def traduzir(m):
    """Shader do material, ou None se ele so usa imagens (o glTF ja leva esse caso inteiro)."""
    if m.name == "tinta":                                    # cor por vertice (arkidia/tinta.py): o material padrao do glTF serve
        return None
    nos = m.node_tree.nodes
    if any(n.type == 'TEX_IMAGE' for n in nos):
        return None
    return Tradutor(m).shader()


NUM = r"-?\d+\.\d+(?:e-?\d+)?"


def familia(codigo):
    """Troca cores e numeros por parametros: materiais iguais na estrutura dividem um so shader compilado."""
    ini = codigo.index("void fragment")
    par = {}

    def trocar(m):
        v = [float(x) for x in re.findall(NUM, m.group(0))]
        if v in ([0.0], [1.0]):
            return m.group(0)
        n = f"u{len(par)}"
        par[n] = v if len(v) == 3 else v[0]
        return n
    corpo = re.sub(rf"vec3\({NUM}, {NUM}, {NUM}\)|(?<![\w.]){NUM}(?![\w.])", trocar, codigo[ini:])
    decl = "".join(f"uniform {'vec3' if isinstance(v, list) else 'float'} {n};\n" for n, v in par.items())
    return codigo[:ini] + decl + corpo, par
