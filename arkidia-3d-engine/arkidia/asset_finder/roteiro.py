"""Transforma o roteiro (portugues) em necessidades de busca."""
import re

from .politica import normal

# categoria -> {palavras do roteiro: consultas em ingles}
MAPA = {
    "personagem": {
        "r15|roblox|brookhaven": ("roblox r15", "roblox r15 rigged character"),
        "avatar|personagem|protagonista|jogador|jogadora|menino|menina|garoto|garota|homem|mulher|amigo|amiga|"
        "crianca|adolescente|humano|humana": ("blocky character", "low poly human character"),
        "policial": ("low poly police officer",), "medico|medica|enfermeira": ("low poly doctor",),
        "professor|professora": ("low poly teacher",),
    },
    "zumbi": {"zumbi|zumbis|morto vivo|mortos vivos": ("blocky zombie", "low poly zombie")},
    "monstro": {"terror|horror|assustador|assustadora": ("horror monster", "low poly horror creature"),
                "monstro|monstros|monstruoso|demonio": ("low poly monster", "monster"),
                "fantasma": ("low poly ghost",), "vampiro": ("low poly vampire",)},
    "criatura": {"criatura|criaturas": ("low poly creature",), "aranha": ("low poly spider",),
                 "dragao": ("low poly dragon",), "lobo|lobisomem": ("low poly wolf",),
                 "cachorro|cao": ("low poly dog",), "gato": ("low poly cat",), "esqueleto": ("low poly skeleton",)},
    "cenario": {"casa|casas|mansao": ("low poly house",), "escola": ("low poly school",), "hospital": ("low poly hospital",),
                "floresta": ("low poly forest",), "cidade|rua": ("low poly city street",), "quarto": ("low poly bedroom",),
                "cemiterio": ("low poly graveyard",), "parque": ("low poly park",), "loja|mercado": ("low poly shop",)},
    "veiculo": {"carro|carros": ("low poly car",), "onibus": ("low poly bus",), "caminhao": ("low poly truck",),
                "moto|motocicleta": ("low poly motorcycle",), "barco|navio": ("low poly boat",),
                "veiculo|veiculos": ("low poly vehicle",)},
    "objeto": {"lanterna": ("low poly flashlight",), "espada": ("low poly sword",),
               "chave": ("low poly key",), "porta": ("low poly door",), "bau|tesouro": ("low poly chest",),
               "celular|telefone": ("low poly phone",), "bicicleta": ("low poly bicycle",)},
    "acessorio": {"chapeu|bone": ("low poly hat",), "mochila": ("low poly backpack",), "oculos": ("low poly glasses",),
                  "cabelo": ("low poly hair",), "mascara": ("low poly mask",), "capacete": ("low poly helmet",)},
}
ARTICULADOS = {"personagem", "zumbi", "monstro", "criatura"}


def analisar(texto):
    """Lista ordenada de {categoria, termo, consultas, articulado} citados no roteiro."""
    t, achados = normal(texto), []
    for cat, regras in MAPA.items():
        for palavras, consultas in regras.items():
            m = re.search(rf" ({palavras}) ", t)
            if m:
                achados.append((m.start(), {"categoria": cat, "termo": m.group(1), "consultas": list(consultas),
                                            "articulado": cat in ARTICULADOS}))
    achados = [n for _, n in sorted(achados, key=lambda a: a[0])]
    # "personagem R15" e "monstro de terror" sao um pedido so: vale o termo mais especifico.
    espec = {"personagem": ("r15", "roblox", "brookhaven"),
             "monstro": ("terror", "horror", "assustador", "assustadora")}
    for cat, termos in espec.items():
        gerais = ("personagem", "avatar", "monstro", "monstros")
        if any(n["categoria"] == cat and n["termo"] in termos for n in achados):
            achados = [n for n in achados if not (n["categoria"] == cat and n["termo"] in gerais)]
    return achados
