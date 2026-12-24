"""GUARDA DOS TRES MOTORES: diz o que mudou em relacao a versao estavel de cada perfil e abre a versao estavel sem tocar na atual.

python3 producao/motor.py conferir [PERFIL]              arquivos do perfil iguais aos da versao estavel? (sai com 1 se algo mudou sem aceite)
python3 producao/motor.py quem ARQUIVO...                quais perfis usam esses arquivos (rodar ANTES de editar)
python3 producao/motor.py abrir PERFIL /abs/PASTA        copia inteira da versao estavel numa pasta nova
python3 producao/motor.py aceitar PERFIL ARQUIVO MOTIVO  registra uma mudanca JA TESTADA nesse perfil (a versao estavel continua a mesma)

Registro: perfis/motores.json. Arquivo que so existe na versao atual nao conta como mudanca."""
import json
import os
import subprocess
import sys

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(M)
REG = M + "/perfis/motores.json"


def git(*a, ok=False):
    r = subprocess.run(["git", "-C", RAIZ, *a], capture_output=True)
    if r.returncode and not ok:
        raise SystemExit(f"git {a[0]}: " + r.stderr.decode()[-300:])
    return r.stdout if not r.returncode else None


def registro():
    return json.load(open(REG))


def caminho(p):
    """Caminho do registro (relativo ao motor) -> caminho no repositorio."""
    return os.path.normpath("arkidia-3d-engine/" + p) + ("/" if p.endswith("/") else "")


def versao(m):
    """Commit da versao estavel. Vale o commit anotado (nao muda nunca); a tag e so um nome para ele. Clone raso: busca so o que falta."""
    e = m["estavel"]
    for busca in (False, True):
        for r in (e["commit"], e["tag"]):
            if not r:
                continue
            if busca:
                git("fetch", "--quiet", "--depth", "1", "origin", f"refs/tags/{r}:refs/tags/{r}" if r == e["tag"] else r, ok=True)
            c = git("rev-parse", "--verify", "--quiet", r + "^{commit}", ok=True)
            if c:
                return c.decode().strip()
    raise SystemExit(f"versao estavel nao encontrada: {e}. Ver memoria/ARKIDIA_RESTORE_GUIDE.md")


def usa(m, arq):
    return any(arq.startswith(c) if c.endswith("/") else arq == c for c in map(caminho, m["arquivos"]))


def conferir(nome, m):
    """[(arquivo, situacao)]; situacao: mudou, sumiu ou aceito."""
    r, antes = [], []
    for l in git("ls-tree", "-r", "-z", versao(m)).decode().split("\0"):
        if l:
            h, a = l.split("\t", 1)
            if usa(m, a):
                antes.append((a, h.split()[2]))
    if not antes:
        raise SystemExit(nome + ": nenhum arquivo na versao estavel")
    ha = [a for a, _ in antes if os.path.isfile(f"{RAIZ}/{a}")]
    p = subprocess.run(["git", "-C", RAIZ, "hash-object", "--stdin-paths"], input="\n".join(ha).encode(), capture_output=True, check=True)
    agora = dict(zip(ha, p.stdout.decode().split()))
    for a, h in antes:
        if agora.get(a) != h:
            ok = a in agora and m["aceitos"].get(a, {}).get("hash") == agora[a]
            r.append((a, "aceito" if ok else "mudou" if a in agora else "sumiu"))
    return len(antes), r


def main():
    R = registro()
    ms, (cmd, *a) = R["motores"], sys.argv[1:] or ["conferir"]
    if cmd == "conferir":
        ruim = 0
        for n in a or ms:
            total, r = conferir(n, ms[n])
            x = [f for f, s in r if s != "aceito"]
            ruim += len(x)
            print(f"{n}: {total} arquivos, {len(r) - len(x)} com mudanca testada, {len(x)} SEM ACEITE" + "".join(f"\n   {s}: {f}" for f, s in r))
        raise SystemExit(bool(ruim))
    if cmd == "quem":
        for f in a:
            f = os.path.relpath(os.path.realpath(f), os.path.realpath(RAIZ))
            q = [n for n in ms if usa(ms[n], f)]
            print(f"{f}: {', '.join(q) or 'nenhum'}" + ("   <- COMPARTILHADO: testar em todos" if len(q) > 1 else ""))
    elif cmd == "abrir":
        c, d = versao(ms[a[0]]), os.path.abspath(a[1])
        if os.path.exists(d) and os.listdir(d):
            raise SystemExit("a pasta precisa ser nova ou vazia: " + d)
        os.makedirs(d, exist_ok=True)
        subprocess.run(["tar", "-x", "-C", d], input=git("archive", c), check=True)
        print(f"{a[0]} ({c[:7]}) em {d}")
    elif cmd == "aceitar":
        f = os.path.relpath(os.path.realpath(a[1]), os.path.realpath(RAIZ))
        if not usa(ms[a[0]], f) or len(a) < 3:
            raise SystemExit("informe PERFIL, um ARQUIVO desse perfil e o MOTIVO com o teste feito")
        ms[a[0]]["aceitos"][f] = dict(hash=git("hash-object", RAIZ + "/" + f).decode().strip(), motivo=" ".join(a[2:]))
        json.dump(R, open(REG, "w"), ensure_ascii=False, indent=1)
        print("anotado:", f)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
