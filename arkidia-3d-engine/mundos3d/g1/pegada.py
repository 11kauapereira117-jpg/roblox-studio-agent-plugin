"""Quanto cada junta dobra para o dedo encostar num cilindro de raio R pousado na palma (eixo do cilindro atravessa a mao)."""
from boneco import *
CY = .125                                                                      # onde o cilindro pousa na palma, contado do punho (mais perto dos dedos, longe da manga)
def dobra(R, folga=.002):
    cy, cz, D = CY, PT + R, R + FT + folga; A, B = [], []
    for L1, L2 in FL:
        d = lambda y, z: math.hypot(y - cy, z - cz); a = 0
        while a < 100 and d(PL + L1 * cos(math.radians(a)), L1 * sin(math.radians(a))) > D: a += .25
        y, z = PL + L1 * cos(math.radians(a)), L1 * sin(math.radians(a)); b = 0
        while b < 95 and d(y + L2 * cos(math.radians(a + b)), z + L2 * sin(math.radians(a + b))) > D: b += .25
        A.append(a); B.append(b)
    return A, B
