import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

from arvore_rubro_negra import ArvoreRubroNegra, VERMELHO

PASTA_IMAGENS = "imagens"

COR_VERMELHO = "#c0392b"
COR_PRETO = "#1f1f1f"
COR_ARESTA = "#7f8c8d"
COR_DESTAQUE = "#f1c40f"
COR_NO_234 = "#dfe9f3"
COR_BORDA_234 = "#2c3e50"
COR_DUPLICADO = "#2e5e8c"


def _salvar(fig, arquivo, pasta):
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, arquivo)
    fig.savefig(caminho, dpi=130, bbox_inches="tight")
    plt.close(fig)
    return caminho


def _figura_vazia(titulo, arquivo, pasta):
    fig, ax = plt.subplots(figsize=(5, 2))
    ax.text(0.5, 0.5, "árvore vazia", ha="center", va="center", fontsize=12)
    ax.set_title(titulo, fontsize=11)
    ax.axis("off")
    return _salvar(fig, arquivo, pasta)


# ---------------- Rubro-Negra ----------------

def desenhar_rubro_negra(arv, titulo, arquivo, destaque=None, pasta=PASTA_IMAGENS):
    if arv.raiz is arv.NIL:
        return _figura_vazia(titulo, arquivo, pasta)

    # x = posição no percurso em ordem, y = profundidade. Garante que nenhum nó se sobrepõe.
    profundidade = {arv.raiz: 0}
    fila = [arv.raiz]
    while fila:
        no = fila.pop(0)
        for filho in (no.esq, no.dir):
            if filho is not arv.NIL:
                profundidade[filho] = profundidade[no] + 1
                fila.append(filho)
    ordem = arv.em_ordem()
    pos = {no: (i * 1.0, -profundidade[no] * 1.25) for i, no in enumerate(ordem)}

    n = len(ordem)
    h = max(profundidade.values()) + 1
    fig, ax = plt.subplots(figsize=(max(6, n * 0.48), max(3, h * 1.05)))

    for no in ordem:
        x, y = pos[no]
        for filho in (no.esq, no.dir):
            if filho is not arv.NIL:
                fx, fy = pos[filho]
                ax.plot([x, fx], [y, fy], color=COR_ARESTA, lw=1.2, zorder=1)

    raio = 0.38
    for no in ordem:
        x, y = pos[no]
        cor = COR_VERMELHO if no.cor == VERMELHO else COR_PRETO
        borda = COR_DESTAQUE if no.chave == destaque else "white"
        espessura = 3 if no.chave == destaque else 1
        ax.add_patch(Circle((x, y), raio, facecolor=cor, edgecolor=borda, lw=espessura, zorder=2))
        ax.text(x, y, str(no.chave), color="white", ha="center", va="center",
                fontsize=8.5, fontweight="bold", zorder=3)
        if no.ocorrencias > 1:
            ax.text(x, y - raio - 0.17, f"x{no.ocorrencias}", color=COR_DUPLICADO,
                    ha="center", va="center", fontsize=7.5, fontweight="bold", zorder=3)

    subtitulo = f"{n} nós | altura {h} | altura negra {arv.altura_negra()} | folhas NIL omitidas"
    ax.set_title(f"{titulo}\n{subtitulo}", fontsize=10.5)
    ax.set_xlim(-0.8, n - 0.2)
    ax.set_ylim(-(h - 1) * 1.25 - 0.8, 0.7)
    ax.set_aspect("equal")
    ax.axis("off")
    return _salvar(fig, arquivo, pasta)


# ---------------- 2-3-4 ----------------

LARGURA_CELULA = 0.95
ALTURA_NO = 0.55
ESPACO_FOLHAS = 0.6
ESPACO_NIVEIS = 1.5


def desenhar_234(arv, titulo, arquivo, destaque=None, pasta=PASTA_IMAGENS):
    if not arv.raiz.chaves:
        return _figura_vazia(titulo, arquivo, pasta)

    centro = {}
    nivel_de = {}
    cursor = [0.0]

    # Folhas ficam lado a lado da esquerda para a direita; cada nó interno fica
    # centralizado entre o primeiro e o último filho.
    def posicionar(no, nivel):
        nivel_de[no] = nivel
        largura = len(no.chaves) * LARGURA_CELULA
        if no.folha:
            centro[no] = cursor[0] + largura / 2
            cursor[0] += largura + ESPACO_FOLHAS
            return
        for filho in no.filhos:
            posicionar(filho, nivel + 1)
        centro[no] = (centro[no.filhos[0]] + centro[no.filhos[-1]]) / 2

    posicionar(arv.raiz, 0)
    total_niveis = max(nivel_de.values()) + 1
    largura_total = cursor[0] - ESPACO_FOLHAS

    fig, ax = plt.subplots(figsize=(max(6, largura_total * 0.55), max(2.6, total_niveis * 1.35)))

    def y_do(no):
        return -nivel_de[no] * ESPACO_NIVEIS

    for no in centro:
        if no.folha:
            continue
        esquerda = centro[no] - len(no.chaves) * LARGURA_CELULA / 2
        y = y_do(no)
        for j, filho in enumerate(no.filhos):
            x0 = esquerda + j * LARGURA_CELULA
            ax.plot([x0, centro[filho]], [y - ALTURA_NO / 2, y_do(filho) + ALTURA_NO / 2],
                    color=COR_ARESTA, lw=1.1, zorder=1)

    for no in centro:
        esquerda = centro[no] - len(no.chaves) * LARGURA_CELULA / 2
        y = y_do(no)
        for j, chave in enumerate(no.chaves):
            x0 = esquerda + j * LARGURA_CELULA
            fundo = COR_DESTAQUE if chave == destaque else COR_NO_234
            ax.add_patch(Rectangle((x0, y - ALTURA_NO / 2), LARGURA_CELULA, ALTURA_NO,
                                   facecolor=fundo, edgecolor=COR_BORDA_234, lw=1.2, zorder=2))
            ax.text(x0 + LARGURA_CELULA / 2, y, str(chave), ha="center", va="center",
                    fontsize=8.5, fontweight="bold", color=COR_BORDA_234, zorder=3)
            qtd = len(no.registros[j])
            if qtd > 1:
                ax.text(x0 + LARGURA_CELULA / 2, y - ALTURA_NO / 2 - 0.17, f"x{qtd}",
                        ha="center", va="center", fontsize=7.5, fontweight="bold",
                        color=COR_DUPLICADO, zorder=3)

    nos = len(centro)
    subtitulo = f"{arv.tamanho} chaves em {nos} nós | altura {arv.altura()} | todas as folhas no nível {total_niveis}"
    ax.set_title(f"{titulo}\n{subtitulo}", fontsize=10.5)
    ax.set_xlim(-0.4, largura_total + 0.4)
    ax.set_ylim(-(total_niveis - 1) * ESPACO_NIVEIS - 0.8, 0.7)
    ax.set_aspect("equal")
    ax.axis("off")
    return _salvar(fig, arquivo, pasta)


def desenhar(arv, titulo, arquivo, destaque=None, pasta=PASTA_IMAGENS):
    if isinstance(arv, ArvoreRubroNegra):
        return desenhar_rubro_negra(arv, titulo, arquivo, destaque, pasta)
    return desenhar_234(arv, titulo, arquivo, destaque, pasta)
