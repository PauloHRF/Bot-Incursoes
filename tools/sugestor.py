"""Sugere o bando de uma sala de combate, por ambiente, tipo de bicho e dificuldade.

    python tools/sugestor.py --tier 2 --ambiente underdark --dificuldade media
    python tools/sugestor.py --tier 3 --tipo undead --dificuldade dificil --classe mago

A DIFICULDADE NÃO É DECLARADA, É MEDIDA. Sala de combate não tem campo de
dificuldade no formato, e não é descuido: num combate quem decide a
dificuldade são as criaturas. Então aqui "Média" não é um rótulo que o
sugeridor escreve — é uma FAIXA DE TAXA DE VITÓRIA que ele procura, simulando
com o motor do bot, e o número que ele devolve é o que ele mediu.

Como a busca anda: a taxa de vitória cai conforme a quantidade sobe, então
para cada criatura dá para achar a quantidade certa por bisseção, em três
medições em vez de seis. As escolhidas são confirmadas depois com mais
confrontos — a busca usa amostra pequena de propósito, e amostra pequena é boa
para ordenar e ruim para publicar.

O que ele NÃO faz: escolher por você. Ele devolve as composições que caíram na
faixa, com o número medido ao lado, e quem decide o que combina com a ficção
da sala é quem escreve.
"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Optional

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src import bestiario, classes, incursoes as I, motor  # noqa: E402
from src.rules import TIER_MAXIMO  # noqa: E402
from tools.simulacao import grupos, medidor, regua  # noqa: E402

# As faixas moram em `tools/simulacao/regua.py`, com o piso da mesa azarada:
# a régua é a mesma para o sugeridor, a bancada do Estúdio e o calibrador da
# emboscada, e tê-la três vezes era o jeito de ela divergir em silêncio.
FAIXAS_DE_VITORIA = regua.FAIXAS_DE_VITORIA

# Quantas criaturas diferentes entram na busca. Cada uma custa ~3 simulações
# de bisseção, então este número é o que decide se o botão responde em
# segundos ou em minutos.
CANDIDATAS_NA_BUSCA = 4

# Quantas misturas (uma âncora mais lacaios) entram junto. São as mais
# caras da busca e as que alcançam faixa que criatura sozinha pula.
MISTURAS_NA_BUSCA = 2

# Confrontos por medição. A busca mede barato para ORDENAR; a confirmação mede
# caro para PUBLICAR. Misturar os dois daria um número bonito e instável.
CONFRONTOS_DA_BUSCA = 200
CONFRONTOS_DA_CONFIRMACAO = 400

# As mesmas formações fixas da bancada, com mais lutas na confirmação.
MESAS_FIXAS = grupos.COMPOSICOES_PADRAO

# O tamanho que a confirmação reporta. Era (5, 3), e o três saiu: a sala é
# escrita para a mesa que existe, e o grupo do jogo é cinco. Medir um trio
# dobrava o custo da confirmação para responder uma pergunta que ninguém faz.
GRUPOS_CONFIRMADOS = (5,)


def janela_de_cr(tier: int, dificuldade: str) -> tuple[float, float]:
    """Por qual faixa de CR procurar, dado o tier e a dificuldade pedida.

    MAIS LARGA que a faixa do tier, de propósito. `FAIXAS_DE_CR` descreve a
    criatura TÍPICA daquele tier, e uma luta difícil legitimamente traz algo
    de cima dela — um chefe não é a criatura típica.

    Sem essa folga o tier 1 não consegue montar luta difícil nenhuma: seis
    criaturas de CR 1, que é o teto da faixa dele, não ameaçam cinco
    jogadores de nível 2. A medição dizia 100% de vitória em toda tentativa,
    e o sugeridor só sabia responder "não achei".
    """
    lo, hi = bestiario.FAIXAS_DE_CR[tier]
    acima = bestiario.FAIXAS_DE_CR.get(tier + 1, (hi, hi))
    abaixo = bestiario.FAIXAS_DE_CR.get(tier - 1, (lo, lo))
    return {
        "facil": (abaixo[0], hi),
        "media": (lo, hi),
        "dificil": (lo, acima[1]),
    }[dificuldade]


def nivel_do_tier(tier: int) -> int:
    """O nível do grupo que joga aquele tier: dois níveis por tier, teto em 10."""
    return max(1, min(10, tier * 2))


# Os formatos do gerador do Estúdio. "qualquer" é a busca livre de sempre
# (`procurar_composicoes`); os outros fixam a FORMA do bando e procuram só a
# criatura, por bisseção no CR.
FORMATOS = {
    "qualquer": "Qualquer formato",
    "chefe": "Chefe",
    "chefe_com_lacaios": "Chefe com lacaios",
    "dupla": "Dupla",
    "trio": "Trio",
    "horda": "Horda",
}
QUANTIDADE_DO_FORMATO = {"chefe": 1, "dupla": 2, "trio": 3, "horda": I.MAX_INIMIGOS}
LACAIOS_DO_CHEFE = 3
# Quantas criaturas vizinhas a busca por formato prova depois da bisseção.
VIZINHOS_NA_BUSCA = 6

# Chamado a cada medição, devolve o aviso de andamento dela (ou None). Global
# porque a busca passa por meia dúzia de funções que não o levam adiante.
# ponytail: um por processo — o Estúdio roda uma busca por vez.
aviso_da_busca = None


def janela_do_formato(tier: int, dificuldade: str, formato: str) -> tuple[float, float]:
    """A janela de CR de cada formato: um chefe sozinho vem de cima do tier, a
    horda de baixo. A bisseção acha o ponto dentro dela."""
    lo, hi = janela_de_cr(tier, dificuldade)
    if formato == "horda":
        return (0.0, bestiario.FAIXAS_DE_CR.get(tier + 1, bestiario.FAIXAS_DE_CR[TIER_MAXIMO])[1])
    if formato in QUANTIDADE_DO_FORMATO or formato == "chefe_com_lacaios":
        topo = bestiario.FAIXAS_DE_CR.get(tier + 2, bestiario.FAIXAS_DE_CR[TIER_MAXIMO])[1]
        return (bestiario.FAIXAS_DE_CR.get(tier - 1, (0.0, 0.0))[0], topo)
    return (lo, hi)


def poder(c: dict[str, Any]) -> float:
    """Força estimada da ficha: dano médio por rodada × vida efetiva, na raiz.

    É só para ORDENAR a busca, e por isso não precisa ser exata. O CR ordena
    mal no motor do bot — duas criaturas de CR 3 caem dos dois lados de uma
    faixa —, e a bisseção num eixo torto passa por cima do que serve.
    """
    dpr = sum(
        motor.media_do_dano(str(g.get("dano") or "0"))
        * motor.chance_de_acerto(int(g.get("ataque") or 0), 16)
        for g in c.get("golpes") or []
    )
    hab = c.get("habilidade") or {}
    if hab.get("dano"):
        ritmo = (7 - int(hab["recarga"])) / 6 if hab.get("recarga") else 1 / int(hab.get("cada") or 2)
        dpr += motor.media_do_dano(str(hab["dano"])) * int(hab.get("alvos") or 1) * ritmo
    hp = float(c.get("hp") or 1) / motor.chance_de_acerto(7, int(c.get("ca") or 10))
    return (max(dpr, 0.5) * hp) ** 0.5


def procurar_no_formato(
    achadas: list[dict[str, Any]], formato: str, faixa, classe: Optional[str],
    nivel: int, semente: Any, sorteio: random.Random, quantas: int,
) -> list[dict[str, Any]]:
    """Bandos daquele formato que caem na faixa, por bisseção no CR.

    Com a forma fixa (1, 2, 3 ou 6 cópias, ou um chefe com três lacaios), a
    taxa de vitória só cai quando o CR sobe: a lista ordenada por CR se busca
    como `procurar_composicoes` busca a quantidade.
    """
    por_cr = sorted(achadas, key=poder)
    if formato == "chefe_com_lacaios":
        fracas = por_cr[: max(1, len(por_cr) // 3)]
        minions = [c for c in fracas if "Minion" in (c.get("meta") or {}).get("funcao", [])]
        lacaio = sorteio.choice(minions or fracas)
        por_cr = [c for c in por_cr if poder(c) > poder(lacaio)]

        def montar(c):
            return [{"nome": c["nome"], "quantidade": 1},
                    {"nome": lacaio["nome"], "quantidade": LACAIOS_DO_CHEFE}]
    else:
        q = QUANTIDADE_DO_FORMATO[formato]

        def montar(c):
            return [{"nome": c["nome"], "quantidade": q}]

    if not por_cr:
        return []
    piso, teto = faixa
    medidas: dict[int, dict[str, Any]] = {}

    def provar(i: int) -> Optional[dict[str, Any]]:
        if i not in medidas:
            bando = montar(por_cr[i])
            monstros = [m for p in bando for m in _monstros(p["nome"], p["quantidade"])]
            taxa = medir_bando(monstros, classe, nivel, 5, CONFRONTOS_DA_BUSCA, semente)
            if taxa is None:
                return None
            medidas[i] = {
                "bando": bando, "taxa_da_busca": taxa,
                "veredito": "serve" if piso <= taxa <= teto else ("fraca" if taxa > teto else "forte"),
            }
        return medidas[i]

    menor, maior, centro = 0, len(por_cr) - 1, None
    while menor <= maior:
        meio = (menor + maior) // 2
        achada = provar(meio)
        if achada is None:
            menor = meio + 1
        elif achada["veredito"] == "serve":
            centro = meio
            break
        elif achada["veredito"] == "fraca":
            menor = meio + 1
        else:
            maior = meio - 1

    meio_da_faixa = (piso + teto) / 2
    if centro is None and medidas:
        # O CR não ordena a força direito — duas criaturas de CR 3 podem estar
        # dos dois lados da faixa —, então a bisseção às vezes passa por cima
        # dela. Os vizinhos do ponto mais perto costumam cair dentro.
        centro = min(medidas, key=lambda i: abs(medidas[i]["taxa_da_busca"] - meio_da_faixa))
    if centro is not None:
        # Vizinhos no CR: outras criaturas que também servem, para escolher
        # pela ficção. Com teto de medições, porque cada uma custa segundos.
        extras = 0
        for passo in range(1, len(por_cr)):
            if (sum(m["veredito"] == "serve" for m in medidas.values()) >= quantas
                    or extras >= VIZINHOS_NA_BUSCA):
                break
            for i in (centro - passo, centro + passo):
                if 0 <= i < len(por_cr) and i not in medidas:
                    provar(i)
                    extras += 1
    return sorted(
        medidas.values(),
        key=lambda m: (m["veredito"] != "serve", abs(m["taxa_da_busca"] - meio_da_faixa)),
    )[:quantas]


def _monstros(nome: str, quantidade: int) -> list:
    """O bando, pelo mesmo caminho que o conteúdo usa para chamar pelo nome."""
    return I.monstros_de_criatura(
        {"nome": nome, "quantidade": quantidade}, "sugestor"
    )


def medir_bando(
    monstros: list, classe: Optional[str], nivel: int, tamanho: int,
    confrontos: int, semente: Any, aviso: Any = None,
) -> Optional[float]:
    """A taxa de vitória daquele bando contra um grupo daquele tamanho.

    **A semente não leva o bando.** Todos os candidatos — e todos os pontos
    da bisseção — enfrentam AS MESMAS mesas, e aí a diferença entre dois
    números é a diferença entre dois bandos.

    Levava, e era o pior defeito deste arquivo: o mesmo bando media 56% ou
    75% conforme o sorteio, e a bisseção abaixo depende de a taxa CAIR quando
    a quantidade sobe. Com mesas próprias para cada ponto, a curva que ela
    bissecava era ruído por cima da curva de verdade — é a mesma lição que
    `tools/calibrar_emboscada.py` tem escrita no corpo: comparar cada
    candidato contra mesas próprias é comparar duas amostras, não dois bandos.
    """
    if not monstros:
        return None
    if aviso is None and aviso_da_busca:
        aviso = aviso_da_busca()
    return medidor.medir(
        monstros, tamanho=tamanho, nivel=nivel, classe=classe,
        repeticoes=confrontos, semente=semente,
        mesas=MESAS_FIXAS, minimo=grupos.MINIMO_PARA_A_MEDIA,
        detalhes=False, aviso=aviso,
    )["taxa"]


def _melhor_na_escala(
    montar, faixa: tuple[float, float], classe: str, nivel: int,
    semente: Any, menor_valor: int, maior_valor: int, aviso: Any = None,
) -> tuple[Optional[int], Optional[float], str]:
    """O ponto da escala que cai na faixa, e o veredito da busca.

    Devolve (ponto, taxa, veredito), com veredito em: "serve" quando a faixa
    foi alcancada, "fraca" quando nem o bando cheio desce do teto, "forte"
    quando ate um sozinho fica abaixo do piso, "nao_monta" quando a criatura
    nao vira ficha.

    `montar(n)` devolve o bando daquele ponto, e a taxa de vitória CAI
    conforme `n` sobe — mais criaturas, luta mais dura. Por isso isto é
    bisseção e não varredura: três medições em vez de seis.

    A taxa devolvida é a MEDIDA NA BUSCA, com amostra pequena de propósito:
    ela serve para ordenar candidatas, e não para publicar. Quem publica é a
    confirmação, com mais confrontos.
    """
    piso, teto = faixa
    medidas: dict[int, float] = {}

    def taxa(n: int) -> Optional[float]:
        if n not in medidas:
            valor = medir_bando(
                montar(n), classe, nivel, 5, CONFRONTOS_DA_BUSCA, semente, aviso=aviso,
            )
            if valor is None:
                return None
            medidas[n] = valor
        return medidas[n]

    # Os dois extremos primeiro, e é isto que separa busca de adivinhação: se
    # a escala inteira está acima do teto, a criatura é fraca demais para esta
    # dificuldade; se está abaixo do piso, é forte demais. Nos dois casos não
    # existe quantidade que sirva, e bissecar seria gastar medição para
    # descobrir no fim o que dois tiros dizem no começo.
    mais_fraco, mais_forte = taxa(menor_valor), taxa(maior_valor)
    if mais_fraco is None or mais_forte is None:
        return None, None, "nao_monta"
    if mais_forte > teto:
        return maior_valor, mais_forte, "fraca"
    if mais_fraco < piso:
        return menor_valor, mais_fraco, "forte"

    menor, maior, achado = menor_valor, maior_valor, maior_valor
    while menor <= maior:
        meio = (menor + maior) // 2
        atual = taxa(meio)
        if atual is None:
            return None, None, "nao_monta"
        if atual <= teto:
            achado = meio
            maior = meio - 1
        else:
            menor = meio + 1

    # A bisseção procurou o TETO. Falta olhar o PISO, e isto não é detalhe:
    # a escala é de números inteiros, então ela pode pular a faixa inteira
    # entre duas quantidades — 95% com três criaturas, 43% com quatro. Sem
    # esta conferência o sugeridor chamava os 43% de "serve" e entregava
    # como Média um combate que mata o grupo mais da metade das vezes.
    if medidas[achado] < piso:
        return achado, medidas[achado], "pula"
    return achado, medidas[achado], "serve"


def composicao_de_uma(
    nome: str, faixa, classe: str, nivel: int, semente: Any
) -> Optional[dict[str, Any]]:
    """N criaturas iguais. A composição mais simples, e a mais comum."""
    quantidade, taxa, veredito = _melhor_na_escala(
        lambda q: _monstros(nome, q),
        faixa, classe, nivel, semente, 1, I.MAX_INIMIGOS,
    )
    if quantidade is None:
        return None
    return {
        "bando": [{"nome": nome, "quantidade": quantidade}],
        "taxa_da_busca": taxa,
        "veredito": veredito,
    }


def composicao_com_ancora(
    ancora: str, lacaio: str, faixa, classe: str, nivel: int, semente: Any
) -> Optional[dict[str, Any]]:
    """Uma âncora mais N lacaios.

    Existe porque a escala de uma criatura só é GROSSA: entre cinco e seis
    cópias a taxa pode pular a faixa inteira, e aí não há composição possível
    naquela dificuldade. Trocar parte do bando por uma criatura mais fraca dá
    passos menores — e é também a forma de encontro que o bestiário descreve,
    com `meta.funcao` separando Âncora de Minion.
    """
    def montar(k: int) -> list:
        return _monstros(ancora, 1) + _monstros(lacaio, k)

    quantos, taxa, veredito = _melhor_na_escala(
        montar,
        faixa, classe, nivel, semente, 1, I.MAX_INIMIGOS - 1,
    )
    if quantos is None:
        return None
    return {
        "bando": [
            {"nome": ancora, "quantidade": 1},
            {"nome": lacaio, "quantidade": quantos},
        ],
        "taxa_da_busca": taxa,
        "veredito": veredito,
    }


def _mistura_com(
    por_cr: list[dict[str, Any]], indice: int, faixa, classe: str, nivel: int,
    semente: Any, sorteio: random.Random,
):
    """Uma âncora daquele índice, com lacaios tirados do terço mais fraco."""
    ancora = por_cr[indice]["nome"]
    fracas = [c for c in por_cr[: max(1, len(por_cr) // 3)] if c["nome"] != ancora]
    if not fracas:
        return None
    return composicao_com_ancora(
        ancora, sorteio.choice(fracas)["nome"], faixa, classe, nivel, semente
    )


def procurar_composicoes(
    achadas: list[dict[str, Any]], faixa, classe: str, nivel: int,
    semente: Any, sorteio: random.Random, quantas: int,
) -> tuple[list[dict[str, Any]], int]:
    """Procura, na lista inteira de criaturas, as que alcançam a faixa.

    Isto é BUSCA e não amostragem, e a diferença é o que faz o sugeridor
    acertar. O espaço é uma grade de duas dimensões — qual criatura, e quantas
    — e ele é monótono nas duas: mais criaturas é mais difícil, e criatura de
    CR maior é mais difícil. Grade monótona se busca por bisseção.

    Em cada criatura provada, `_melhor_na_escala` mede os dois extremos antes
    de qualquer outra coisa e devolve um veredito. "fraca" quer dizer que nem
    o bando cheio desce do teto: é preciso ir para CR MAIOR. "forte" quer
    dizer que até uma sozinha fica abaixo do piso: é preciso ir para CR MENOR.
    Só quando a faixa está cercada é que vale bissecar a quantidade.

    Antes isto era palpite — "procure o fácil entre as fracas", depois
    "comece sempre pelas fortes", depois "espalhe pela janela" — e cada
    palpite acertava um tier e errava outro, porque a força relativa muda com
    o tier e com a classe do grupo. Medir dois pontos e deixar o veredito
    apontar a direção custa o mesmo e não depende de adivinhação.
    """
    por_cr = sorted(achadas, key=bestiario.cr_de)
    medicoes = 0
    menor, maior, centro = 0, len(por_cr) - 1, None
    perto: list[dict[str, Any]] = []

    while menor <= maior:
        meio = (menor + maior) // 2
        achada = composicao_de_uma(
            por_cr[meio]["nome"], faixa, classe, nivel, semente
        )
        medicoes += 1
        if achada is None:
            menor = meio + 1
            continue
        if achada["veredito"] == "serve":
            centro = meio
            break
        if achada["veredito"] == "pula":
            # A escala desta criatura salta por cima da faixa. É exatamente
            # para isso que serve a mistura: trocar parte do bando por algo
            # mais fraco dá passos menores dentro da mesma faixa.
            mistura = _mistura_com(
                por_cr, meio, faixa, classe, nivel, semente, sorteio
            )
            medicoes += 1
            if mistura and mistura["veredito"] == "serve":
                return [mistura], medicoes
            perto.append(achada)
            maior = meio - 1
            continue
        perto.append(achada)
        if achada["veredito"] == "fraca":
            menor = meio + 1
        else:
            maior = meio - 1

    if centro is None:
        # A faixa não é alcançável com uma criatura só desta janela. As
        # provadas viram resposta mesmo assim, com o número delas ao lado:
        # dizer "não achei" sem mostrar o que mediu não ajuda ninguém.
        return perto[:quantas], medicoes

    encontradas = []
    for passo in range(len(por_cr)):
        for indice in {centro - passo, centro + passo}:
            if not 0 <= indice < len(por_cr) or len(encontradas) >= quantas:
                continue
            achada = composicao_de_uma(
                por_cr[indice]["nome"], faixa, classe, nivel, semente
            )
            medicoes += 1
            if achada and achada["veredito"] == "serve":
                encontradas.append(achada)
        if len(encontradas) >= quantas:
            break

    # Uma mistura junto: a escala de uma criatura só é grossa, e âncora mais
    # lacaios dá passos menores dentro da mesma faixa.
    if encontradas and len(por_cr) > 1:
        mistura = _mistura_com(por_cr, centro, faixa, classe, nivel, semente, sorteio)
        medicoes += 1
        if mistura and mistura["veredito"] == "serve":
            encontradas.append(mistura)

    return encontradas or perto[:quantas], medicoes


def sugerir(
    tier: int = 2,
    ambiente: Optional[str] = None,
    tipo: Optional[str] = None,
    dificuldade: str = "media",
    classe: Optional[str] = None,
    nivel: Optional[int] = None,
    quantas: int = 3,
    semente: Optional[int] = None,
) -> dict[str, Any]:
    """Composições que caem na faixa daquela dificuldade, com o número medido."""
    try:
        faixa_pedida = regua.faixa_de(dificuldade)
    except ValueError as erro:
        return {"erro": str(erro)}
    if not 1 <= tier <= TIER_MAXIMO:
        return {"erro": f"tier precisa ir de 1 a {TIER_MAXIMO}."}
    # Sem classe o grupo usa formações fixas: cinco copias da mesma
    # classe nao e uma mesa que existe. Com classe, o sugeridor vira
    # diagnostico — "que bando serve para um grupo SO de magos?".
    if classe and classes.classe(classe) is None:
        return {"erro": f"classe desconhecida: {classe}."}

    faixa = faixa_pedida
    nivel = nivel or nivel_do_tier(tier)
    semente = semente if isinstance(semente, int) else random.randrange(1, 10**8)

    janela = janela_de_cr(tier, dificuldade)
    achadas = bestiario.candidatas(ambiente, tipo, faixa_cr=janela)
    if not achadas:
        return {
            "erro": "nenhuma criatura do bestiário passa nestes três filtros.",
            "dica": "Afrouxe o tipo de bicho primeiro: ele é o que mais corta.",
            "semente": semente,
        }

    # Amostra semeada: a mesma semente dá as mesmas candidatas, e sementes
    # diferentes dão variedade a quem pedir de novo.
    sorteio = random.Random(f"{semente}:candidatas")

    fichas = {c["nome"]: c for c in achadas}
    buscadas, medicoes = procurar_composicoes(
        achadas, faixa, classe, nivel, semente, sorteio, quantas
    )
    for achada in buscadas:
        for parte in achada["bando"]:
            fichas.setdefault(parte["nome"], {})

    # Perto do meio da faixa primeiro: e o que o autor pediu, e nao o extremo.
    meio = sum(faixa) / 2
    buscadas.sort(
        key=lambda b: (b["veredito"] != "serve", abs(b["taxa_da_busca"] - meio))
    )

    sugestoes = []
    for candidata in buscadas[:quantas]:
        bando = candidata["bando"]
        monstros = []
        for parte in bando:
            monstros.extend(_monstros(parte["nome"], parte["quantidade"]))
        medidas = {
            tamanho: medir_bando(
                monstros, classe, nivel, tamanho,
                CONFRONTOS_DA_CONFIRMACAO, semente,
            )
            for tamanho in GRUPOS_CONFIRMADOS
        }
        taxa = medidas[GRUPOS_CONFIRMADOS[0]]
        sugestoes.append({
            "veredito_da_busca": candidata["veredito"],
            "bando": [
                {
                    **parte,
                    "cr": (fichas.get(parte["nome"]) or {}).get("cr"),
                    "tipo": ((fichas.get(parte["nome"]) or {}).get("meta") or {}).get("tipo"),
                    "funcao": ((fichas.get(parte["nome"]) or {}).get("meta") or {}).get("funcao") or [],
                }
                for parte in bando
            ],
            "taxa": taxa,
            "por_grupo": {str(k): v for k, v in medidas.items()},
            "na_faixa": taxa is not None and faixa[0] <= taxa <= faixa[1],
            "confrontos": CONFRONTOS_DA_CONFIRMACAO,
        })

    # Reordena DEPOIS de medir: a busca ordenou pela amostra pequena, e a
    # confirmacao e que vale. Quem caiu na faixa vem primeiro, e dentro dela
    # quem ficou mais perto do meio.
    meio_da_faixa = sum(faixa) / 2
    sugestoes.sort(
        key=lambda x: (
            not x["na_faixa"],
            abs((x["taxa"] if x["taxa"] is not None else 0) - meio_da_faixa),
        )
    )

    return {
        "tier": tier,
        "ambiente": ambiente,
        "tipo": tipo,
        "dificuldade": dificuldade,
        "faixa": list(faixa),
        "classe": classe or "predefinido",
        "nivel": nivel,
        "semente": semente,
        "janela_de_cr": list(janela),
        "candidatas_no_bestiario": len(achadas),
        "sugestoes": sugestoes,
        "nenhuma_na_faixa": bool(sugestoes) and not any(
            s["na_faixa"] for s in sugestoes
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tier", type=int, default=2)
    parser.add_argument("--ambiente", default=None,
                        help="um de: " + ", ".join(bestiario.AMBIENTES))
    parser.add_argument("--tipo", default=None, help="o meta.tipo do bestiário")
    parser.add_argument("--dificuldade", default="media",
                        choices=sorted(FAIXAS_DE_VITORIA))
    parser.add_argument("--classe", default=None,
                        help="mede contra um grupo de UMA classe; sem isto, formações fixas")
    parser.add_argument("--nivel", type=int, default=None)
    parser.add_argument("--quantas", type=int, default=3)
    parser.add_argument("--semente", type=int, default=None)
    args = parser.parse_args()

    r = sugerir(
        tier=args.tier, ambiente=args.ambiente, tipo=args.tipo,
        dificuldade=args.dificuldade, classe=args.classe, nivel=args.nivel,
        quantas=args.quantas, semente=args.semente,
    )
    if "erro" in r:
        print(r["erro"])
        if r.get("dica"):
            print(f"  {r['dica']}")
        return 1

    lo, hi = r["faixa"]
    print(
        f"{r['dificuldade']} no tier {r['tier']}: procurando taxa entre "
        f"{lo:.0%} e {hi:.0%} para um grupo de 5."
    )
    print(
        f"{r['candidatas_no_bestiario']} criatura(s) passam nos filtros; "
        f"grupo simulado: {r['classe']} nível {r['nivel']}; semente {r['semente']}."
    )
    print()
    for s in r["sugestoes"]:
        marca = "  " if s["na_faixa"] else "~ "
        partes = [
            f"{p['quantidade']} × {p['nome']} (CR {p['cr']}, {p['tipo']})"
            for p in s["bando"]
        ]
        print(marca + "  +  ".join(partes))
        for tamanho, taxa in s["por_grupo"].items():
            print(f"      grupo {tamanho}: {taxa:.0%}")
    if r["nenhuma_na_faixa"]:
        print()
        print(
            "Nenhuma caiu DENTRO da faixa — as de cima são as mais próximas, "
            "marcadas com ~. Com filtros apertados pode não existir composição "
            "nessa dificuldade; afrouxe o tipo de bicho ou mude o tier."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
