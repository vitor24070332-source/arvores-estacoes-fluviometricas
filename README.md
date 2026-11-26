# Índice de estações fluviométricas com Árvore Rubro-Negra e Árvore 2-3-4

Trabalho AV2 deTEORIA DE GRAFOS: implementação de árvores e balanceamento (k-D, Rubro-Negra, 2-3-4). Trabalho individual.

## Problema

Uma rede de estações fluviométricas mede a cota (nível da água, em cm) de rios do Pará: Tocantins, Araguaia, Xingu, Tapajós, Amazonas, Guamá e outros. Cada estação tem um código de três dígitos, e a faixa do código indica a bacia (1xx Amazonas, 2xx Tapajós, 3xx Xingu, 4xx Tocantins-Araguaia, 5xx Leste do Pará, 6xx Calha Norte).

O sistema mantém um índice das leituras pelo código da estação:

- cadastrar estação = inserção;
- nova leitura de uma estação já cadastrada = chave repetida;
- consultar estação = busca, devolvendo todas as leituras;
- descartar uma leitura errada ou desativar uma estação = remoção.

Os códigos, cotas e horários são fictícios. Os nomes de rios e municípios são reais.

## Estrutura do repositório

```
.
├── arvore_rubro_negra.py   Árvore Rubro-Negra (NoRN, ArvoreRubroNegra)
├── arvore_234.py           Árvore 2-3-4 (No234, Arvore234) e conversão para Rubro-Negra
├── visualizador.py         Geração das imagens com matplotlib
├── dados_estacoes.py       30 estações, leituras extras e lista de desativações
├── main.py                 Demonstração usada na apresentação
├── testes_validacao.py     Verificação das propriedades após cada operação
├── requirements.txt
└── imagens/                PNGs gerados pelo main.py
```

Nenhuma biblioteca de árvore foi usada. As duas árvores são feitas com nós ligados por referências. A Rubro-Negra tem referências para esquerda, direita e pai, como numa lista duplamente encadeada. Dentro do nó da 2-3-4, as chaves e os filhos ficam em listas do Python usadas como vetor fixo de no máximo 3 chaves e 4 filhos.

## Como executar

Precisa de Python 3.8 ou mais novo.

```
pip install matplotlib
python main.py
```

Para a apresentação, com pausa entre as etapas:

```
python main.py --pausa
```

Para rodar a validação:

```
python testes_validacao.py
```

O `main.py` apaga as imagens antigas e gera 22 novas em `imagens/`.

## Chaves repetidas

Regra adotada: uma chave repetida não cria nó novo. Cada chave guarda uma lista com todas as leituras daquela estação, e o número de ocorrências é o tamanho dessa lista.

- Inserção de chave existente: a leitura é acrescentada na lista e a árvore não muda de forma (sem rotação, recoloração ou split).
- `remover(chave)`: se houver mais de uma leitura, sai só a mais recente e o nó continua.
- `remover(chave, todas=True)`: remove a chave da árvore com todas as leituras, com rebalanceamento.
- `buscar(chave)`: devolve a lista completa de leituras, ou `None`.

No código, os pontos estão marcados com o comentário `DUPLICADO`:

| | Rubro-Negra | 2-3-4 |
|---|---|---|
| Inserção | `ArvoreRubroNegra.inserir` | `Arvore234.inserir` |
| Remoção | `ArvoreRubroNegra.remover` | `Arvore234.remover` |

Nas imagens, uma chave com mais de uma leitura aparece com `x2`, `x3` etc.

## Onde está cada caso de balanceamento

Rubro-Negra (`arvore_rubro_negra.py`):

- `_corrigir_insercao`: caso 1 (tio vermelho, recoloração), caso 2 (joelho, rotação no pai) e caso 3 (linha, rotação no avô).
- `remover` e `_corrigir_remocao`: troca pelo sucessor quando o nó tem dois filhos, e os casos 1 a 4 do preto extra (irmão vermelho, irmão preto com filhos pretos, sobrinho próximo vermelho, sobrinho distante vermelho).
- `_rotacionar_esq` e `_rotacionar_dir`.
- Folhas são uma sentinela `NIL` preta, o que elimina os testes de `None` nas rotações e no ajuste da remoção.

2-3-4 (`arvore_234.py`):

- `_dividir`: split de nó cheio, com a chave do meio subindo para o pai.
- `inserir`: split preventivo na descida e split da raiz (o único momento em que a altura aumenta).
- `_remover`: caso 1 (chave em folha), casos 2a e 2b (troca por predecessor ou sucessor), caso 2c (fusão) e caso 3 (garantir 2 chaves no filho antes de descer).
- `_reforcar_filho`: empréstimo do irmão esquerdo ou direito (rotação pelo pai) ou fusão.
- `_fundir`: fusão de dois irmãos com a chave separadora do pai.
- `para_rubro_negra`: converte a 2-3-4 na Rubro-Negra equivalente.

## Testes

`testes_validacao.py` confere depois de cada inserção e de cada remoção:

- Rubro-Negra: raiz preta, nenhum vermelho com filho vermelho, mesma altura negra em todos os caminhos, ordem de busca binária, ponteiros de pai consistentes e contagem de nós.
- 2-3-4: entre 1 e 3 chaves por nó, chaves ordenadas dentro do nó e entre subárvores, número de filhos igual a chaves + 1, todas as folhas no mesmo nível e contagem de chaves.

Cenários:

1. As 30 estações do `main.py`, com 5 leituras repetidas, buscas, descarte de uma leitura, 12 desativações e remoção do restante até a árvore ficar vazia.
2. Três sequências aleatórias de 3000 operações (inserção, repetição e remoção), comparadas com um dicionário a cada 50 passos.
3. Inserção de 1 a 500 em ordem crescente e remoção em ordem decrescente.
4. Conversão 2-3-4 para Rubro-Negra em 400 estados diferentes, verificando que a altura negra é igual à altura da 2-3-4.

No fim, o script mostra quantas vezes cada caso de balanceamento foi executado. Se algum caso nunca ocorrer, o teste falha.

## Imagens

Para as operações escolhidas, o `main.py` salva a árvore antes e depois. Na Rubro-Negra salva também o estado intermediário, logo após a inserção ou remoção comum e antes do rebalanceamento.

| Arquivo | O que mostra |
|---|---|
| `rn_01` a `rn_03` | inserção do 112: caso 2 + caso 3, duas rotações |
| `rn_06` a `rn_08` | remoção do 413: caso 1 + caso 4 |
| `rn_09` a `rn_11` | remoção do 124: caso 3 + caso 4 |
| `a234_13`, `a234_14` | inserção do 322: dois splits preventivos, o primeiro na raiz, e a altura passa de 3 para 4 |
| `a234_17`, `a234_18` | remoção do 105: dois empréstimos e uma fusão |
| `a234_19`, `a234_20` | remoção do 509: duas fusões, a raiz fica vazia e a altura volta para 3 |
| `iso_22` | 2-3-4 final convertida em Rubro-Negra |

![Rubro-Negra após as inserções](imagens/rn_04_apos_insercoes.png)

![2-3-4 após as inserções](imagens/a234_15_apos_insercoes.png)
