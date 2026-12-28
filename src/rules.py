"""Regras de ficha: tier, bônus de perícia e a tabela de perícias.

Os números de combate não estão aqui: saem da classe, em src/classes.py.
"""
from __future__ import annotations

import unicodedata
from typing import Optional

ATRIBUTOS = {
    "FOR": "Força",
    "DES": "Destreza",
    "CON": "Constituição",
    "INT": "Inteligência",
    "SAB": "Sabedoria",
    "CAR": "Carisma",
}

# perícia -> atributo-chave
PERICIAS = {
    "Acrobacia": "DES",
    "Adestrar Animais": "SAB",
    "Arcanismo": "INT",
    "Atletismo": "FOR",
    "Atuação": "CAR",
    "Enganação": "CAR",
    "Furtividade": "DES",
    "História": "INT",
    "Intimidação": "CAR",
    "Intuição": "SAB",
    "Investigação": "INT",
    "Medicina": "SAB",
    "Natureza": "INT",
    "Percepção": "SAB",
    "Persuasão": "CAR",
    "Prestidigitação": "DES",
    "Religião": "INT",
    "Sobrevivência": "SAB",
}

# Um tier a cada 2 níveis: 1-2 = tier 1, 3-4 = tier 2, ... 11-12 = tier 6.
# O teto de nível é o alcance das tabelas de classe (src/classes.py), que hoje
# vão até o tier 6. Subir o teto é acrescentar tiers lá e mexer só nestes números.
NIVEIS_POR_TIER = 2
NIVEL_MAXIMO = 12
TIER_MAXIMO = NIVEL_MAXIMO // NIVEIS_POR_TIER

# Peso de cada tier no alvo do objetivo principal (doc: soma dos pesos + C).
#
# ANDAIME: nada no bot usa isto ainda. `CONSTANTE_OBJETIVO` não tem leitor
# nenhum, e `PESO_TIER` só é lido por `motor.peso_do_grupo`, que também não
# tem chamador. Os três esperam a regra de escala do chefe, que está em
# aberto. Ficam aqui porque a fórmula é do documento do grupo e perdê-la
# custaria mais que mantê-la — mas não confie neles como se estivessem vivos.
PESO_TIER = {t: t for t in range(1, TIER_MAXIMO + 1)}
CONSTANTE_OBJETIVO = 9


# Quanto a CD de uma sala sobe por tier. É exatamente o crescimento do bônus
# de proficiência das classes (5, 7, 8, 10, 11), e por isso a chance de o
# grupo superar a sala fica IGUAL nos seis tiers: a dificuldade sobe no mesmo
# passo em que o personagem melhora. Medido em `tools/balanco.py`.
#
# Antes a CD era absoluta, e as classes só crescem +6 em cinco tiers contra os
# 10 pontos de diferença entre as faixas — então a mesma sala era impossível
# no tier 1 (0% na faixa difícil) e fácil no tier 5. `test_salas.py` amarra
# esta tabela ao bônus de proficiência, para as duas não se separarem.
AJUSTE_DE_CD_POR_TIER = {1: 0, 2: 2, 3: 3, 4: 5, 5: 6, 6: 8}


# A CRIATURA NÃO ESCALA. Aqui morava `ESCALA_DE_MONSTRO_POR_TIER`, que
# multiplicava HP e dano de cada criatura pelo tier do grupo (1,0 · 1,6 · 2,4
# · 3,1 · 3,8). A conta parecia certa — era a curva de HP da família d8 — mas
# batia em cima de fichas já escritas em força cheia de Monster Manual: cinco
# Gárgulas de 52 HP viravam 416 HP numa sala de tier 2, e as cinco salas de
# combate de um banco dizimavam o grupo SEMPRE. A mesa sentiu antes da conta
# mostrar, e passou a evitar combate para chegar inteira ao objetivo.
#
# O tier agora vive no CONTEÚDO: `Sala.monstros_por_tier` diz quem cada tier
# encontra na sala, e cada ficha vale como está escrita. O bestiário tem
# centenas de criaturas, do CR 0 para cima — se uma não serve ao tier, o
# conteúdo usa outra.
# Só a CD continua escalando, porque a perícia do personagem cresce devagar
# (+8 em seis tiers) e a CD escrita é a do tier 1.


def cd_no_tier(cd_base: int, tier_alvo: Optional[int]) -> int:
    """A CD que o grupo daquele tier rola de fato.

    `cd_base` é o número escrito no conteúdo, que vale para o tier 1. Sem tier
    (conteúdo antigo, teste solto) devolve a base — nunca estoura.
    """
    if not tier_alvo:
        return cd_base
    limpo = max(1, min(TIER_MAXIMO, tier_alvo))
    return cd_base + AJUSTE_DE_CD_POR_TIER[limpo]


def chave_comparacao(texto: str) -> str:
    """Forma canônica para comparação: sem acento, sem caixa, sem espaço sobrando."""
    sem_acento = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return " ".join(sem_acento.lower().split())


_INDICE_PERICIAS = {chave_comparacao(p): p for p in PERICIAS}


def normalizar_pericia(texto: str) -> str | None:
    """Nome canônico da perícia, aceitando grafia sem acento ou em outra caixa.

    Aceita 'investigacao', 'INVESTIGAÇÃO' e 'Investigação' -> 'Investigação'.
    Devolve None se não for uma perícia conhecida.
    """
    return _INDICE_PERICIAS.get(chave_comparacao(texto))


def normalizar_lista_pericias(nomes: list[str]) -> list[str]:
    """Normaliza uma lista, descartando silenciosamente nomes desconhecidos."""
    saida = []
    for nome in nomes:
        canonico = normalizar_pericia(nome)
        if canonico and canonico not in saida:
            saida.append(canonico)
    return saida


def tier(nivel: int) -> int:
    """Tier do personagem: um a cada 2 níveis (1-2 = 1, 3-4 = 2, ... 19-20 = 10)."""
    return max(1, min(TIER_MAXIMO, (nivel + NIVEIS_POR_TIER - 1) // NIVEIS_POR_TIER))


def nivel_maximo_do_tier(tier_alvo: int) -> int:
    """O maior nível que ainda cabe naquele tier: tier 3 -> nível 6."""
    return tier_alvo * NIVEIS_POR_TIER


def nivel_do_tier(tier_alvo: int) -> int:
    """O nível com que a ficha representa aquele tier: tier 3 -> 5.

    A ficha anda de tier em tier — dentro de um tier nada muda —, então o nível
    gravado é sempre o de entrada do tier do personagem.
    """
    limpo = max(1, min(TIER_MAXIMO, tier_alvo))
    return (limpo - 1) * NIVEIS_POR_TIER + 1


def faixa_do_tier(tier_alvo: int) -> tuple[int, int]:
    """Os níveis daquele tier: tier 3 -> (5, 6)."""
    teto = nivel_maximo_do_tier(tier_alvo)
    return teto - NIVEIS_POR_TIER + 1, teto


def mod_pericia(
    pericia: str,
    numeros,
    treinadas: list[str],
    bonus: dict[str, int] | None = None,
    efeitos: dict | None = None,
) -> int:
    """Modificador de um teste, somando tudo que vale para aquela perícia.

    `numeros` são os da classe no tier atual (bonus_pericia e bonus_proficiencia),
    `bonus` são as expertises (valores avulsos por perícia) e `efeitos` é o que as
    passivas da classe dão: um bônus geral e outro por perícia.
    """
    tem_proficiencia = pericia in treinadas
    total = numeros.bonus_proficiencia if tem_proficiencia else numeros.bonus_pericia
    if efeitos and tem_proficiencia and pericia in (efeitos.get("expertise") or []):
        # Expertise dobra o bonus de proficiencia daquela pericia.
        total += numeros.bonus_proficiencia
    if bonus:
        total += bonus.get(pericia, 0)
    if efeitos:
        total += efeitos.get("bonus_teste", 0)
        total += (efeitos.get("bonus_pericia") or {}).get(pericia, 0)
        # Jack of All Trades: vale só no que o personagem NÃO treinou. É o
        # único bônus do bot que depende de faltar proficiência — o bardo é
        # razoável em tudo, inclusive no que nunca estudou.
        if not tem_proficiencia:
            total += efeitos.get("bonus_sem_treino", 0)
    return total


def mod_save(
    atributo: str,
    numeros,
    fortes: tuple[str, ...] | list[str] | None,
    efeitos: dict | None = None,
) -> int:
    """Modificador de um teste de resistência (saving throw).

    Não há tabela nova: um save forte usa o mesmo bônus de uma perícia com
    proficiência e um save fraco usa o de uma perícia sem — são exatamente os
    números do documento. O que muda por classe é só quais dois são fortes.
    """
    forte = atributo in (fortes or ())
    total = numeros.bonus_proficiencia if forte else numeros.bonus_pericia
    if efeitos:
        total += efeitos.get("bonus_save", 0)
        total += (efeitos.get("bonus_save_atributo") or {}).get(atributo, 0)
    return total


def melhor_pericia(
    opcoes: list[str],
    numeros,
    treinadas: list[str],
    bonus: dict[str, int] | None = None,
    efeitos: dict | None = None,
    condicoes: dict[str, int] | None = None,
) -> tuple[str, int]:
    """Dentre as perícias listadas pela sala, a melhor para este personagem.

    `condicoes` é o ajuste por perícia que as maldições e os buffs da incursão
    deixaram (src/condicoes.py). Entra na escolha, não só na conta: com Tolice
    valendo em Arcanismo, a sala que aceita Arcanismo ou Percepção passa a sair
    em Percepção.
    """

    def total(pericia: str) -> int:
        valor = mod_pericia(pericia, numeros, treinadas, bonus, efeitos)
        return valor + (condicoes or {}).get(pericia, 0)

    ranked = [(p, total(p)) for p in opcoes]
    ranked.sort(key=lambda x: x[1], reverse=True)
    return ranked[0]


def fmt(valor: int) -> str:
    """Formata um modificador com sinal: +3 / -1."""
    return f"{valor:+d}"
