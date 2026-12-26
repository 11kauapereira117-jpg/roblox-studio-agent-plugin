"""fecha24.py: o fecha21.py (intocado) com os sons da V2.4. Se o episodio pedir `estilo_legenda` {fonte, tam, realce, contorno, margem}, usa so nele; sem isso a legenda padrao nao muda."""
import json, os, re, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import som24, fecha21
E = {}


def _cor(h): return f"&H{h[4:6]}{h[2:4]}{h[0:2]}&"
def _hora(s): s = max(0, s); return f"{int(s // 3600)}:{int(s // 60) % 60:02d}:{s % 60:05.2f}"
def legenda(L, w, h, arq):                                                  # frase curta, 1 ou 2 linhas ("|"), realce entre *asteriscos*
    e = h / 1920; cab = f"[Script Info]\nPlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,ScaleX,Spacing,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: L,{E['fonte']},{E['tam'] * e:.0f},&H00FFFFFF,{_cor(E['contorno'])[:-1].replace('&H', '&H00')},&H90000000,-1,100,{.5 * e:.1f},1,{8 * e:.1f},{3 * e:.1f},2,{90 * e:.0f},{90 * e:.0f},{E['margem'] * e:.0f}\n[Events]\nFormat: Layer,Start,End,Style,Text\n"
    for a, b, t in L:
        assert t.count("|") < 2, "no maximo duas linhas"; t = re.sub(r"\*(.+?)\*", lambda m: "{\\1c" + _cor(E["realce"]) + "}" + m[1] + "{\\1c&HFFFFFF&}", t).replace("|", "\\N"); cab += f"Dialogue: 0,{_hora(a)},{_hora(b)},L,{{\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}}{t}\n"
    open(arq, "w").write(cab)


if __name__ == "__main__":
    E.update(json.load(open(sys.argv[1])).get("estilo_legenda", {}))
    if E: fecha21.legenda = legenda
    fecha21.main(*sys.argv[1:])
