VERMELHO = "V"
PRETO = "P"


class NoRN:
    # Estrutura do nó: chave + lista de registros + cor + três referências (esq, dir, pai).
    # Chave repetida não gera nó novo: o registro entra na lista e o contador é len(registros).
    __slots__ = ("chave", "registros", "cor", "esq", "dir", "pai")

    def __init__(self, chave, registro, cor, nil):
        self.chave = chave
        self.registros = [] if registro is None else [registro]
        self.cor = cor
        self.esq = nil
        self.dir = nil
        self.pai = nil

    @property
    def ocorrencias(self):
        return len(self.registros)


class ArvoreRubroNegra:
    def __init__(self):
        # Sentinela NIL única e preta no lugar de None: evita testes de None nas rotações
        # e no rebalanceamento da remoção (o NIL pode receber pai temporário).
        self.NIL = NoRN(None, None, PRETO, None)
        self.NIL.esq = self.NIL.dir = self.NIL.pai = self.NIL
        self.raiz = self.NIL
        self.tamanho = 0
        self.eventos = []
        self.observador = None

    def _registrar(self, tipo, chave=None):
        self.eventos.append((tipo, chave))
        if self.observador is not None:
            self.observador(tipo, chave, self)

    # ---------------- busca ----------------

    def _buscar_no(self, chave):
        x = self.raiz
        while x is not self.NIL and x.chave != chave:
            x = x.esq if chave < x.chave else x.dir
        return x

    def buscar(self, chave):
        no = self._buscar_no(chave)
        if no is self.NIL:
            return None
        return list(no.registros)

    def __contains__(self, chave):
        return self._buscar_no(chave) is not self.NIL

    def __len__(self):
        return self.tamanho

    # ---------------- rotações ----------------

    def _rotacionar_esq(self, x):
        y = x.dir
        x.dir = y.esq
        if y.esq is not self.NIL:
            y.esq.pai = x
        y.pai = x.pai
        if x.pai is self.NIL:
            self.raiz = y
        elif x is x.pai.esq:
            x.pai.esq = y
        else:
            x.pai.dir = y
        y.esq = x
        x.pai = y
        self._registrar("rotacao_esq", x.chave)

    def _rotacionar_dir(self, x):
        y = x.esq
        x.esq = y.dir
        if y.dir is not self.NIL:
            y.dir.pai = x
        y.pai = x.pai
        if x.pai is self.NIL:
            self.raiz = y
        elif x is x.pai.dir:
            x.pai.dir = y
        else:
            x.pai.esq = y
        y.dir = x
        x.pai = y
        self._registrar("rotacao_dir", x.chave)

    # ---------------- inserção ----------------

    def inserir(self, chave, registro):
        pai = self.NIL
        x = self.raiz
        while x is not self.NIL:
            if chave == x.chave:
                # DUPLICADO: a topologia não muda, só a lista de registros do nó cresce.
                x.registros.append(registro)
                self._registrar("duplicado", chave)
                return False
            pai = x
            x = x.esq if chave < x.chave else x.dir

        z = NoRN(chave, registro, VERMELHO, self.NIL)
        z.pai = pai
        if pai is self.NIL:
            self.raiz = z
        elif chave < pai.chave:
            pai.esq = z
        else:
            pai.dir = z
        self.tamanho += 1
        self._registrar("insercao_bst", chave)
        self._corrigir_insercao(z)
        self._registrar("fim_insercao", chave)
        return True

    def _corrigir_insercao(self, z):
        while z.pai.cor == VERMELHO:
            pai = z.pai
            avo = pai.pai
            if pai is avo.esq:
                tio = avo.dir
                if tio.cor == VERMELHO:
                    # Caso 1: tio vermelho -> recoloração e o problema sobe para o avô.
                    pai.cor = PRETO
                    tio.cor = PRETO
                    avo.cor = VERMELHO
                    self._registrar("ins_caso1_recoloracao", avo.chave)
                    z = avo
                else:
                    if z is pai.dir:
                        # Caso 2: tio preto e z forma "joelho" -> rotação no pai vira caso 3.
                        self._registrar("ins_caso2_joelho", z.chave)
                        z = pai
                        self._rotacionar_esq(z)
                        pai = z.pai
                    # Caso 3: tio preto e z em linha -> troca de cores e rotação no avô.
                    self._registrar("ins_caso3_linha", z.chave)
                    pai.cor = PRETO
                    avo.cor = VERMELHO
                    self._rotacionar_dir(avo)
            else:
                tio = avo.esq
                if tio.cor == VERMELHO:
                    pai.cor = PRETO
                    tio.cor = PRETO
                    avo.cor = VERMELHO
                    self._registrar("ins_caso1_recoloracao", avo.chave)
                    z = avo
                else:
                    if z is pai.esq:
                        self._registrar("ins_caso2_joelho", z.chave)
                        z = pai
                        self._rotacionar_dir(z)
                        pai = z.pai
                    self._registrar("ins_caso3_linha", z.chave)
                    pai.cor = PRETO
                    avo.cor = VERMELHO
                    self._rotacionar_esq(avo)
        # Regra 2: a raiz é sempre preta.
        self.raiz.cor = PRETO

    # ---------------- remoção ----------------

    def _transplantar(self, u, v):
        if u.pai is self.NIL:
            self.raiz = v
        elif u is u.pai.esq:
            u.pai.esq = v
        else:
            u.pai.dir = v
        v.pai = u.pai

    def _minimo(self, x):
        while x.esq is not self.NIL:
            x = x.esq
        return x

    def remover(self, chave, todas=False):
        z = self._buscar_no(chave)
        if z is self.NIL:
            return False

        # DUPLICADO na remoção: com mais de um registro, sai só o mais recente e o nó fica.
        # O nó só deixa a árvore quando sobra um registro ou quando todas=True.
        if z.ocorrencias > 1 and not todas:
            z.registros.pop()
            self._registrar("remocao_registro", chave)
            return True

        y = z
        cor_original = y.cor
        if z.esq is self.NIL:
            x = z.dir
            self._transplantar(z, z.dir)
        elif z.dir is self.NIL:
            x = z.esq
            self._transplantar(z, z.esq)
        else:
            # Dois filhos: o sucessor (mínimo da subárvore direita) ocupa o lugar de z.
            # O nó sucessor é movido inteiro, com sua lista de registros.
            y = self._minimo(z.dir)
            cor_original = y.cor
            x = y.dir
            if y.pai is z:
                x.pai = y
            else:
                self._transplantar(y, y.dir)
                y.dir = z.dir
                y.dir.pai = y
            self._transplantar(z, y)
            y.esq = z.esq
            y.esq.pai = y
            y.cor = z.cor

        self.tamanho -= 1
        self._registrar("remocao_bst", chave)
        # Só a saída de um nó preto quebra a altura negra; x passa a carregar um "preto extra".
        if cor_original == PRETO:
            self._corrigir_remocao(x)
        self._registrar("fim_remocao", chave)
        return True

    def _corrigir_remocao(self, x):
        while x is not self.raiz and x.cor == PRETO:
            if x is x.pai.esq:
                w = x.pai.dir
                if w.cor == VERMELHO:
                    # Caso 1: irmão vermelho -> rotação no pai para obter um irmão preto.
                    self._registrar("rem_caso1_irmao_vermelho", x.pai.chave)
                    w.cor = PRETO
                    x.pai.cor = VERMELHO
                    self._rotacionar_esq(x.pai)
                    w = x.pai.dir
                if w.esq.cor == PRETO and w.dir.cor == PRETO:
                    # Caso 2: irmão preto com filhos pretos -> recolore o irmão e sobe o preto extra.
                    self._registrar("rem_caso2_recoloracao", w.chave)
                    w.cor = VERMELHO
                    x = x.pai
                else:
                    if w.dir.cor == PRETO:
                        # Caso 3: sobrinho próximo vermelho -> rotação no irmão vira caso 4.
                        self._registrar("rem_caso3_sobrinho_proximo", w.chave)
                        w.esq.cor = PRETO
                        w.cor = VERMELHO
                        self._rotacionar_dir(w)
                        w = x.pai.dir
                    # Caso 4: sobrinho distante vermelho -> rotação no pai e fim do ajuste.
                    self._registrar("rem_caso4_sobrinho_distante", w.chave)
                    w.cor = x.pai.cor
                    x.pai.cor = PRETO
                    w.dir.cor = PRETO
                    self._rotacionar_esq(x.pai)
                    x = self.raiz
            else:
                w = x.pai.esq
                if w.cor == VERMELHO:
                    self._registrar("rem_caso1_irmao_vermelho", x.pai.chave)
                    w.cor = PRETO
                    x.pai.cor = VERMELHO
                    self._rotacionar_dir(x.pai)
                    w = x.pai.esq
                if w.dir.cor == PRETO and w.esq.cor == PRETO:
                    self._registrar("rem_caso2_recoloracao", w.chave)
                    w.cor = VERMELHO
                    x = x.pai
                else:
                    if w.esq.cor == PRETO:
                        self._registrar("rem_caso3_sobrinho_proximo", w.chave)
                        w.dir.cor = PRETO
                        w.cor = VERMELHO
                        self._rotacionar_esq(w)
                        w = x.pai.esq
                    self._registrar("rem_caso4_sobrinho_distante", w.chave)
                    w.cor = x.pai.cor
                    x.pai.cor = PRETO
                    w.esq.cor = PRETO
                    self._rotacionar_dir(x.pai)
                    x = self.raiz
        x.cor = PRETO

    # ---------------- utilitários ----------------

    def em_ordem(self):
        resultado = []
        pilha = []
        x = self.raiz
        while pilha or x is not self.NIL:
            while x is not self.NIL:
                pilha.append(x)
                x = x.esq
            x = pilha.pop()
            resultado.append(x)
            x = x.dir
        return resultado

    def chaves(self):
        return [no.chave for no in self.em_ordem()]

    def altura(self, x=None):
        if x is None:
            x = self.raiz
        if x is self.NIL:
            return 0
        return 1 + max(self.altura(x.esq), self.altura(x.dir))

    def altura_negra(self):
        h = 0
        x = self.raiz
        while x is not self.NIL:
            if x.cor == PRETO:
                h += 1
            x = x.esq
        return h
