# monta.sh PASTA [CENA.gd] : V3.3 = V3.2 (olho simples, tecido liso, andar com peso); os bonecos vem do gente33.py
A=$(cd "$(dirname "$0")"; pwd); C=${2:-$A/../v30/projeto/cena30.gd}; bash $A/../v32/monta.sh $1 $C || echo "SCRIPT ERROR: V3.2 nao encaixou"
grep -q "^func torcida27" $1/cena30.gd && sed -i "/^func torcida27/d" $1/cena30.gd || echo "SCRIPT ERROR: plateia de bloco nao encaixou"   # figurante blocado; o redondo fica so no estadio da V2.7
