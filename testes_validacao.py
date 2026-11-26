import random
import sys
from collections import Counter

from arvore_rubro_negra import ArvoreRubroNegra, VERMELHO, PRETO
from arvore_234 import Arvore234, MAX_CHAVES
from dados_estacoes import (ORDEM_CADASTRO, LEITURAS_EXTRAS, DESATIVACOES,
                            leitura_inicial, leitura_extra)


class FalhaInvariante(Exception):
    pass


def exigir(condicao, mensagem):
    if not condicao:
        raise FalhaInvariante(mensagem)


# ---------------- invariantes da Rubro-Negra ----------------

def validar_rubro_negra(arv):
    nil = arv.NIL
    exigir(nil.cor == PRETO, "sentinela NIL deixou de ser preta")
    exigir(arv.raiz.cor == PRETO, "raiz não é preta")
    if arv.raiz is not nil:
        exigir(arv.raiz.pai is nil, "pai da raiz não é NIL")

    contagem = [0]

    def visitar(no, minimo, maximo):
        if no is nil:
            return 1
        contagem[0] += 1
        exigir(no.cor in (VERMELHO, PRETO), f"cor inválida em {no.chave}")
        exigir(minimo is None or no.chave > minimo, f"ordem BST violada em {no.chave}")
        exigir(maximo is None or no.chave < maximo, f"ordem BST violada em {no.chave}")
        exigir(len(no.registros) >= 1, f"nó {no.chave} sem registros")
        if no.esq is not nil:
            exigir(no.esq.pai is no, f"ponteiro pai errado em {no.esq.chave}")
        if no.dir is not nil:
            exigir(no.dir.pai is no, f"ponteiro pai errado em {no.dir.chave}")
        if no.cor == VERMELHO:
            exigir(no.esq.cor == PRETO and no.dir.cor == PRETO,
                   f"dois vermelhos seguidos em {no.chave}")
        he = visitar(no.esq, minimo, no.chave)
        hd = visitar(no.dir, no.chave, maximo)
        exigir(he == hd, f"altura negra diferente abaixo de {no.chave} ({he} x {hd})")
        return he + (1 if no.cor == PRETO else 0)

    altura_negra = visitar(arv.raiz, None, None) - 1
    exigir(altura_negra == arv.altura_negra(), "altura negra calculada diverge do método da árvore")
    exigir(contagem[0] == arv.tamanho,
           f"tamanho registrado {arv.tamanho} difere dos nós contados {contagem[0]}")
    return altura_negra


# ---------------- invariantes da 2-3-4 ----------------

def validar_234(arv):
    raiz = arv.raiz
    if arv.tamanho == 0:
        exigir(not raiz.chaves and raiz.folha, "árvore vazia com raiz não vazia")
        return 0

    profundidades_folhas = set()
    contagem = [0]

    def visitar(no, nivel, minimo, maximo):
        n = len(no.chaves)
        exigir(1 <= n <= MAX_CHAVES, f"nó com {n} chaves: {no.chaves}")
        exigir(len(no.registros) == n, f"registros fora de sincronia em {no.chaves}")
        exigir(all(len(r) >= 1 for r in no.registros), f"chave sem registro em {no.chaves}")
        exigir(all(no.chaves[j] < no.chaves[j + 1] for j in range(n - 1)),
               f"chaves fora de ordem em {no.chaves}")
        exigir(minimo is None or no.chaves[0] > minimo, f"limite inferior violado em {no.chaves}")
        exigir(maximo is None or no.chaves[-1] < maximo, f"limite superior violado em {no.chaves}")
        contagem[0] += n
        if no.folha:
            profundidades_folhas.add(nivel)
            return
        exigir(len(no.filhos) == n + 1, f"nó {no.chaves} com {len(no.filhos)} filhos")
        limites = [minimo] + no.chaves + [maximo]
        for j, filho in enumerate(no.filhos):
            visitar(filho, nivel + 1, limites[j], limites[j + 1])

    visitar(raiz, 1, None, None)
    exigir(len(profundidades_folhas) == 1,
           f"folhas em níveis diferentes: {sorted(profundidades_folhas)}")
    exigir(contagem[0] == arv.tamanho,
           f"tamanho registrado {arv.tamanho} difere das chaves contadas {contagem[0]}")
    return profundidades_folhas.pop()


def validar(arv):
    if isinstance(arv, ArvoreRubroNegra):
        return validar_rubro_negra(arv)
    return validar_234(arv)


# ---------------- cenários ----------------

def cenario_estacoes(classe):
    arv = classe()
    referencia = {}
    verificacoes = 0

    for codigo in ORDEM_CADASTRO:
        arv.inserir(codigo, leitura_inicial(codigo))
        referencia[codigo] = 1
        validar(arv)
        verificacoes += 1
    exigir(len(arv) >= 25, "menos de 25 nós inseridos")
    exigir(arv.chaves() == sorted(referencia), "percurso em ordem incorreto após inserções")

    for codigo, cota, data in LEITURAS_EXTRAS:
        tamanho_antes = len(arv)
        criou = arv.inserir(codigo, leitura_extra(codigo, cota, data))
        exigir(criou is False, f"duplicado {codigo} criou nó novo")
        exigir(len(arv) == tamanho_antes, "duplicado alterou o número de nós")
        referencia[codigo] += 1
        validar(arv)
        verificacoes += 1

    for codigo, ocorrencias in referencia.items():
        regs = arv.buscar(codigo)
        exigir(regs is not None and len(regs) == ocorrencias,
               f"busca de {codigo} devolveu {regs and len(regs)} registros, esperado {ocorrencias}")
        exigir(all(r.codigo == codigo for r in regs), f"registro trocado na chave {codigo}")
    exigir(arv.buscar(999) is None, "busca de chave inexistente não devolveu None")

    # Remover uma leitura de estação duplicada não pode mexer na estrutura.
    forma_antes = arv.chaves()
    exigir(arv.remover(413) is True, "remoção de registro duplicado falhou")
    referencia[413] -= 1
    exigir(arv.chaves() == forma_antes and 413 in arv, "remoção de registro removeu o nó")
    validar(arv)
    verificacoes += 1

    for codigo in DESATIVACOES:
        exigir(arv.remover(codigo, todas=True), f"remoção de {codigo} falhou")
        del referencia[codigo]
        exigir(codigo not in arv, f"{codigo} continua na árvore após remoção")
        validar(arv)
        verificacoes += 1
        exigir(arv.chaves() == sorted(referencia), f"conteúdo errado após remover {codigo}")

    exigir(arv.remover(999) is False, "remoção de chave inexistente retornou True")
    for codigo in sorted(referencia):
        exigir(len(arv.buscar(codigo)) == referencia[codigo], f"registros perdidos em {codigo}")

    restantes = list(referencia)
    random.Random(7).shuffle(restantes)
    for codigo in restantes:
        arv.remover(codigo, todas=True)
        validar(arv)
        verificacoes += 1
    exigir(len(arv) == 0 and arv.chaves() == [], "árvore não ficou vazia")
    return verificacoes, Counter(t for t, _ in arv.eventos)


def estresse(classe, semente, operacoes, faixa):
    rng = random.Random(semente)
    arv = classe()
    referencia = {}
    eventos = Counter()
    for passo in range(operacoes):
        chave = rng.randint(1, faixa)
        acao = rng.random()
        if acao < 0.55:
            arv.inserir(chave, (chave, passo))
            referencia.setdefault(chave, []).append((chave, passo))
        elif acao < 0.65 and chave in referencia:
            arv.remover(chave)
            if len(referencia[chave]) > 1:
                referencia[chave].pop()
            else:
                del referencia[chave]
        else:
            removeu = arv.remover(chave, todas=True)
            exigir(removeu == (chave in referencia), f"retorno errado ao remover {chave}")
            referencia.pop(chave, None)
        validar(arv)
        if passo % 50 == 0:
            exigir(arv.chaves() == sorted(referencia), f"conteúdo divergente no passo {passo}")
            for k in rng.sample(range(1, faixa + 1), 5):
                exigir(arv.buscar(k) == referencia.get(k), f"busca divergente de {k} no passo {passo}")
    exigir(arv.chaves() == sorted(referencia), "conteúdo final divergente")
    eventos.update(t for t, _ in arv.eventos)
    return eventos


def isomorfismo(semente):
    rng = random.Random(semente)
    arv = Arvore234()
    for _ in range(400):
        k = rng.randint(1, 600)
        if rng.random() < 0.7:
            arv.inserir(k, k)
        else:
            arv.remover(k, todas=True)
        rn = arv.para_rubro_negra()
        altura_negra = validar_rubro_negra(rn)
        altura_234 = validar_234(arv)
        exigir(altura_negra == altura_234,
               f"altura negra {altura_negra} difere da altura da 2-3-4 {altura_234}")
        exigir(rn.chaves() == arv.chaves(), "conversão mudou o conteúdo")


CASOS_RN = [
    "duplicado", "remocao_registro", "rotacao_esq", "rotacao_dir",
    "ins_caso1_recoloracao", "ins_caso2_joelho", "ins_caso3_linha",
    "rem_caso1_irmao_vermelho", "rem_caso2_recoloracao",
    "rem_caso3_sobrinho_proximo", "rem_caso4_sobrinho_distante",
]
CASOS_234 = [
    "duplicado", "remocao_registro", "split", "split_raiz", "remocao_folha",
    "troca_predecessor", "troca_sucessor", "fusao",
    "emprestimo_irmao_esq", "emprestimo_irmao_dir", "raiz_encolheu",
]


def executar(nome, funcao):
    try:
        resultado = funcao()
    except FalhaInvariante as erro:
        print(f"[FALHOU] {nome}: {erro}")
        return False, None
    print(f"[OK]     {nome}")
    return True, resultado


def main():
    tudo_ok = True
    cobertura = {"Rubro-Negra": Counter(), "2-3-4": Counter()}

    for rotulo, classe in (("Rubro-Negra", ArvoreRubroNegra), ("2-3-4", Arvore234)):
        ok, res = executar(f"{rotulo}: cenário das estações (30 nós, duplicados, 12 desativações)",
                           lambda c=classe: cenario_estacoes(c))
        tudo_ok &= ok
        if ok:
            verificacoes, eventos = res
            cobertura[rotulo].update(eventos)
            print(f"         invariantes conferidas {verificacoes} vezes")

        for semente in (1, 2, 3):
            ok, eventos = executar(f"{rotulo}: estresse aleatório, semente {semente} (3000 operações)",
                                   lambda c=classe, s=semente: estresse(c, s, 3000, 400))
            tudo_ok &= ok
            if ok:
                cobertura[rotulo].update(eventos)

        ok, eventos = executar(f"{rotulo}: chaves crescentes 1..500 e remoção decrescente",
                               lambda c=classe: sequencial(c))
        tudo_ok &= ok
        if ok:
            cobertura[rotulo].update(eventos)

    ok, _ = executar("Isomorfismo: 2-3-4 convertida é Rubro-Negra válida (400 passos)",
                     lambda: isomorfismo(11))
    tudo_ok &= ok

    print("\nCobertura dos casos de balanceamento (quantas vezes cada caso ocorreu):")
    for rotulo, casos in (("Rubro-Negra", CASOS_RN), ("2-3-4", CASOS_234)):
        print(f"  {rotulo}")
        for caso in casos:
            n = cobertura[rotulo][caso]
            marca = "ok" if n > 0 else "NUNCA OCORREU"
            print(f"    {caso:<30}{n:>7}  {marca}")
            tudo_ok &= n > 0

    print("\nResultado:", "todos os testes passaram" if tudo_ok else "há falhas")
    return 0 if tudo_ok else 1


def sequencial(classe):
    arv = classe()
    for k in range(1, 501):
        arv.inserir(k, k)
        validar(arv)
    for k in range(500, 0, -1):
        arv.remover(k)
        validar(arv)
    exigir(len(arv) == 0, "árvore não ficou vazia")
    return Counter(t for t, _ in arv.eventos)


if __name__ == "__main__":
    sys.exit(main())
