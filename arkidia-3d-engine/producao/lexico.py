"""Vocabulario do diretor automatico: que palavra do roteiro pede qual rosto, gesto, som, efeito, objeto, lugar ou criatura.

Os radicais sao comparados sem acento e em minusculas, no comeco da palavra ("assust" pega assustou e assustado). "$" no fim: palavra inteira.
Portugues e ingles juntos: o mesmo diretor serve aos dois perfis. Idioma novo e so acrescentar radicais."""
import re
import unicodedata


def limpa(t):
    return unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()


def _re(txt):
    return re.compile("|".join(rf"\b{x[:-1]}\b" if x.endswith("$") else rf"\b{x}" for x in txt.replace("_", " ").split("|")))


def _mapa(d):
    return [(k, _re(v)) for k, v in d.items()]


# emocao: rosto de quem vive a cena, clima da musica e efeito de tela
EMOCOES = {
    "susto": ("chocado", "medo", "susto"), "medo": ("surpreso", "medo", "suspense"), "misterio": ("desconfiado", "misterio", "suspense"),
    "raiva": ("bravo", "tensao", "impacto"), "piada": ("sarcasmo", "comico", "piada"), "alegria": ("sorriso", "fofo", "brilho"),
    "vitoria": ("genial", "epico", "brilho"), "tristeza": ("cansado", "triste", "triste"), "vergonha": ("vergonha", "comico", "piada"),
    "pressa": ("surpreso", "acao", "correria"), "magia": ("surpreso", "sonho", "magia"), "cansaco": ("tedio", "calmo", None), "luta": ("bravo", "acao", "impacto"),
}
EMOCAO = _mapa({
    "susto": "de_repente|do_nada|assust|susto|gritou|grito|apavor|panico|socorro|suddenly|out_of_nowhere|scream|terrif|panic|jump|gasp|freeze|froze|snaps?$|slam",
    "luta": "lut[ao]|soco|porrada|batalh|atac|derrot|fight|punch|attack|battle|smash|crush",
    "pressa": "corre|corri$|corria|fug|depressa|rapido|atrasad|escap|run$|running|runs$|ran$|chas|hurry|escape|sprint|late$",
    "medo": "medo|escur|sombr|monstr|criatur|fantasm|terror|sozinh|fear|afraid|scar[ey]|dark|shadow|monster|creature|ghost|alone|whisper|teeth|sussurr",
    "magia": "magi|feitic|encant|portal|poder|brilh|varinha|magic|spell|portal|power|glow|enchant|wish",
    "misterio": "estranh|misteri|segred|descobr|sumiu|desaparec|porta_trancada|curios|strange|weird|secret|mystery|vanish|disappear|notice|odd$|nobody|empty|silen",
    "raiva": "raiva|brav[oa]|furi|irrit|grit[ao]|odi[ao]|angry|furious|mad$|yell|rage|hate",
    "vergonha": "vergonha|mico|constrang|vexame|embarrass|awkward|blush|asham",
    "piada": "piada|engracad|rindo|riu|ri$|kkk|zoei|zoando|ridicul|joke|funny|laugh|ridiculous|hilarious|lol$|awful_at",
    "vitoria": "venc|ganh|consegu|ideia|genial|campeao|vitori|win$|wins$|won$|victory|champion|genius|idea|brilliant|made_it|success",
    "tristeza": "trist|chor|perdeu|perdi$|saudade|morr|sad$|cry|cries|tears|lost|lose$|miss$|goodbye|died|dead",
    "alegria": "feliz|alegr|sorri|festa|amig|ador[ao]|presente|happy|smil|party|friend|love|gift|joy",
    "cansaco": "cansad|sono|dorm|tedi|preguic|tired|sleep|bored|yawn|lazy",
})
GESTO = _mapa({
    "apontar": "apont|olha_ali|aquel[ea]|point|look_at|over_there", "comemorar": "comemor|venc|ganh|consegu|celebrat|won$|win$|victory|made_it",
    "pensar": "pens[oa]|sera_que|ideia|planej|think|wonder|idea|plan$|decide", "ombros": "nao_sei|sei_la|tanto_faz|sem_saber|don_?.?t_know|whatever|no_idea|shrug",
    "medo": "medo|apavor|trem[eiu]|terrif|afraid|trembl|shak|scared", "boca": "de_repente|susto|chocad|nao_acredit|gasp|suddenly|can_?.?t_believe|shock",
    "psiu": "silenci|quiet[oa]|sussurr|segredo|quiet|whisper|hush|secret", "telefone": "ligou|ligacao|telefon|atend|phone_rings|call(?:s|ed|ing)$|answer_the",
    "celular": "celular|mensagem|video|internet|foto|phone|text(?:s|ed)?$|message|screen|selfie", "explicar": "explic|porque|entao|regra|explain|because|rule|means",
    "cabeca": "burr|esquec|erro$|errad|droga|forgot|wrong|mistake|oops|stupid|headache", "empurrar": "empurr|push|shove", "puxar": "pux[oa]|pull|drag",
    "acenar": "oi$|ola$|tchau|acen|hello|hi$|bye|wave", "bater": "bat[eu]$|bateu|soco|knock|hit$|hits$|punch|bang", "abertos": "o_que$|como_assim|impossivel|what$|how$|impossible|everything",
    "guarda": "brav[oa]|proibid|angry|forbidden|guard", "tocar": "toc[ao]u?$|encost|abr[eiu]|bot[ao]o|touch|open|button|press",
    "testa": "vergonha|mico|embarrass|awkward|facepalm", "sorrateiro": "escondid|devagar|sneak|slowly|tiptoe|quietly|creep_past", "cobrir": "escond[eiou]|hid(?:e|ing)|cover",
    "abracar": "abrac|hug", "fuga": "fug|escap|flee",
})
# som no instante exato da palavra; o peso diz quem ganha quando ha muitos
SOM = _mapa({
    "explosao": "explo|bomba|boom|bomb|blow", "trovao": "trovao|trovej|raio$|tempestad|thunder|lightning|storm", "rugido": "rug[ie]|urr[ao]|roar|growl|monster_wakes|howl",
    "porta_bate": "bate_a_porta|bateu_a_porta|slams?$|slammed", "porta_abre": "abr\\w+_a_porta|a_porta_abr|porta$|door$|doors$|gate$",
    "batida": "bater\\w*_na_porta|toc[- ]toc|knock", "vidro_quebra": "quebr|vidro|espelh|shatter|glass|mirror|breaks?$|crack",
    "passos_piso": "passos|pisad|footstep|steps$|walk", "corre_desenho": "corr[eio]u?$|correndo|run$|runs$|running|sprint|ran$",
    "queda_apito": "cai$|caiu|caindo|despenc|escorreg|fall|falls$|fell|slip|drop", "agua_cai": "agua|pisc?ina|lago$|mar$|water|splash|lake|ocean|sea$",
    "celular": "celular|mensagem|notific|phone|message|text(?:s|ed)$", "telefone_toca": "telefone|phone_rings|ringing", "relogio": "relogio|minuto|segundos|clock|minutes|seconds|midnight|meia-noite",
    "coracao": "coracao|heart", "moedas": "dinheiro|moeda|rico$|ouro|money|coin|rich|gold", "palmas": "aplau|palmas|plateia|applau|crowd_goes|clap",
    "feitico": "magi|feitic|portal|varinha|magic|spell|portal|wand", "soco": "soco|chut|punch|kick|hits?$", "impacto": "gigant|enorme|chao_trem|terremoto|giant|huge|massive|earthquake|colossal|ground_shakes",
    "sininho": "sino$|sinal$|bell", "mola": "pul[ao]|salt[ao]|jump|bounce|leap", "erro": "errad|erro$|falh|wrong|error|fail|denied", "acerto": "certo$|certa$|acert|correct|right_answer",
    "tranca": "tranc|cadead|lock", "maquina": "maquina|motor$|robo|machine|engine|robot", "estatico": "radio|televisao|tv$|static|signal", "foto": "foto|photo|picture|selfie",
    "folha": "papel|carta|bilhete|livro|paper|letter|note$|book|page", "sussurro": "sussurr|whisper", "metal": "metal|espada|sword|steel|chain", "descarga": "banheiro|privada|toilet",
    "arroto": "arrot|burp", "bocada": "com[ei]u?$|mord|comida|bite|eat$|eats$|food|snack|chew", "ronco": "ronc|dorm[ei]|snor|asleep|sleeping", "queda_livre": "abismo|buraco|abyss|pit$|hole$",
    "fogo": "fogo|fogueir|incendi|fire$|flame|burn", "vento_longo": "vento|wind$|blizzard", "chuva": "chuv|rain",
})
OBJETO = _mapa({"CEL": "celular|phone", "LIVRO": "livro|diario|book|diary", "PROVA": "prova|papel|carta|bilhete|folheto|mapa|test$|paper|letter|note$|map$", "CHAVE": "chave|key$", "DINHEIRO": "dinheiro|money|cash",
                "CAIXA": "caixa|pacote|encomenda|box$|package", "PIZZA": "pizza", "VARINHA": "varinha|wand", "SACOLA": "sacola|mochila|bag$|backpack", "CONTROLE": "videogame|controle|controller|gamepad", "BOLA": "bola$|ball$"})
LUGAR = _mapa({
    "escola": "escol|sala_de_aula|professor|prova_de|aula$|recreio|school|classroom|teacher|homework|class$", "hospital": "hospital|medic[oa]|enferm|doctor|nurse|clinic",
    "castelo": "castelo|palacio|reino|rei$|rainha|princes|castle|palace|kingdom|king$|queen$", "feira": "feira|barraca|festival|aldeia|vila$|vilarejo|festa_da|fair$|village|market_stall",
    "magia": "magia|bruxo|bruxa|biblioteca|torre$|wizard|witch|library|spell", "floresta": "florest|mata$|arvore|acampa|bosque|forest|woods|tree|camp",
    "praca": "praca|parque|park$|playground|town_square", "loja": "loja|mercado|shopping|supermercado|store|shop$|mall|supermarket",
    "restaurante": "restaurante|lanchonete|jantar|garcom|restaurant|diner|cafe|waiter", "quadra": "quadra|futebol|jogo_de_bola|basquete|court$|soccer|basketball|stadium",
    "escritorio": "escritorio|empresa|chefe|reuniao|office|boss|meeting|work$", "concessionaria": "concessionaria|carro_novo|dealership|new_car",
    "mansao": "mansao|piscina|rico|mansion|pool$|villa", "avenida": "rua$|avenida|cidade|calcada|transito|street|city|avenue|sidewalk|traffic|downtown",
    "dormitorio": "quarto$|cama$|acord|bedroom|bed$|wake|woke", "ap": "casa$|apartamento|sala$|sofa|home$|house|apartment|couch|living_room|basement",
    "nave": "nave|estacao_espacial|bunker|instalacao|corredor|laboratorio|spaceship|space_station|bunker|facility|corridor|hallway|lab$|laboratory|elevator|airlock",
    "caverna": "cavern|mina$|subterr|tunel|tumba|cave$|cavern|mine$|underground|tunnel|tomb|dungeon", "ilha": "ilha|nuvens|ceu$|flutuant|island|clouds|sky$|floating",
    "praia": "praia|areia|beach|sand$|shore",
})
HORA = _mapa({"noite": "noite|escur|madrugada|meia-noite|lua$|night|dark|midnight|moon|a\\.?m\\.?$", "tarde": "tarde$|entardecer|por_do_sol|sunset|evening|dusk|afternoon", "dia": "manha|dia$|sol$|meio-dia|morning|noon|sunny|day$"})
BICHO = _mapa({"ESPINHO": "monstr|gigante|fera|colosso|monster|giant|beast|titan", "VULTO": "sombra|vulto|fantasma|shadow|ghost|figure|stranger|silhouette|entity", "OLHUDO": "olho$|olhos_no|vigia|drone|eye$|watcher|observer",
               "GOSMA": "gosma|slime|geleia|meleca|blob|goo$", "GOLEM": "golem|estatua|rocha_viva|statue|stone_giant", "ROBOZAO": "robo$|robo_gigante|robot|android"})
# acontecimento magico em 3D (visual aprovado); portal nasce de COISA
MAGICO = _mapa({"explosao": "explo[ds]|estour|boom|blew_up|blast", "raio": "raio$|raios$|relampag|lightning", "vortice": "vortice|redemoinho|furac|vortex|whirlwind|o_ceu_(?:abriu|rasgou)",
                "papeis": "paginas_vo|papeis_vo|livros_vo|pages_fl|papers_fl", "destrocos": "desab|desmoron|terremot|chao_trem|collaps|earthquake|ground_shakes|ceiling_fall",
                "espiral": "transform|virou_um|levit|flutu|morph|float", "aura": "poder$|poderes|superpoder|aura$|energia|powers?$|energy", "faiscas": "faisc|vagalume|poeira_magica|spark|firefl|fairy_dust"})
COISA = _mapa({"PORTAL": "portal", "PORTA": "porta$|portas$|door$|doors$|gate$", "BAU": "bau$|tesouro|cofre|chest$|treasure", "ORBE": "orbe|esfera|cristal|orb$|sphere|crystal"})
PAPEL = _mapa({  # palavra comum -> pessoa pronta do elenco
    "PROFESSOR": "professor|teacher", "MEDICO": "medico|doctor$", "MEDICA": "medica|doutora", "ENFERMEIRO": "enfermeir|nurse", "CHEFE": "chefe|patrao|boss", "GARCOM": "garcom|waiter", "MESTRE": "mago|bruxo|wizard|master",
    "MAGA": "bruxa|witch", "SEGURANCA": "seguranca|guarda|policial|guard$|police|cop$", "VO": "avo$|vovo$|velho$|senhor$|grandpa|old_man", "VOVO": "vo$|velha$|senhora$|grandma|old_woman", "RENATA": "mae$|mom$|mother",
    "MARCOS": "pai$|dad$|father", "VENDEDORA": "vendedor|clerk|cashier", "DUDA": "irma$|garota|menina|sister|girl", "THEO": "irmao$|garoto|menino|brother|boy$", "BRUNA": "amiga", "CAIO": "amigo|friend"})
FEMININO = _re("mae|avo|amiga|irma|garota|menina|senhora|moca|professora|medica|bruxa|she$|her$|girl|mom|sister|woman|lady|queen|witch")


def achar(mapa, txt, todos=False):
    """Primeira chave (ou todas, em ordem de aparicao) cujo radical aparece no texto."""
    t = limpa(txt)
    r = sorted((m.start(), i, k) for i, (k, x) in enumerate(mapa) for m in [x.search(t)] if m)
    return [k for _, _, k in r] if todos else (r[0][2] if r else None)


def onde(mapa, palavras):
    """[(indice da palavra, chave)] numa lista de palavras; expressoes de mais de uma palavra tambem valem."""
    t, ini = "", []
    for w in palavras:
        ini.append(len(t))
        t += limpa(w) + " "
    r = []
    for k, x in mapa:
        for m in x.finditer(t):
            r.append((max(i for i, a in enumerate(ini) if a <= m.start()), k))
    return sorted(r)


def emocao(txt):
    """A emocao mais forte do trecho: a que tem mais palavras; empate fica com a primeira da tabela."""
    t = limpa(txt)
    n = [(len(x.findall(t)), -i, k) for i, (k, x) in enumerate(EMOCAO)]
    m = max(n)
    return m[2] if m[0] else None
