from dataclasses import dataclass


@dataclass
class Leitura:
    codigo: int
    estacao: str
    rio: str
    municipio: str
    cota_cm: int
    data_hora: str

    def __str__(self):
        return (f"EST-{self.codigo} | {self.estacao} ({self.rio}, {self.municipio}) "
                f"| cota {self.cota_cm} cm | {self.data_hora}")


# código: (nome da estação, rio, município, cota base em cm)
# Códigos e cotas fictícios. A faixa do código indica a bacia:
# 1xx Amazonas, 2xx Tapajós, 3xx Xingu, 4xx Tocantins-Araguaia, 5xx Leste do Pará, 6xx Calha Norte
ESTACOES = {
    105: ("Óbidos", "Amazonas", "Óbidos", 742),
    112: ("Juruti", "Amazonas", "Juruti", 655),
    118: ("Santarém", "Amazonas", "Santarém", 610),
    124: ("Monte Alegre", "Amazonas", "Monte Alegre", 580),
    131: ("Prainha", "Amazonas", "Prainha", 545),
    137: ("Almeirim", "Amazonas", "Almeirim", 498),
    143: ("Gurupá", "Amazonas", "Gurupá", 377),
    204: ("Jacareacanga", "Tapajós", "Jacareacanga", 812),
    211: ("Itaituba", "Tapajós", "Itaituba", 905),
    219: ("Aveiro", "Tapajós", "Aveiro", 633),
    302: ("São Félix do Xingu", "Xingu", "São Félix do Xingu", 690),
    309: ("Altamira", "Xingu", "Altamira", 740),
    315: ("Vitória do Xingu", "Xingu", "Vitória do Xingu", 418),
    322: ("Senador José Porfírio", "Xingu", "Senador José Porfírio", 352),
    328: ("Foz do Iriri", "Iriri", "Altamira", 575),
    401: ("Conceição do Araguaia", "Araguaia", "Conceição do Araguaia", 620),
    407: ("São Geraldo do Araguaia", "Araguaia", "São Geraldo do Araguaia", 588),
    413: ("Marabá", "Tocantins", "Marabá", 1040),
    416: ("Marabá Itacaiúnas", "Itacaiúnas", "Marabá", 965),
    420: ("Itupiranga", "Tocantins", "Itupiranga", 870),
    426: ("Tucuruí Jusante", "Tocantins", "Tucuruí", 1210),
    433: ("Baião", "Tocantins", "Baião", 702),
    440: ("Cametá", "Tocantins", "Cametá", 395),
    503: ("Ourém", "Guamá", "Ourém", 512),
    509: ("São Miguel do Guamá", "Guamá", "São Miguel do Guamá", 468),
    514: ("São Domingos do Capim", "Capim", "São Domingos do Capim", 431),
    521: ("Acará", "Acará", "Acará", 389),
    527: ("Moju", "Moju", "Moju", 344),
    606: ("Oriximiná", "Trombetas", "Oriximiná", 803),
    612: ("Monte Dourado", "Jari", "Almeirim", 560),
}

# Ordem em que as estações entraram no cadastro (por bacia, como chegariam do campo).
# A sequência crescente dentro de cada bacia força rotações.
ORDEM_CADASTRO = (
    [401, 407, 413, 416, 420, 426, 433, 440]
    + [105, 112, 118, 124, 131, 137, 143]
    + [302, 309, 315, 322, 328]
    + [503, 509, 514, 521, 527]
    + [204, 211, 219]
    + [606, 612]
)

# Leituras extras que chegam depois: mesma estação, nova cota (caso de chave repetida)
LEITURAS_EXTRAS = [
    (413, 1065, "2026-03-15 13:00"),
    (413, 1092, "2026-03-15 19:00"),
    (118, 622, "2026-03-15 13:00"),
    (309, 751, "2026-03-15 13:00"),
    (426, 1198, "2026-03-15 13:00"),
]

# Estações desativadas no fim da campanha (remoção do nó inteiro)
DESATIVACOES = [413, 105, 401, 309, 124, 509, 426, 211, 143, 440, 315, 527]


def leitura_inicial(codigo):
    nome, rio, municipio, cota = ESTACOES[codigo]
    return Leitura(codigo, nome, rio, municipio, cota, "2026-03-15 07:00")


def leitura_extra(codigo, cota, data_hora):
    nome, rio, municipio, _ = ESTACOES[codigo]
    return Leitura(codigo, nome, rio, municipio, cota, data_hora)
