# monta.sh PASTA [CENA.gd] : V3.4 = V3.3 intacta + corpo34.py (joelhos, peso ao levantar, vida nas poses, linha de limite, medicao de contato)
A=$(cd "$(dirname "$0")"; pwd); bash $A/../v33/monta.sh $1 $2 && python3 $A/corpo34.py $1 || echo "SCRIPT ERROR: V3.4 nao encaixou"
