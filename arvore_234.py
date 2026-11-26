from arvore_rubro_negra import ArvoreRubroNegra, NoRN, VERMELHO, PRETO

MAX_CHAVES = 3


class No234:
    # Estrutura do nó: até 3 chaves ordenadas, uma lista de registros por chave
    # (mesmo índice da chave) e até 4 referências para filhos. Folha = sem filhos.
    __slots__ = ("chaves", "registros", "filhos")

    def __init__(self):
        self.chaves = []
        self.registros = []
        self.filhos = []

    @property
    def folha(self):
        return not self.filhos

    @property
    def cheio(self):
        return len(self.chaves) == MAX_CHAVES


def _posicao(no, chave):
    i = 0
    while i < len(no.chaves) and no.chaves[i] < chave:
        i += 1
    return i


class Arvore234:
    def __init__(self):
        self.raiz = No234()
        self.tamanho = 0
        self.eventos = []
        self.observador = None

    def _registrar(self, tipo, chave=None):
        self.eventos.append((tipo, chave))
        if self.observador is not None:
            self.observador(tipo, chave, self)

    # ---------------- busca ----------------

    def _localizar(self, chave):
        no = self.raiz
        while True:
            i = _posicao(no, chave)
            if i < len(no.chaves) and no.chaves[i] == chave:
                return no, i
            if no.folha:
                return None, -1
            no = no.filhos[i]

    def buscar(self, chave):
        no, i = self._localizar(chave)
        if no is None:
            return None
        return list(no.registros[i])

    def __contains__(self, chave):
        return self._localizar(chave)[0] is not None

    def __len__(self):
        return self.tamanho

    # ---------------- inserção ----------------

    def _dividir(self, pai, i):
        # SPLIT: o filho cheio [a | b | c] vira [a] e [c]; a chave do meio b sobe para o pai.
        # O pai nunca está cheio aqui, porque também foi dividido antes na descida.
        filho = pai.filhos[i]
        novo = No234()
        chave_meio = filho.chaves[1]
        regs_meio = filho.registros[1]

        novo.chaves = filho.chaves[2:]
        novo.registros = filho.registros[2:]
        novo.filhos = filho.filhos[2:]
        filho.chaves = filho.chaves[:1]
        filho.registros = filho.registros[:1]
        filho.filhos = filho.filhos[:2]

        pai.chaves.insert(i, chave_meio)
        pai.registros.insert(i, regs_meio)
        pai.filhos.insert(i + 1, novo)
        self._registrar("split", chave_meio)

    def inserir(self, chave, registro):
        no, i = self._localizar(chave)
        if no is not None:
            # DUPLICADO: a chave já existe -> registro vai para a lista dela, sem split.
            no.registros[i].append(registro)
            self._registrar("duplicado", chave)
            return False

        if self.raiz.cheio:
            # Split da raiz: único momento em que a árvore cresce (cresce para cima).
            nova_raiz = No234()
            nova_raiz.filhos.append(self.raiz)
            self.raiz = nova_raiz
            self._dividir(nova_raiz, 0)
            self._registrar("split_raiz", nova_raiz.chaves[0])

        no = self.raiz
        while not no.folha:
            i = _posicao(no, chave)
            # Split preventivo: todo filho cheio no caminho é dividido antes de descer,
            # então a folha final sempre tem espaço e não há propagação de volta.
            if no.filhos[i].cheio:
                self._dividir(no, i)
                if chave > no.chaves[i]:
                    i += 1
            no = no.filhos[i]

        i = _posicao(no, chave)
        no.chaves.insert(i, chave)
        no.registros.insert(i, [registro])
        self.tamanho += 1
        self._registrar("insercao", chave)
        return True

    # ---------------- remoção ----------------

    def remover(self, chave, todas=False):
        no, i = self._localizar(chave)
        if no is None:
            return False

        # DUPLICADO na remoção: com mais de um registro, sai só o mais recente e a chave fica.
        if len(no.registros[i]) > 1 and not todas:
            no.registros[i].pop()
            self._registrar("remocao_registro", chave)
            return True

        self._remover(self.raiz, chave)
        if not self.raiz.chaves and not self.raiz.folha:
            # A raiz ficou vazia depois de uma fusão: o filho único vira raiz (árvore encolhe).
            self.raiz = self.raiz.filhos[0]
            self._registrar("raiz_encolheu", None)
        self.tamanho -= 1
        self._registrar("fim_remocao", chave)
        return True

    def _remover(self, no, chave):
        # Remoção top-down: todo nó em que se entra (exceto a raiz) tem pelo menos 2 chaves,
        # então tirar uma chave de uma folha nunca deixa nó vazio.
        i = _posicao(no, chave)
        achou = i < len(no.chaves) and no.chaves[i] == chave

        if achou and no.folha:
            # Caso 1: chave em folha -> remoção direta.
            del no.chaves[i]
            del no.registros[i]
            self._registrar("remocao_folha", chave)
            return

        if achou:
            esq = no.filhos[i]
            dir = no.filhos[i + 1]
            if len(esq.chaves) >= 2:
                # Caso 2a: filho esquerdo com folga -> predecessor substitui a chave.
                pred = esq
                while not pred.folha:
                    pred = pred.filhos[-1]
                k, regs = pred.chaves[-1], pred.registros[-1]
                self._registrar("troca_predecessor", k)
                self._remover(esq, k)
                no.chaves[i] = k
                no.registros[i] = regs
            elif len(dir.chaves) >= 2:
                # Caso 2b: filho direito com folga -> sucessor substitui a chave.
                suc = dir
                while not suc.folha:
                    suc = suc.filhos[0]
                k, regs = suc.chaves[0], suc.registros[0]
                self._registrar("troca_sucessor", k)
                self._remover(dir, k)
                no.chaves[i] = k
                no.registros[i] = regs
            else:
                # Caso 2c: os dois filhos têm 1 chave -> fusão [esq | chave | dir] e desce.
                self._fundir(no, i)
                self._remover(no.filhos[i], chave)
            return

        # Caso 3: chave não está neste nó; garante que o filho do caminho tenha 2+ chaves.
        if len(no.filhos[i].chaves) == 1:
            i = self._reforcar_filho(no, i)
        self._remover(no.filhos[i], chave)

    def _reforcar_filho(self, no, i):
        filho = no.filhos[i]

        if i > 0 and len(no.filhos[i - 1].chaves) >= 2:
            # Caso 3a (rotação à direita): irmão esquerdo empresta via pai.
            irmao = no.filhos[i - 1]
            filho.chaves.insert(0, no.chaves[i - 1])
            filho.registros.insert(0, no.registros[i - 1])
            no.chaves[i - 1] = irmao.chaves.pop()
            no.registros[i - 1] = irmao.registros.pop()
            if not irmao.folha:
                filho.filhos.insert(0, irmao.filhos.pop())
            self._registrar("emprestimo_irmao_esq", no.chaves[i - 1])
            return i

        if i < len(no.filhos) - 1 and len(no.filhos[i + 1].chaves) >= 2:
            # Caso 3a (rotação à esquerda): irmão direito empresta via pai.
            irmao = no.filhos[i + 1]
            filho.chaves.append(no.chaves[i])
            filho.registros.append(no.registros[i])
            no.chaves[i] = irmao.chaves.pop(0)
            no.registros[i] = irmao.registros.pop(0)
            if not irmao.folha:
                filho.filhos.append(irmao.filhos.pop(0))
            self._registrar("emprestimo_irmao_dir", no.chaves[i])
            return i

        # Caso 3b: irmãos com 1 chave -> fusão com um deles, puxando a chave separadora do pai.
        if i < len(no.filhos) - 1:
            self._fundir(no, i)
            return i
        self._fundir(no, i - 1)
        return i - 1

    def _fundir(self, no, i):
        # FUSÃO (merge): filhos[i] + chaves[i] do pai + filhos[i+1] viram um nó de 3 chaves.
        esq = no.filhos[i]
        dir = no.filhos[i + 1]
        separadora = no.chaves.pop(i)
        esq.chaves = esq.chaves + [separadora] + dir.chaves
        esq.registros = esq.registros + [no.registros.pop(i)] + dir.registros
        esq.filhos = esq.filhos + dir.filhos
        del no.filhos[i + 1]
        self._registrar("fusao", separadora)

    # ---------------- utilitários ----------------

    def chaves(self):
        resultado = []

        def visitar(no):
            for i, k in enumerate(no.chaves):
                if not no.folha:
                    visitar(no.filhos[i])
                resultado.append(k)
            if not no.folha:
                visitar(no.filhos[-1])

        visitar(self.raiz)
        return resultado

    def altura(self):
        if not self.raiz.chaves:
            return 0
        h = 1
        no = self.raiz
        while not no.folha:
            no = no.filhos[0]
            h += 1
        return h

    def niveis(self):
        resultado = []
        nivel = [self.raiz] if self.raiz.chaves else []
        while nivel:
            resultado.append(nivel)
            proximo = []
            for no in nivel:
                proximo.extend(no.filhos)
            nivel = proximo
        return resultado

    def para_rubro_negra(self):
        # Isomorfismo: 2-nó -> nó preto; 3-nó -> preto com um filho vermelho;
        # 4-nó [a|b|c] -> b preto com a e c vermelhos. A altura negra é a altura da 2-3-4.
        rn = ArvoreRubroNegra()
        nil = rn.NIL

        def converter(no):
            if no is None:
                return nil
            f = no.filhos if not no.folha else [None] * (len(no.chaves) + 1)
            regs = no.registros
            if len(no.chaves) == 1:
                raiz = NoRN(no.chaves[0], None, PRETO, nil)
                raiz.registros = list(regs[0])
                ligar(raiz, converter(f[0]), converter(f[1]))
            elif len(no.chaves) == 2:
                raiz = NoRN(no.chaves[1], None, PRETO, nil)
                raiz.registros = list(regs[1])
                filho = NoRN(no.chaves[0], None, VERMELHO, nil)
                filho.registros = list(regs[0])
                ligar(filho, converter(f[0]), converter(f[1]))
                ligar(raiz, filho, converter(f[2]))
            else:
                raiz = NoRN(no.chaves[1], None, PRETO, nil)
                raiz.registros = list(regs[1])
                a = NoRN(no.chaves[0], None, VERMELHO, nil)
                a.registros = list(regs[0])
                c = NoRN(no.chaves[2], None, VERMELHO, nil)
                c.registros = list(regs[2])
                ligar(a, converter(f[0]), converter(f[1]))
                ligar(c, converter(f[2]), converter(f[3]))
                ligar(raiz, a, c)
            return raiz

        def ligar(pai, esq, dir):
            pai.esq = esq
            pai.dir = dir
            if esq is not nil:
                esq.pai = pai
            if dir is not nil:
                dir.pai = pai

        if self.raiz.chaves:
            rn.raiz = converter(self.raiz)
            rn.raiz.pai = nil
        rn.tamanho = self.tamanho
        return rn
