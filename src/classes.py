"""As classes jogáveis e os números de cada tier.

A ficha deixou de ter atributos digitados: o jogador escolhe uma classe e as
perícias em que tem proficiência, e todo o resto — HP, CA, acerto, dano e os
bônus de perícia — sai da tabela da classe no tier atual.

As habilidades de cada tier estão em src/habilidades.py e são penduradas aqui
na carga — passivas, ativas e escolhas, todas valendo. O equipamento do
mercado entra pelo mesmo dicionário de efeitos das passivas (src/itens.py),
então CA e acerto já saem daqui com ele somado.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Optional

from .habilidades import (
    ATIVA,
    ESCOLHA,
    HABILIDADES,
    PASSIVA,
    POR_ID,
    Habilidade,
    juntar,
    juntar_efeito,
)
from .rules import ATRIBUTOS, TIER_MAXIMO, chave_comparacao, mod_save, tier

# As 14 classes do grupo. Só as que têm tabela aqui podem ser escolhidas; as
# outras aparecem como "ainda não disponível" em vez de sumirem da lista.
CLASSES_PREVISTAS = (
    "Bárbaro",
    "Guerreiro",
    "Clérigo",
    "Mago",
    "Feiticeiro",
    "Bruxo",
    "Druida",
    "Monge",
    "Patrulheiro",
    "Paladino",
    "Bardo",
    "Artífice",
    "Xamã",
    "Ladino",
)


# Os dois saves fortes de cada classe (documento "Saves").
#
# O documento não pede tabela nova: os valores dele são, tier a tier, os mesmos
# bônus que a classe já tem para perícia — o save forte usa o bônus de
# proficiência e o fraco usa o de perícia sem proficiência. Então a única coisa
# que muda por classe é quais dois atributos são fortes, e é só isso que fica
# aqui. As 14 classes previstas já estão definidas, mesmo as que ainda não têm
# tabela de números; se um dia entrar uma classe sem save aqui, ela fica fraca
# em tudo em vez de quebrar.
SAVES_FORTES: dict[str, tuple[str, str]] = {
    "ladino": ("DES", "INT"),
    "barbaro": ("FOR", "CON"),
    "guerreiro": ("FOR", "CON"),
    "monge": ("FOR", "DES"),
    "patrulheiro": ("DES", "CON"),
    "paladino": ("FOR", "SAB"),
    "xama": ("SAB", "CAR"),
    # Ainda sem tabela de números, mas já com os saves definidos:
    "mago": ("CON", "INT"),
    "clerigo": ("CON", "SAB"),
    "druida": ("CON", "SAB"),
    "feiticeiro": ("DES", "CON"),
    # O livro novo dá CON e INT ao Artífice; a entrada antiga dizia FOR e CON.
    "artifice": ("CON", "INT"),
    "bardo": ("DES", "CAR"),
    "bruxo": ("SAB", "CAR"),
}


@dataclass(frozen=True)
class NumerosDoTier:
    """O que uma classe tem num tier."""

    hp: int
    ca: int
    pericias: int  # quantas proficiências o jogador escolhe
    bonus_pericia: int  # em perícia sem proficiência
    bonus_proficiencia: int  # em perícia com proficiência
    acerto: int
    dano: str


@dataclass(frozen=True)
class Classe:
    id: str
    nome: str
    resumo: str
    tiers: dict[int, NumerosDoTier]
    habilidades: dict[int, list[Habilidade]] = field(default_factory=dict)
    # Os dois atributos em que a classe resiste melhor; vazio = fraca em tudo.
    saves: tuple[str, ...] = ()

    def numeros(self, nivel: int) -> NumerosDoTier:
        """Os números da classe no nível pedido, pelo tier correspondente."""
        alvo = min(tier(nivel), max(self.tiers))
        return self.tiers[alvo]

    def habilidades_ate(
        self, nivel: int, escolhas: Optional[dict] = None
    ) -> list[tuple[int, Habilidade]]:
        """Tudo que o personagem já tem, do tier 1 até o dele.

        A habilidade com `exige_escolha` só entra para quem escolheu aquela
        opção: o clérigo tem uma magia por círculo, não as três. Sem passar
        `escolhas`, nenhuma das destravadas entra — quem só quer a lista da
        classe (a tabela de referência) vê as escolhas, não os prêmios delas.
        """
        feitas = escolhas or {}
        teto = min(tier(nivel), max(self.tiers))
        todas = [(t, h) for t in range(1, teto + 1) for h in self.habilidades.get(t, [])]
        # As opções que ele tomou. Duas mexem na própria lista: a do Mystic
        # Arcanum `destrava` uma magia de outro tier, e a Segunda Leitura do
        # mago dá usos a mais.
        tomadas = [
            o for _t, h in todas for o in (h.escolha or {}).get("opcoes", [])
            if feitas.get(h.id) == o["id"]
        ]
        destravadas = {o["destrava"] for o in tomadas if o.get("destrava")}
        extra = max(
            ((o.get("efeito") or {}).get("usos_por_descanso", 0) for o in tomadas),
            default=0,
        )
        return [
            (t, _com_mais_usos(h, extra) if extra else h)
            for t, h in todas
            if h.exige_escolha is None
            or feitas.get(h.exige_escolha[0]) == h.exige_escolha[1]
            or h.id in destravadas
        ]

    def habilidades_do_tier(self, tier_alvo: int) -> list[Habilidade]:
        return list(self.habilidades.get(tier_alvo, []))


__all__ = [
    "ATIVA", "CLASSES", "CLASSES_PENDENTES", "CLASSES_PREVISTAS", "Classe",
    "ESCOLHA", "Habilidade", "NumerosDoTier", "PASSIVA", "POR_ID", "SAVES_FORTES",
    "classe", "efeitos", "habilidades", "numeros", "saves", "saves_fortes",
    "tier_maximo_com_tabela",
]


def _com_mais_usos(h: Habilidade, extra: int) -> Habilidade:
    """A mesma habilidade com `extra` usos por descanso, no número e no texto."""
    if not h.usos or h.escopo != "descanso":
        return h
    return replace(
        h, usos={**h.usos, "vezes": h.vezes + extra},
        texto=h.texto.replace(f"{h.vezes}x por", f"{h.vezes + extra}x por", 1),
    )


def _tabela(linhas: list[tuple]) -> dict[int, NumerosDoTier]:
    return {i: NumerosDoTier(*linha) for i, linha in enumerate(linhas, start=1)}


# Cada linha e um tier:  hp, ca, pericias, bonus, prof, acerto, dano
CLASSES: dict[str, Classe] = {
    c.id: c
    for c in (
        Classe(
            "ladino",
            "Ladino",
            "Muitas perícias e o maior dado de dano por acerto.",
            _tabela([
                (17, 15, 6, 3, 5, 5, "2d6+3"),
                (31, 16, 6, 4, 7, 6, "3d6+4"),
                (45, 16, 6, 4, 8, 7, "4d6+4"),
                (59, 17, 6, 5, 10, 8, "5d6+5"),
                (73, 18, 6, 5, 11, 10, "6d6+5"),
                (87, 19, 6, 6, 13, 11, "7d6+5"),
            ]),
        ),
        Classe(
            "barbaro",
            "Bárbaro",
            "O mais duro de derrubar, com o dado de dano mais alto.",
            _tabela([
                (23, 15, 3, 3, 5, 5, "1d12"),
                (43, 16, 3, 4, 7, 7, "1d12+3"),
                (63, 17, 3, 4, 8, 8, "1d12+4"),
                (83, 18, 3, 5, 10, 9, "1d12+4"),
                (103, 19, 3, 5, 11, 11, "1d12+6"),
                (123, 20, 3, 6, 13, 12, "1d12+7"),
            ]),
        ),
        Classe(
            "guerreiro",
            "Guerreiro",
            "A melhor CA e o acerto mais constante.",
            _tabela([
                (21, 17, 3, 3, 5, 6, "1d10+3"),
                (39, 18, 3, 4, 7, 7, "1d10+6"),
                (57, 19, 3, 4, 8, 8, "1d10+6"),
                (75, 20, 3, 5, 10, 9, "1d10+8"),
                (93, 21, 3, 5, 11, 11, "1d10+10"),
                (111, 22, 3, 6, 13, 12, "1d10+10"),
            ]),
        ),
        Classe(
            "monge",
            "Monge",
            "Muitas perícias e ataques rápidos.",
            _tabela([
                (17, 16, 5, 3, 5, 5, "1d6+3"),
                (31, 17, 5, 4, 7, 7, "1d6+4"),
                (45, 18, 6, 4, 8, 8, "1d8+5"),
                (59, 19, 6, 5, 10, 9, "1d8+6"),
                (73, 20, 7, 5, 11, 11, "1d10+6"),
                (87, 21, 7, 6, 13, 12, "1d10+7"),
            ]),
        ),
        Classe(
            "patrulheiro",
            "Patrulheiro",
            # Era "o melhor acerto", e deixou de ser: a CA e o acerto desceram
            # (o T4 perdeu tres de CA e dois de acerto), e no tier 5 ele fica
            # em +10 contra os +11 de meia tabela. O que sobrou dele sem
            # rival e a largura de pericias — oito no tier 5, a maior do jogo.
            "As perícias de exploração mais largas do jogo.",
            _tabela([
                (19, 15, 6, 3, 5, 6, "1d8+3"),
                (35, 15, 6, 4, 7, 7, "1d8+4"),
                (51, 16, 7, 4, 8, 8, "1d8+6"),
                (67, 16, 7, 5, 10, 9, "1d8+6"),
                (83, 17, 8, 5, 11, 10, "1d8+7"),
                (99, 18, 8, 6, 13, 11, "1d10+7"),
            ]),
        ),
        Classe(
            "paladino",
            "Paladino",
            "Linha de frente que cura e protege o grupo.",
            _tabela([
                (21, 17, 3, 3, 5, 6, "1d8+4"),
                (39, 18, 3, 4, 7, 7, "1d8+6"),
                (57, 19, 4, 4, 8, 8, "1d8+6"),
                (75, 20, 4, 5, 10, 9, "1d8+6"),
                (93, 21, 5, 5, 11, 11, "1d8+7"),
                (111, 22, 5, 6, 13, 12, "1d8+8"),
            ]),
        ),
        Classe(
            "xama",
            "Xamã",
            "Apoio: fortalece o grupo enquanto luta.",
            _tabela([
                (17, 16, 5, 3, 5, 5, "1d6+3"),
                (31, 17, 5, 4, 7, 7, "1d6+3"),
                (45, 18, 6, 4, 8, 8, "1d6+4"),
                (59, 19, 6, 5, 10, 9, "1d8+5"),
                (73, 20, 7, 5, 11, 11, "1d10+5"),
                (87, 21, 7, 6, 13, 12, "1d10+6"),
            ]),
        ),
        Classe(
            "clerigo",
            "Clérigo",
            "Cura o grupo e dobra o inimigo com testes de resistência.",
            _tabela([
                (19, 15, 4, 3, 5, 5, "1d8"),
                (31, 16, 4, 4, 7, 7, "1d8+3"),
                (45, 17, 5, 4, 8, 8, "2d8+3"),
                (59, 18, 5, 5, 10, 9, "2d8+4"),
                (73, 19, 6, 5, 11, 11, "3d8+4"),
                (87, 20, 6, 6, 13, 12, "3d8+5"),
            ]),
        ),
        # O HP é o do Clérigo porque os dois são classes de d8. O dado de dano
        # é o que os separa: o Artífice bate com engenhoca, então sobe de d8
        # para d10 e ganha um terceiro degrau no tier 5, onde o Clérigo para
        # em dois. A CA leva um ponto a mais que a dele, porque o livro dá
        # escudo ao Artífice e armadura pesada ao Armorer.
        Classe(
            "artifice",
            "Artífice",
            "Empresta número ao grupo: infunde o equipamento e salva o teste alheio.",
            _tabela([
                (19, 16, 4, 3, 5, 5, "1d10"),
                (31, 17, 4, 4, 7, 7, "1d10"),
                (45, 18, 5, 4, 8, 8, "2d10+2"),
                (59, 19, 5, 5, 10, 9, "2d10+2"),
                (73, 20, 6, 5, 11, 11, "3d10+2"),
                (87, 21, 6, 6, 13, 12, "4d10"),
            ]),
        ),
        # O mais frouxo do jogo, de propósito. O HP segue o padrão exato das
        # outras classes por dado de vida — d12 sobe 20 por tier, d10 sobe 18,
        # d8 sobe 14 —, então o d6 do Mago sobe 12. A CA é a pior de todas,
        # porque ele não veste armadura. E a coluna de dano não é arma: é o
        # cantrip (Fire Bolt, Ray of Frost), na progressão do 5e comprimida em
        # seis tiers. Ele mata rápido porque morre rápido.
        Classe(
            "mago",
            "Mago",
            "Apaga a sala com uma magia e cai em dois golpes.",
            _tabela([
                (15, 13, 4, 3, 5, 5, "1d10"),
                (27, 14, 4, 4, 7, 7, "1d10+2"),
                (39, 15, 5, 4, 8, 8, "2d10+2"),
                (51, 16, 5, 5, 10, 9, "3d10"),
                (63, 17, 6, 5, 11, 11, "3d10"),
                (75, 18, 6, 6, 13, 12, "4d10"),
            ]),
        ),
        # Classe de d8, então o HP é o do Clérigo e do Artífice. A CA fica
        # entre o Mago (13, sem armadura) e o Clérigo (15): o bruxo veste
        # couro. E a coluna de dano é o Eldritch Blast, o cantrip mais famoso
        # do jogo — cresce em raios, não em raios maiores, e para em 3d10,
        # abaixo dos 4d10 do Mago. O que o separa não é o número: é que as
        # magias dele são todas 1x por incursão, poucas e grandes.
        Classe(
            "bruxo",
            "Bruxo",
            "Trocou algo por poder: poucos favores do pacto, e cada um grande.",
            _tabela([
                (19, 14, 4, 3, 5, 5, "1d10"),
                (31, 15, 4, 4, 7, 7, "1d10+2"),
                (45, 16, 5, 4, 8, 8, "2d10"),
                (59, 17, 5, 5, 10, 9, "2d10"),
                (73, 18, 6, 5, 11, 11, "3d10"),
                (87, 19, 6, 6, 13, 12, "3d10"),
            ]),
        ),
        # O quarto d8, e o unico com um trade de verdade: o livro diz que ele
        # nao conjura transformado. Entao o dano base e o pior do jogo — o
        # cantrip dele e para esperar — e a forma e que bate. CA de couro mais
        # escudo, como o clerigo; metal o druida nao veste.
        Classe(
            "druida",
            "Druida",
            "Vira bicho para bater: o dano dele esta na forma, nao nele.",
            _tabela([
                (19, 15, 4, 3, 5, 5, "1d8"),
                (31, 16, 4, 4, 7, 7, "1d8"),
                (45, 17, 5, 4, 8, 8, "2d8"),
                (59, 18, 5, 5, 10, 9, "2d8"),
                (73, 19, 6, 5, 11, 11, "2d8"),
                (87, 20, 6, 6, 13, 12, "3d8"),
            ]),
        ),
        # Mesma tabela do Mago, de proposito: os dois sao d6 e conjuram, e o
        # que os separa nao e o corpo — e o Metamagic, que faz cada magia dele
        # valer mais do que deveria. O Mago tem mais magias; o Feiticeiro tem
        # magias melhores.
        Classe(
            "feiticeiro",
            "Feiticeiro",
            "A magia vem de dentro, e ele a torce: cada feitico sai melhorado.",
            _tabela([
                (15, 13, 4, 3, 5, 5, "1d10"),
                (27, 14, 4, 4, 7, 7, "1d10+2"),
                (39, 15, 5, 4, 8, 8, "2d10+2"),
                (51, 16, 5, 5, 10, 9, "2d10+2"),
                (63, 17, 6, 5, 11, 11, "4d10"),
                (75, 18, 6, 6, 13, 12, "5d10"),
            ]),
        ),
        # Suporte puro. HP e CA do Bruxo (d8, couro), e o cantrip no piso: o
        # Vicious Mockery e um insulto, nao um raio. O que ele tem de sobra e
        # USO — a Inspiracao sai tres vezes por descanso, onde as outras cinco
        # reacoes de socorro do bot tem uma.
        Classe(
            "bardo",
            "Bardo",
            "Sopra o dado em quem falhou: a classe que faz o grupo acertar.",
            # +13 de vida em TODO tier, e nao 12/14/14/14: o bardo e a unica
            # classe com o passo parelho, por pedido do grupo.
            _tabela([
                (19, 14, 4, 3, 5, 5, "1d6"),
                (32, 14, 4, 4, 7, 7, "1d6+2"),
                (45, 15, 5, 4, 8, 8, "2d6"),
                (58, 15, 5, 5, 10, 9, "2d6"),
                (71, 16, 6, 5, 11, 11, "3d6"),
                (84, 17, 6, 6, 13, 12, "3d6"),
            ]),
        ),
    )
}

# As habilidades vivem em habilidades.py e sao penduradas na classe aqui.
for _id, _tabela_hab in HABILIDADES.items():
    object.__setattr__(CLASSES[_id], "habilidades", _tabela_hab)

for _id, _fortes in SAVES_FORTES.items():
    if _id in CLASSES:
        object.__setattr__(CLASSES[_id], "saves", tuple(_fortes))

CLASSES_PENDENTES = tuple(
    nome
    for nome in CLASSES_PREVISTAS
    if chave_comparacao(nome) not in {chave_comparacao(c.nome) for c in CLASSES.values()}
)

_INDICE = {}
for _classe in CLASSES.values():
    _INDICE[chave_comparacao(_classe.nome)] = _classe
    _INDICE[_classe.id] = _classe


def classe(identificador: Optional[str]) -> Optional[Classe]:
    """Aceita o id ('xama'), o nome ('Xamã') ou a grafia sem acento."""
    if not identificador:
        return None
    return _INDICE.get(chave_comparacao(str(identificador)))


def numeros(identificador: Optional[str], nivel: int) -> Optional[NumerosDoTier]:
    alvo = classe(identificador)
    return alvo.numeros(nivel) if alvo else None


# Quanto a CD de uma habilidade de jogador fica acima do acerto da classe. É a
# conta do 5e (8 + proficiência), encostada no número que a tabela já tem: a
# classe que acerta melhor também é mais difícil de resistir, e a CD acompanha
# o save das criaturas, que sobe de +0 no tier 1 para +6 no tier 5.
BASE_DA_CD = 8


def cd_de_habilidade(identificador: Optional[str], nivel: int) -> int:
    """A CD do teste de resistência que uma habilidade daquela classe força.

    Clérigo: 13 no tier 1, subindo até 19 no tier 5. Classe sem tabela de
    números cai na CD do tier 1, que é o mínimo defensável.
    """
    do_tier = numeros(identificador, nivel)
    return BASE_DA_CD + (do_tier.acerto if do_tier else 5)


def habilidades(
    identificador: Optional[str], nivel: int, escolhas: Optional[dict] = None
) -> list[tuple[int, Habilidade]]:
    """As habilidades que o personagem já tem, com o tier de cada uma.

    `escolhas` destrava as que dependem de uma decisão — a magia do clérigo.
    """
    alvo = classe(identificador)
    return alvo.habilidades_ate(nivel, escolhas) if alvo else []


def saves_fortes(identificador: Optional[str]) -> tuple[str, ...]:
    """Os dois atributos em que a classe resiste melhor. Vazio = fraca em tudo."""
    alvo = classe(identificador)
    if alvo is not None:
        return alvo.saves
    return tuple(SAVES_FORTES.get(chave_comparacao(str(identificador or "")), ()))


def saves(
    identificador: Optional[str], nivel: int, efeitos_ligados: Optional[dict] = None
) -> dict[str, int]:
    """O modificador de cada save do personagem naquele nível."""
    tabela = numeros(identificador, nivel)
    if tabela is None:
        return {}
    fortes = saves_fortes(identificador)
    return {
        atributo: mod_save(atributo, tabela, fortes, efeitos_ligados)
        for atributo in ATRIBUTOS
    }


def efeitos(
    identificador: Optional[str], nivel: int, escolhas: Optional[dict] = None
) -> dict:
    """O que as passivas e as escolhas do personagem somam, pronto para o motor.

    `escolhas` é o que o jogador decidiu em cada tier: {habilidade_id: valor}.
    """
    # Com as escolhas: a terceira metamagia do feiticeiro só existe para quem
    # escolheu tê-la, e sem isto o efeito dela seria gravado e nunca lido.
    lista = [h for _tier, h in habilidades(identificador, nivel, escolhas)]
    juntos = juntar(lista)
    for habilidade in lista:
        decidido = (escolhas or {}).get(habilidade.id)
        if not decidido or not habilidade.decidivel:
            continue
        juntar_escolha(juntos, habilidade, decidido)
    return juntos


def opcoes_disponiveis(habilidade: Habilidade, feitas: Optional[dict] = None) -> list:
    """As opções que o personagem ainda pode escolher nesta decisão.

    Hoje serve a uma regra só: **a mesma metamagia não entra duas vezes**. O
    feiticeiro escolhe uma no tier 2 e outra no 4, e as quatro do tier 4
    repetem três do tier 2 com outro id — então dava para pegar Empowered
    duas vezes e consolidar com `max()`, isto é, gastar a segunda decisão
    para não ganhar nada.

    O corte é pelo NOME, e não pelo id, justamente porque os ids diferem
    (`empowered` e `empowered_2`): o que o jogador tem é a metamagia, não a
    linha da tabela. `nao_repete` lista de quais decisões anteriores olhar.
    """
    forma = habilidade.escolha or {}
    opcoes = list(forma.get("opcoes", []))
    anteriores = forma.get("nao_repete") or ()
    if not anteriores or not feitas:
        return opcoes
    tomados = set()
    for outra_id in anteriores:
        escolhido = feitas.get(outra_id)
        if not escolhido:
            continue
        for h in POR_ID.values():
            for o in (h.escolha or {}).get("opcoes", []):
                if o["id"] == escolhido:
                    tomados.add(o["nome"])
    return [o for o in opcoes if o["nome"] not in tomados]


def juntar_escolha(juntos: dict, habilidade: Habilidade, decidido) -> None:
    """Aplica uma escolha já feita sobre os efeitos acumulados."""
    forma = habilidade.escolha or {}
    if forma.get("tipo") == "opcao":
        opcao = next(
            (o for o in forma.get("opcoes", []) if o["id"] == decidido), None
        )
        if opcao:
            juntar_efeito(juntos, opcao.get("efeito") or {})
        return
    if forma.get("aplica") == "expertise":
        juntos["expertise"] = sorted(set(juntos["expertise"]) | set(decidido or []))


def escolhas_pendentes(
    identificador: Optional[str], nivel: int, feitas: Optional[dict] = None
) -> list[tuple[int, Habilidade]]:
    """As decisões que o personagem já podia ter tomado e ainda não tomou.

    `feitas` entra duas vezes: tira da fila o que já foi decidido e destrava a
    escolha que depende de outra. O Taumaturgo do clérigo é a encadeada —
    escolher o domínio faz aparecer a pergunta de quais duas perícias.
    """
    feitas = feitas or {}
    return [
        (t, h)
        for t, h in habilidades(identificador, nivel, feitas)
        if h.decidivel and not feitas.get(h.id)
    ]


def pericias_extras(identificador: Optional[str], nivel: int, escolhas: dict) -> list[str]:
    """Proficiências ganhas por escolha (Primal Knowledge), fora a cota da classe.

    `escolhas` também precisa ir para `habilidades`: o Saber do Taumaturgo só
    existe para quem escolheu o domínio, e sem isso as perícias dele seriam
    gravadas e nunca lidas.
    """
    extras: list[str] = []
    for _tier, habilidade in habilidades(identificador, nivel, escolhas):
        forma = habilidade.escolha or {}
        if forma.get("aplica") != "proficiencia":
            continue
        for pericia in (escolhas or {}).get(habilidade.id) or []:
            if pericia not in extras:
                extras.append(pericia)
    return extras


def tier_maximo_com_tabela() -> int:
    """Até que tier as tabelas vão hoje — o teto de nível sai daqui."""
    return min(TIER_MAXIMO, min(max(c.tiers) for c in CLASSES.values()))
