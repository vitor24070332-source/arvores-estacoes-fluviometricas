import argparse
import glob
import os
from collections import Counter

from arvore_rubro_negra import ArvoreRubroNegra
from arvore_234 import Arvore234
from dados_estacoes import (ESTACOES, ORDEM_CADASTRO, LEITURAS_EXTRAS, DESATIVACOES,
                            leitura_inicial, leitura_extra)
from testes_validacao import validar, validar_rubro_negra
from visualizador import desenhar, PASTA_IMAGENS

DESCRICOES = {
    "ins_caso1_recoloracao": "caso 1 tio vermelho: recolore em {k}",
    "ins_caso2_joelho": "caso 2 joelho em {k}",
    "ins_caso3_linha": "caso 3 linha em {k}",
    "rotacao_esq": "rotação esq. em {k}",
    "rotacao_dir": "rotação dir. em {k}",
    "rem_caso1_irmao_vermelho": "caso 1 irmão vermelho (pai {k})",
    "rem_caso2_recoloracao": "caso 2 recolore irmão {k}",
    "rem_caso3_sobrinho_proximo": "caso 3 sobrinho próximo (irmão {k})",
    "rem_caso4_sobrinho_distante": "caso 4 sobrinho distante (irmão {k})",
    "split": "split, {k} sobe",
    "split_raiz": "nova raiz [{k}], altura +1",
    "remocao_folha": "tira {k} da folha",
    "troca_predecessor": "troca pelo predecessor {k}",
    "troca_sucessor": "troca pelo sucessor {k}",
    "fusao": "fusão com {k} do pai",
    "emprestimo_irmao_esq": "empréstimo do irmão esq. ({k} vai ao pai)",
    "emprestimo_irmao_dir": "empréstimo do irmão dir. ({k} vai ao pai)",
    "raiz_encolheu": "raiz vazia some, altura -1",
}

# Operações que viram imagem antes/depois. O terceiro campo é o evento interno
# em que se tira a foto intermediária (Rubro-Negra: antes do rebalanceamento).
FOTOS_RN = {
    ("inserir", 112): "insercao_bst",
    ("remover", 413): "remocao_bst",
    ("remover", 124): "remocao_bst",
}
FOTOS_234 = {
    ("inserir", 322): None,
    ("remover", 105): None,
    ("remover", 509): None,
}


class Demo:
    def __init__(self, pausar):
        self.pausar = pausar
        self.numero_imagem = 0
        self.imagens = []

    def pausa(self):
        if self.pausar:
            input("\n[Enter para continuar]")

    def titulo(self, texto):
        print("\n" + "=" * 78)
        print(texto)
        print("=" * 78)

    def foto(self, arv, prefixo, nome, titulo, destaque=None):
        self.numero_imagem += 1
        arquivo = f"{prefixo}_{self.numero_imagem:02d}_{nome}.png"
        self.imagens.append(desenhar(arv, titulo, arquivo, destaque))

    def descrever(self, eventos):
        partes = [DESCRICOES[t].format(k=k) for t, k in eventos if t in DESCRICOES]
        return "; ".join(partes) if partes else "sem rebalanceamento"

    def executar(self, arv, prefixo, operacao, chave, executar_op, fotos):
        alvo = (operacao, chave)
        fotografar = alvo in fotos
        evento_intermediario = fotos.get(alvo)
        if fotografar:
            self.foto(arv, prefixo, f"{operacao}_{chave}_antes",
                      f"Antes de {operacao} {chave}", chave)
            if evento_intermediario:
                def observador(tipo, k, a):
                    if tipo == evento_intermediario:
                        self.foto(a, prefixo, f"{operacao}_{chave}_sem_balancear",
                                  f"{operacao.capitalize()} {chave} antes do rebalanceamento", chave)
                arv.observador = observador

        inicio = len(arv.eventos)
        executar_op()
        arv.observador = None
        validar(arv)

        if fotografar:
            self.foto(arv, prefixo, f"{operacao}_{chave}_depois",
                      f"Depois de {operacao} {chave} (balanceada)", chave)
        return self.descrever(arv.eventos[inicio:]), fotografar

    def demonstrar(self, arv, nome, prefixo, fotos):
        self.titulo(f"{nome}: cadastro de {len(ORDEM_CADASTRO)} estações")
        for codigo in ORDEM_CADASTRO:
            texto, foto = self.executar(arv, prefixo, "inserir", codigo,
                                        lambda c=codigo: arv.inserir(c, leitura_inicial(c)), fotos)
            marca = " [imagem]" if foto else ""
            print(f"  + EST-{codigo} {ESTACOES[codigo][0]:<24} {texto}{marca}")
        print(f"\n  {len(arv)} estações na árvore, invariantes conferidas após cada inserção.")
        self.foto(arv, prefixo, "apos_insercoes", f"{nome} após {len(arv)} inserções")
        self.pausa()

        self.titulo(f"{nome}: leituras repetidas (mesma chave)")
        for codigo, cota, data in LEITURAS_EXTRAS:
            arv.inserir(codigo, leitura_extra(codigo, cota, data))
            print(f"  EST-{codigo}: nova leitura {cota} cm -> {len(arv.buscar(codigo))} registros no mesmo nó")
        print(f"  Número de nós continua {len(arv)}.")
        self.foto(arv, prefixo, "duplicados", f"{nome} com leituras repetidas (xN = registros no nó)")
        self.pausa()

        self.titulo(f"{nome}: busca")
        for codigo in (413, 118, 999):
            registros = arv.buscar(codigo)
            if registros is None:
                print(f"  buscar({codigo}) -> estação não cadastrada")
                continue
            print(f"  buscar({codigo}) -> {len(registros)} registro(s)")
            for r in registros:
                print(f"     {r}")

        chaves_antes = arv.chaves()
        arv.remover(413)
        print(f"\n  remover(413): leitura de 19:00 descartada, restam {len(arv.buscar(413))} "
              f"registros; estrutura igual: {arv.chaves() == chaves_antes}")
        self.pausa()

        self.titulo(f"{nome}: desativação de {len(DESATIVACOES)} estações")
        for codigo in DESATIVACOES:
            texto, foto = self.executar(arv, prefixo, "remover", codigo,
                                        lambda c=codigo: arv.remover(c, todas=True), fotos)
            marca = " [imagem]" if foto else ""
            print(f"  - EST-{codigo} {ESTACOES[codigo][0]:<24} {texto}{marca}")
        print(f"\n  {len(arv)} estações restantes, invariantes conferidas após cada remoção.")
        self.foto(arv, prefixo, "final", f"{nome} após as desativações")

        contagem = Counter(t for t, _ in arv.eventos if t in DESCRICOES)
        print("  Total de ajustes:", ", ".join(f"{t} {n}" for t, n in sorted(contagem.items())))
        self.pausa()


def limpar_imagens():
    for caminho in glob.glob(os.path.join(PASTA_IMAGENS, "*.png")):
        os.remove(caminho)


def main():
    parser = argparse.ArgumentParser(description="Índice de estações fluviométricas do Pará")
    parser.add_argument("--pausa", action="store_true", help="espera Enter entre as etapas")
    args = parser.parse_args()

    limpar_imagens()
    demo = Demo(args.pausa)

    demo.titulo("Índice de estações fluviométricas (rios do Pará)\n"
                "chave = código da estação | registro = leitura de cota | "
                "chave repetida = nova leitura")
    print(f"  {len(ESTACOES)} estações, {len(LEITURAS_EXTRAS)} leituras extras, "
          f"{len(DESATIVACOES)} desativações")
    demo.pausa()

    rn = ArvoreRubroNegra()
    demo.demonstrar(rn, "Rubro-Negra", "rn", FOTOS_RN)

    a234 = Arvore234()
    demo.demonstrar(a234, "2-3-4", "a234", FOTOS_234)

    demo.titulo("Isomorfismo: 2-3-4 final convertida em Rubro-Negra")
    convertida = a234.para_rubro_negra()
    altura_negra = validar_rubro_negra(convertida)
    print(f"  altura da 2-3-4 = {a234.altura()} | altura negra da convertida = {altura_negra}")
    print("  propriedades da Rubro-Negra válidas na árvore convertida")
    demo.foto(convertida, "iso", "234_convertida", "2-3-4 final vista como Rubro-Negra")

    print(f"\n{len(demo.imagens)} imagens em ./{PASTA_IMAGENS}/")
    for caminho in demo.imagens:
        print("  ", os.path.basename(caminho))


if __name__ == "__main__":
    main()
