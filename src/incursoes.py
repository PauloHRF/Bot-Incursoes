"""Definição de incursões e do banco de salas de cada Organização.

Uma incursão guarda a lore de abertura, a lore de fecho (quando o grupo vence),
o tamanho (curta, média ou longa) e a sala final. As salas do meio não são
escritas na incursão: são sorteadas do banco da Organização quando a run começa,
então duas runs da mesma incursão percorrem caminhos diferentes.
"""
from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional, Sequence

from . import aleatorio, condicoes
from .rules import (
    ATRIBUTOS,
    TIER_MAXIMO,
    cd_no_tier,
    chave_comparacao,
    nivel_maximo_do_tier,
    normalizar_pericia,
)

TIPOS_SALA = ("Combate", "Descanso", "Armadilha", "Evento", "Tesouro")
ORGANIZACOES = (
    "Vórtice Oculto",
    "Aliança das Sombras",
    "Guilda dos Mortos",
    "Sentinelas do Alvorecer",
)

# O artigo de cada Organização, para a frase que a cita ganhar um ("o Vórtice
# Oculto fica sabendo"). Escrito à mão, e não deduzido: "Aliança" é feminino,
# "Sentinelas" é plural, e nenhuma das duas coisas sai da terminação do nome —
# a mesma pegadinha do `consumiveis.ARTIGO_DO_BUFF`. Um teste confere que as
# quatro estão aqui, senão a quinta Organização entraria sem artigo em
# silêncio.
ARTIGO_DA_ORGANIZACAO = {
    "Vórtice Oculto": "o",
    "Aliança das Sombras": "a",
    "Guilda dos Mortos": "a",
    "Sentinelas do Alvorecer": "as",
}


def com_artigo(organizacao: str) -> str:
    """'o Vórtice Oculto', 'as Sentinelas do Alvorecer'.

    Sem artigo conhecido devolve o nome puro: nome novo sai sem o artigo, que
    é esquisito mas correto, em vez de sair com o artigo errado.
    """
    artigo = ARTIGO_DA_ORGANIZACAO.get(organizacao)
    return f"{artigo} {organizacao}" if artigo else organizacao
DIFICULDADES = ("Fácil", "Média", "Difícil")
# A CD (no tier 1) que a dificuldade dá quando a sala não escreve uma. O
# Estúdio só pergunta a dificuldade; `cd` escrita à mão ainda manda.
CD_DA_DIFICULDADE = {"Fácil": 12, "Média": 15, "Difícil": 18}
# A soma de margens que vence uma sala de teste quando ela não escreve uma.
ALVO_PADRAO = 10

# A classificação temática da sala, para a dungeon poder pedir só um tipo de
# lugar. Lista FECHADA de propósito: tema livre em texto tira a sala do sorteio
# em silêncio quando vem digitado errado, que é exatamente o acidente das salas
# de Descanso escritas à mão — estão nos arquivos e não existem no jogo.
#
# Tema é ETIQUETA, e não gaveta: a sala carrega TODOS os temas em que ela cabe.
# A conta obriga. O maior banco tem 13 salas utilizáveis e uma Longa atravessa
# 7 (9 para oferecer 3 portas em toda parada, porque o sorteio nunca repete
# sala). Tema que dividisse o banco em gavetas não daria uma Longa em gaveta
# nenhuma; tema que se acumula na mesma sala mantém o pool inteiro de pé.
#
# Sala sem tema nenhum serve a qualquer tema — é o que deixa todo arquivo
# escrito antes disto continuar valendo sem ser tocado.
TEMAS = (
    "urbano",
    "cripta",
    "fortaleza",
    "arcano",
    "sagrado",
    "natureza",
    "agua",
    "escuridao",
)

# Quanto a CD de uma Armadilha cai em relação à escrita na planilha. Passar numa
# armadilha não dá nada — só evita o dano e o debuff —, então ela precisa ser
# mais fácil que um Evento para valer o voto.
DESCONTO_CD_ARMADILHA = 3

# Quantas salas o grupo atravessa antes do objetivo, por tamanho.
TAMANHOS = {"Curta": 3, "Média": 5, "Longa": 7}

# Os dois tipos de descanso. O normal é o de sempre: cura metade e deixa cada
# um limpar uma condição. O duro é uma troca — cura mais, e cobra.
DESCANSO_NORMAL = "normal"
DESCANSO_DURO = "duro"

# Onde o descanso entra no caminho, pelo tamanho da incursão. A chave é a
# PARADA, e descanso é parada a mais: na Média as salas ficam nas paradas
# 1, 2, 3, 5 e 6, com o descanso na 4.
#
# O descanso deixou de ser sorteado. Ele era uma sala do banco como as outras,
# então um grupo podia atravessar uma Longa inteira sem nenhum — e outro
# pegava dois. O que a sala do meio do caminho cobra é HP, e o HP não volta
# entre salas: sem descanso garantido, a run longa era decidida pelo sorteio.
DESCANSOS_DO_CAMINHO: dict[int, dict[int, str]] = {
    3: {},
    5: {4: DESCANSO_NORMAL},
    7: {4: DESCANSO_NORMAL, 8: DESCANSO_DURO},
}


# A sala do descanso duro não vem de banco: ela é a mesma em toda Organização,
# porque o que decide ali são as TROCAS e não a ficção do lugar. Existe como
# `Sala` para o resto da máquina não precisar saber que ela é especial — ela
# entra em `run_salas`, conta como parada vencida e aparece no caminho do fecho
# como qualquer outra.
ID_DO_DESCANSO_DURO = "DESCANSO_DURO"


def paradas_do_caminho(passos: int) -> int:
    """As salas mais os descansos daquele tamanho."""
    return passos + len(DESCANSOS_DO_CAMINHO.get(passos, {}))


def descanso_da_parada(passos: int, parada: int) -> Optional[str]:
    """Que descanso cai naquela parada, ou None quando ela é sala sorteada."""
    return DESCANSOS_DO_CAMINHO.get(passos, {}).get(parada)

# Quantas opções o grupo recebe em cada passo.
OPCOES_POR_PASSO = 3

# Quantas criaturas uma sala de combate pode ter.
MAX_INIMIGOS = 6

# Os tetos do Discord para um embed. O texto da sala e a lore vão DIRETO para
# `description=`, e o nome vai para `title=`, sem corte: acima destes números o
# Discord recusa a mensagem inteira, e a sala quebra na hora em que o grupo
# abre a porta. Por isso aqui é recusa de validação, e não aviso — falhar no
# arquivo é barato, falhar na frente de cinco pessoas no meio da run não é.
#
# O aviso (texto legal mas longo demais para um celular) é outra coisa e mora
# em `tools/validar_conteudo.py`, que é onde avisos podem viver sem barrar.
LIMITE_TITULO = 256
LIMITE_DESCRICAO = 4096
LIMITE_CAMPO = 1024

# O anúncio do recrutamento mostra só o primeiro parágrafo da lore, cortado
# neste tamanho (`embeds.chamada`). Mora aqui, junto dos outros tetos de
# texto, para o Estúdio mostrar o mesmo corte na prévia sem copiar o número.
LIMITE_CHAMADA = 400

# Quantos golpes uma criatura pode dar por rodada, e quantos alvos a habilidade
# dela pode pegar de uma vez.
MAX_ATAQUES_DO_MONSTRO = 8
MAX_ALVOS = 6

# No lugar do atributo do save: a habilidade rola ataque contra a CA do alvo em
# vez de pedir resistência. É a pancada física — o Golpe Poderoso do troll, que
# a armadura apara em vez de a Constituição aguentar. Sem CD, porque quem rola
# é a criatura.
ATAQUE = "ATK"

# Tipos que resolvem a sala por teste de perícia (margem vs CD).
TIPOS_COM_TESTE = ("Armadilha", "Evento", "Tesouro")

# Soma de termos: "2d6+3", "1d10", "3d8+3+2d6" (corte mais veneno no mesmo golpe).
EXPR_DANO = re.compile(
    r"^\s*[+-]?(?:\d*d\d+|\d+)(?:\s*[+-]\s*(?:\d*d\d+|\d+))*\s*$", re.IGNORECASE
)

_INDICE_TIPOS = {chave_comparacao(t): t for t in TIPOS_SALA}
_INDICE_ORGS = {chave_comparacao(o): o for o in ORGANIZACOES}
_INDICE_DIFS = {chave_comparacao(d): d for d in DIFICULDADES}
_INDICE_TEMAS = {chave_comparacao(t): t for t in TEMAS}
_INDICE_TAMANHOS = {chave_comparacao(t): t for t in TAMANHOS}


def arquivo_da_organizacao(organizacao: str) -> str:
    """Nome de arquivo do banco daquela Organização: 'Vórtice Oculto' -> vortice_oculto."""
    return chave_comparacao(organizacao).replace(" ", "_")


class ErroDeValidacao(Exception):
    """Agrupa todos os problemas encontrados, em vez de estourar no primeiro."""

    def __init__(self, problemas: list[str]):
        self.problemas = problemas
        super().__init__(f"{len(problemas)} problema(s) encontrado(s)")

    def __str__(self) -> str:
        return "\n".join(f"  - {p}" for p in self.problemas)


@dataclass
class HabilidadeDoMonstro:
    """A ação especial de uma criatura: força um teste de resistência.

    Ela toma a ação do turno — a criatura usa a habilidade *em vez* de atacar.
    `cada` é o ritmo: com 2, ela sai nas rodadas 2, 4, 6..., o que dá ao grupo
    uma rodada de respiro entre uma e outra.

    Com `save` em ATAQUE a conta inverte: a criatura rola ataque contra a CA do
    alvo, que não rola nada, e a CD não vale. O bônus é o do primeiro golpe
    dela — a ficha não dá um número próprio para a habilidade.
    """

    nome: str
    save: str  # o atributo que o alvo rola: FOR, DES, CON, INT, SAB, CAR — ou ATAQUE
    cd: int = 0
    texto: str = ""
    dano: Optional[str] = None  # o que quem falha sofre, se houver
    alvos: int = 1
    atordoa: int = 0  # rodadas de atordoamento em quem falhar
    # Condições de `src/condicoes.py` que quem falha carrega para fora da sala.
    debuff: list[str] = field(default_factory=list)
    cada: int = 2
    # Recharge 5–6 da 5e: sai na primeira rodada e, depois de usada, volta
    # quando um d6 tira este número ou mais. Com recarga, `cada` não vale.
    recarga: Optional[int] = None
    # "e refazem o save no final do turno": em vez de durar um número fixo de
    # rodadas, o efeito acaba quando o alvo passa no teste.
    save_repete: bool = False
    # "ou metade do dano num sucesso": quem resiste nao escapa inteiro.
    metade: bool = False

    @property
    def e_ataque(self) -> bool:
        """A habilidade rola ataque contra a CA, em vez de impor resistência."""
        return self.save == ATAQUE

    def disponivel(self, rodada: int) -> bool:
        """Só para o ritmo fixo; a recarga é decidida pela criatura, com dado."""
        if self.recarga:
            return True
        return self.cada > 0 and rodada % self.cada == 0

    def recarregou(self, rng=None) -> bool:
        """Rola o d6 da recarga. Sem recarga declarada, está sempre pronta."""
        if not self.recarga:
            return True
        gerador = aleatorio.gerador(rng)
        return gerador.randint(1, 6) >= self.recarga

    def para_dict(self) -> dict[str, Any]:
        return {
            "nome": self.nome,
            "save": self.save,
            "cd": self.cd,
            "texto": self.texto,
            "dano": self.dano,
            "alvos": self.alvos,
            "atordoa": self.atordoa,
            "debuff": list(self.debuff),
            "cada": self.cada,
            "recarga": self.recarga,
            "save_repete": self.save_repete,
            "metade": self.metade,
        }


@dataclass
class GolpeDoMonstro:
    """Um golpe da sequencia de ataques de uma criatura.

    O dragao morde e arranha duas vezes: tres golpes, cada um com acerto e dano
    proprios. `efeito` e o teste que o golpe impoe quando acerta (a garra do
    carnical que paralisa, a picada da aranha que envenena).
    """

    nome: str
    ataque: int
    dano: str
    efeito: Optional[HabilidadeDoMonstro] = None

    def para_dict(self) -> dict[str, Any]:
        dados: dict[str, Any] = {"nome": self.nome, "ataque": self.ataque, "dano": self.dano}
        if self.efeito:
            dados["efeito"] = self.efeito.para_dict()
        return dados

    @classmethod
    def de_dict(cls, dados: dict[str, Any]) -> "GolpeDoMonstro":
        efeito = dados.get("efeito")
        return cls(
            nome=dados["nome"],
            ataque=dados["ataque"],
            dano=dados["dano"],
            efeito=HabilidadeDoMonstro(**efeito) if efeito else None,
        )


@dataclass
class Monstro:
    nome: str
    ca: int
    ataque: int
    dano: str
    hp: int
    ataques: int = 1
    # Resistências da criatura: {atributo: modificador}. O que faltar aqui o
    # motor deduz do bônus de ataque dela.
    saves: dict[str, int] = field(default_factory=dict)
    saves_vantagem: list[str] = field(default_factory=list)
    habilidade: Optional[HabilidadeDoMonstro] = None
    # Golpes diferentes por rodada. Vazio = `ataques` vezes o golpe de
    # `ataque`/`dano`, que e o que a planilha escreve a mao.
    golpes: list[GolpeDoMonstro] = field(default_factory=list)
    # Taticas de Matilha: vantagem enquanto outra criatura estiver de pe.
    matilha: bool = False
    # Regeneracao: HP que recupera no comeco da vez, se estiver de pe.
    regeneracao: int = 0

    def para_dict(self) -> dict[str, Any]:
        dados: dict[str, Any] = {
            "nome": self.nome,
            "ca": self.ca,
            "ataque": self.ataque,
            "dano": self.dano,
            "hp": self.hp,
            "ataques": self.ataques,
        }
        if self.saves:
            dados["saves"] = dict(self.saves)
        if self.saves_vantagem:
            dados["saves_vantagem"] = list(self.saves_vantagem)
        if self.habilidade:
            dados["habilidade"] = self.habilidade.para_dict()
        if self.golpes:
            dados["golpes"] = [g.para_dict() for g in self.golpes]
        if self.matilha:
            dados["matilha"] = True
        if self.regeneracao:
            dados["regeneracao"] = self.regeneracao
        return dados


def _do_tier(
    por_tier: dict[int, list[Monstro]], tier: Optional[int]
) -> list[Monstro]:
    """O tier exato, senão o maior escrito abaixo, senão o menor escrito.

    Serve à variante por tema, que não tem lista solta para onde cair: ou ela
    responde alguma coisa, ou quem chama desce para o combate padrão.
    """
    if not por_tier:
        return []
    if tier:
        if tier in por_tier:
            return por_tier[tier]
        abaixo = [t for t in por_tier if t <= tier]
        if abaixo:
            return por_tier[max(abaixo)]
    return por_tier[min(por_tier)]


@dataclass
class Sala:
    id: str
    nome: str
    tipo: str
    descricao: str
    dificuldade: Optional[str] = None
    cd: Optional[int] = None
    alvo_progresso: Optional[int] = None
    pericias: list[str] = field(default_factory=list)
    # Em que lugares esta sala cabe. Vazio quer dizer "cabe em qualquer um",
    # e não "não cabe em nenhum": ver o comentário de TEMAS.
    temas: list[str] = field(default_factory=list)
    imagem: Optional[str] = None
    monstros: list[Monstro] = field(default_factory=list)
    # As criaturas por tier do GRUPO. A ficha escrita vale como ela está:
    # nada é esticado por multiplicador. Se a criatura não serve ao tier, o
    # conteúdo usa outra — é para isso que o bestiário tem centenas delas,
    # do CR 0 para cima. Antes havia um `escalar_monstro` que multiplicava o HP e o
    # dano pelo tier, e ele batia em cima de criaturas já escritas em força
    # cheia de Monster Manual: cinco Gárgulas de 52 HP viravam 416 HP numa
    # sala de tier 2, e o grupo era dizimado sempre.
    monstros_por_tier: dict[int, list[Monstro]] = field(default_factory=dict)
    # O combate que ESTE tema encontra nesta sala: tema -> tier -> criaturas.
    # Esparso de propósito. Os dois eixos multiplicam — uma sala que já escreve
    # três tiers, com dois temas, viraria seis listas —, então a variante é
    # escrita só onde o autor quer uma, e a sala sem nenhuma se comporta
    # exatamente como antes do tema existir.
    monstros_por_tema: dict[str, dict[int, list[Monstro]]] = field(
        default_factory=dict
    )
    recompensa: Optional[str] = None
    pontos_organizacao: int = 0
    # O buff que o Evento vencido dá, e o debuff que a Armadilha perdida
    # deixa. None é o sorteio de sempre.
    buff: Optional[str] = None
    debuff: Optional[str] = None

    def tema_em_jogo(
        self, pedidos: Sequence[str], rng: Optional[Any] = None
    ) -> Optional[str]:
        """Qual tema desta sala vale neste caminho, ou None.

        Só vale o tema que a sala TEM e a incursão PEDIU. Sem filtro de tema,
        ou sem tema na sala, não há tema em jogo e o combate é o padrão.

        Com mais de um candidato a escolha é sorteada, e quem chama passa um
        `rng` semeado pela run: a mesma sala, na mesma run, tem que dar sempre
        o mesmo tema, senão o combate mudaria a cada vez que a tela fosse
        redesenhada ou o bot reiniciasse.
        """
        pedidos = set(pedidos or ())
        candidatos = [t for t in self.temas if t in pedidos]
        if not candidatos:
            return None
        if len(candidatos) == 1:
            return candidatos[0]
        return (rng or random).choice(candidatos)

    def monstros_do_tier(
        self, tier: Optional[int] = None, tema: Optional[str] = None
    ) -> list[Monstro]:
        """As criaturas que ESTE tier encontra nesta sala, neste tema.

        Três degraus, nesta ordem:

        1. a variante do tema, com a mesma queda por tier dentro dela;
        2. `monstros_por_tier`, que é o combate padrão da sala;
        3. a lista solta `monstros`, que é o que o conteúdo antigo tem.

        Dentro de cada um, o tier exato quando está escrito; senão o maior
        tier escrito abaixo dele, porque conteúdo de tier baixo é jogável por
        grupo alto e o contrário não.
        """
        if tema:
            do_tema = self.monstros_por_tema.get(tema)
            if do_tema:
                achados = _do_tier(do_tema, tier)
                if achados:
                    return achados
        if tier and self.monstros_por_tier:
            if tier in self.monstros_por_tier:
                return self.monstros_por_tier[tier]
            abaixo = [t for t in self.monstros_por_tier if t <= tier]
            if abaixo:
                return self.monstros_por_tier[max(abaixo)]
        if self.monstros_por_tier and not self.monstros:
            # Sala que só tem lista por tier: o menor escrito é o piso.
            return self.monstros_por_tier[min(self.monstros_por_tier)]
        return self.monstros

    @property
    def monstro(self) -> Optional[Monstro]:
        """O primeiro inimigo da sala, para quando basta um nome."""
        if self.monstros:
            return self.monstros[0]
        do_tier = self.monstros_do_tier()
        return do_tier[0] if do_tier else None

    def cd_efetiva(self, tier: Optional[int] = None) -> Optional[int]:
        """A CD que o grupo rola de fato, no tier da incursão.

        Três coisas num lugar só, porque as três são regra do bot e não
        conteúdo: a CD escrita é a do tier 1, o tier soma o ajuste
        (`rules.cd_no_tier`), e Armadilha ganha desconto.

        Armadilha sai mais fácil que Evento de propósito: passar nela não dá
        nada, só evita o dano e o debuff. Sem esse desconto ela nunca
        competiria na votação.

        Recebe o tier em vez de guardá-lo: a mesma `Sala` do banco da
        Organização serve incursões de tiers diferentes, e gravar o tier nela
        daria a CD de quem passou por ali antes.
        """
        if self.cd is None:
            return None
        base = cd_no_tier(self.cd, tier)
        if self.tipo == "Armadilha":
            return max(1, base - DESCONTO_CD_ARMADILHA)
        return base

    def serve_ao_tema(self, pedidos: Sequence[str]) -> bool:
        """Se esta sala entra num filtro que pediu aqueles temas.

        Duas portas abertas, e as duas de propósito: sem tema pedido entra
        tudo (é a incursão que não filtra), e sala sem tema escrito entra
        sempre (é o conteúdo de antes do tema, que não pode sumir).

        A comparação é OU e não E: a sala entra se tiver QUALQUER um dos temas
        pedidos. Exigir todos esvaziaria o pool — ver o comentário de TEMAS.
        """
        if not pedidos:
            return True
        if not self.temas:
            return True
        return any(t in self.temas for t in pedidos)

    @property
    def tem_teste(self) -> bool:
        return self.tipo in TIPOS_COM_TESTE

    @property
    def e_combate(self) -> bool:
        return self.tipo == "Combate"

    def para_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "nome": self.nome,
            "tipo": self.tipo,
            "descricao": self.descricao,
            "dificuldade": self.dificuldade,
            "cd": self.cd,
            "alvo_progresso": self.alvo_progresso,
            "pericias": self.pericias,
            "temas": self.temas,
            "imagem": self.imagem,
            "recompensa": self.recompensa,
            "pontos_organizacao": self.pontos_organizacao,
            **({"buff": self.buff} if self.buff else {}),
            **({"debuff": self.debuff} if self.debuff else {}),
            "monstros": [m.para_dict() for m in self.monstros],
            "monstros_por_tier": {
                str(tier): [m.para_dict() for m in lista]
                for tier, lista in sorted(self.monstros_por_tier.items())
            },
            # Só quando há variante: sala sem nenhuma não ganha um objeto
            # vazio no arquivo.
            **(
                {
                    "monstros_por_tema": {
                        tema: {
                            str(tier): [m.para_dict() for m in lista]
                            for tier, lista in sorted(por_tier.items())
                        }
                        for tema, por_tier in sorted(self.monstros_por_tema.items())
                    }
                }
                if self.monstros_por_tema
                else {}
            ),
        }


@dataclass
class BancoDeSalas:
    """As salas que o sorteio de uma Organização pode oferecer."""

    organizacao: str
    salas: list[Sala]

    def sala(self, sala_id: str) -> Optional[Sala]:
        for s in self.salas:
            if s.id == sala_id:
                return s
        return None

    def para_dict(self) -> dict[str, Any]:
        return {
            "organizacao": self.organizacao,
            "salas": [s.para_dict() for s in self.salas],
        }


def sala_do_descanso_duro() -> Sala:
    """A parada do descanso duro, igual em toda Organização.

    Função e não constante de módulo porque `Sala` tem campos de lista: uma
    instância só, compartilhada por todas as runs, seria estado global.
    """
    return Sala(
        id=ID_DO_DESCANSO_DURO,
        nome="A Última Vigília",
        tipo="Descanso",
        descricao=(
            "Falta uma sala, e o grupo sabe disso. Aqui não há cama, não há "
            "fogo e não há tempo: há o que cada um está disposto a gastar "
            "para chegar de pé na última porta."
        ),
    )


def salas_sorteaveis(banco: BancoDeSalas) -> list[Sala]:
    """As salas que o sorteio pode oferecer: o banco menos o Descanso.

    A sala de Descanso do banco não é sorteada — ela é o cenário da parada
    fixa de descanso, que `_sala_de_descanso` vai buscar. Sem esta exclusão o
    grupo podia tirar um segundo descanso na votação e o caminho fixo deixaria
    de valer.

    Existe aqui, e não solta dentro do cog, porque a mesma regra decide duas
    coisas: o que é oferecido na votação e o que conta na conta do pool. As
    duas têm de usar a mesma lista, senão o validador libera uma dungeon que
    trava no meio.
    """
    return [s for s in banco.salas if s.tipo != "Descanso"]


@dataclass
class FiltroDeSalas:
    """Quais salas do banco esta incursão pode sortear.

    Três etapas, nesta ordem, e a ordem é a regra:

    1. `temas` — a sala entra se tiver QUALQUER um deles. É OU, e não E:
       exigir todos esvaziaria o pool (ver o comentário de TEMAS). Sala sem
       tema escrito entra sempre.
    2. `incluir` — quando existe, ELE é o pool, e `temas` passa a não valer.
       "Apenas as salas VO03, VO07 e VO11" quer dizer exatamente isso.
    3. `excluir` — tira as listadas, sempre por último, inclusive de `incluir`.

    Filtro vazio é o banco inteiro, que é o que toda incursão escrita antes
    disto faz sem saber.
    """

    temas: list[str] = field(default_factory=list)
    incluir: list[str] = field(default_factory=list)
    excluir: list[str] = field(default_factory=list)

    @property
    def vazio(self) -> bool:
        return not (self.temas or self.incluir or self.excluir)

    def aplicar(self, salas: Sequence[Sala]) -> list[Sala]:
        """O pool que sobra. Recebe as sorteáveis, não o banco cru."""
        if self.incluir:
            pedidos = set(self.incluir)
            pool = [s for s in salas if s.id in pedidos]
        else:
            pool = [s for s in salas if s.serve_ao_tema(self.temas)]
        fora = set(self.excluir)
        return [s for s in pool if s.id not in fora]

    def para_dict(self) -> dict[str, Any]:
        """Só as partes que têm conteúdo: lista vazia não vira ruído no JSON."""
        return {
            chave: valor
            for chave, valor in (
                ("temas", self.temas),
                ("incluir", self.incluir),
                ("excluir", self.excluir),
            )
            if valor
        }


@dataclass
class Incursao:
    id: str
    nome: str
    organizacao: str
    lore_inicial: str
    objetivo: Sala
    tamanho: str = "Média"
    # Teto de nível do grupo: quem está acima deste tier não entra. Sem valor na
    # planilha, a incursão fica aberta a todo mundo em vez de trancar o servidor.
    tier: int = TIER_MAXIMO
    lore_final: Optional[str] = None
    imagem_capa: Optional[str] = None
    imagem_epilogo: Optional[str] = None
    recompensa_mes: int = 10
    pontos_conclusao: int = 10
    # Quais salas do banco esta incursão sorteia. Vazio = o banco inteiro.
    filtro: FiltroDeSalas = field(default_factory=FiltroDeSalas)

    @property
    def passos(self) -> int:
        """Quantas SALAS o grupo atravessa antes do objetivo."""
        return TAMANHOS[self.tamanho]

    @property
    def paradas(self) -> int:
        """Quantas PARADAS o caminho tem: as salas mais os descansos.

        Descanso é parada a mais, e não sala: a Média tem as cinco salas dela
        e o descanso entre a terceira e a quarta, seis paradas no total.
        """
        return paradas_do_caminho(self.passos)

    def descanso_da_parada(self, parada: int) -> Optional[str]:
        """`DESCANSO_NORMAL`, `DESCANSO_DURO` ou None (sala sorteada)."""
        return descanso_da_parada(self.passos, parada)

    @property
    def aberta_a_todos(self) -> bool:
        return self.tier >= TIER_MAXIMO

    def para_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "nome": self.nome,
            "organizacao": self.organizacao,
            "tamanho": self.tamanho,
            "tier": self.tier,
            "lore_inicial": self.lore_inicial,
            "lore_final": self.lore_final,
            "imagem_capa": self.imagem_capa,
            **({"imagem_epilogo": self.imagem_epilogo} if self.imagem_epilogo else {}),
            "recompensa_mes": self.recompensa_mes,
            "pontos_conclusao": self.pontos_conclusao,
            # Só quando há filtro: incursão sem filtro não ganha um campo
            # vazio no arquivo, que é ruído para quem lê o JSON depois.
            **({"filtro": self.filtro.para_dict()} if not self.filtro.vazio else {}),
            "objetivo": self.objetivo.para_dict(),
        }


def _inteiro(valor: Any) -> Optional[int]:
    if valor is None or valor == "":
        return None
    try:
        return int(float(valor))
    except (TypeError, ValueError):
        return None


# Os campos de uma criatura nas planilhas, alem dos basicos. Ficam aqui para os
# tres lugares que leem criatura (linha da sala, aba Monstros e o chefe da
# incursao) enxergarem exatamente as mesmas colunas.
CAMPOS_DE_CRIATURA = (
    "ataques", "saves", "saves_vantagem",
    "habilidade", "habilidade_texto", "habilidade_save", "habilidade_cd",
    "habilidade_dano", "habilidade_alvos", "habilidade_atordoa", "habilidade_cada",
    "habilidade_recarga", "habilidade_save_repete", "habilidade_metade",
)


def criatura_de_colunas(ler, prefixo: str = "") -> dict[str, Any]:
    """Junta as colunas de uma criatura num dicionario que `_monstros_de_dict` lê.

    `ler` é como a ferramenta busca uma coluna pelo nome; `prefixo` é o que vem
    antes dela na linha da sala ('monstro_'). Coluna que a planilha não tem
    devolve None e simplesmente não entra.
    """
    def campo(nome: str):
        valor = ler(f"{prefixo}{nome}")
        return valor.strip() if isinstance(valor, str) else valor

    bruta: dict[str, Any] = {
        "nome": campo("nome") or "",
        "quantidade": campo("quantidade"),
        "ca": campo("ca"),
        "ataque": campo("ataque"),
        "dano": campo("dano") or "",
        "hp": campo("hp"),
    }
    if campo("ataques") is not None:
        bruta["ataques"] = campo("ataques")
    if campo("saves"):
        bruta["saves"] = campo("saves")
    if campo("saves_vantagem"):
        bruta["saves_vantagem"] = campo("saves_vantagem")
    if campo("habilidade"):
        bruta["habilidade"] = {
            "nome": campo("habilidade"),
            "texto": campo("habilidade_texto") or "",
            "save": campo("habilidade_save") or "",
            "cd": campo("habilidade_cd"),
            "dano": campo("habilidade_dano") or "",
            "alvos": campo("habilidade_alvos"),
            "atordoa": campo("habilidade_atordoa"),
            "cada": campo("habilidade_cada"),
            "recarga": campo("habilidade_recarga"),
            "save_repete": campo("habilidade_save_repete"),
            "metade": campo("habilidade_metade"),
        }
    return bruta


def _atributos(valor: Any, onde: str, campo: str, problemas: list[str]) -> list[str]:
    """Lê 'FOR, CON' (ou uma lista) e devolve os atributos válidos."""
    if valor is None or valor == "":
        return []
    bruto = valor if isinstance(valor, (list, tuple)) else str(valor).split(",")
    saida = []
    for pedaco in bruto:
        nome = str(pedaco).strip().upper()[:3]
        if not nome:
            continue
        if nome not in ATRIBUTOS:
            problemas.append(
                f"{onde}: '{pedaco}' em {campo} não é atributo. "
                f"Use um de: {', '.join(ATRIBUTOS)}."
            )
            continue
        if nome not in saida:
            saida.append(nome)
    return saida


def _saves_do_monstro(valor: Any, onde: str, problemas: list[str]) -> dict[str, int]:
    """Lê os saves da criatura: 'FOR +5, CON +5' ou {'FOR': 5, 'CON': 5}."""
    if valor is None or valor == "":
        return {}
    if isinstance(valor, dict):
        itens = list(valor.items())
    else:
        itens = []
        for pedaco in str(valor).split(","):
            pedaco = pedaco.strip()
            if not pedaco:
                continue
            partes = pedaco.replace("+", " +").split()
            if len(partes) < 2:
                problemas.append(
                    f"{onde}: '{pedaco}' fora do formato de save (ex.: 'CON +5')."
                )
                continue
            itens.append((partes[0], partes[-1]))
    saves = {}
    for atributo, modificador in itens:
        nome = str(atributo).strip().upper()[:3]
        if nome not in ATRIBUTOS:
            problemas.append(
                f"{onde}: '{atributo}' não é atributo. Use um de: {', '.join(ATRIBUTOS)}."
            )
            continue
        numero = _inteiro(modificador)
        if numero is None:
            problemas.append(f"{onde}: o save de {nome} ('{modificador}') não é um número.")
            continue
        saves[nome] = numero
    return saves


def _habilidade_do_monstro(
    bruto: Any, onde: str, problemas: list[str]
) -> Optional[HabilidadeDoMonstro]:
    """A ação especial da criatura. Sem nome, a criatura simplesmente não tem uma."""
    if not bruto:
        return None
    if not isinstance(bruto, dict):
        problemas.append(f"{onde}: a habilidade da criatura precisa ser um objeto.")
        return None
    nome = str(bruto.get("nome") or "").strip()
    if not nome:
        return None

    onde = f"{onde} (habilidade '{nome}')"
    # Habilidade de ataque não pede atributo nem CD: a criatura rola contra a CA.
    e_ataque = str(bruto.get("save") or "").strip().upper() == ATAQUE
    if e_ataque:
        save, cd = [ATAQUE], 0
    else:
        save = _atributos(bruto.get("save"), onde, "save", problemas)
        cd = _inteiro(bruto.get("cd"))
        if len(save) != 1:
            problemas.append(f"{onde}: diga um atributo de resistência (ex.: CON).")
        if cd is None or cd <= 0:
            problemas.append(f"{onde}: falta a CD do teste de resistência.")

    dano = str(bruto.get("dano") or "").strip() or None
    if dano and not EXPR_DANO.match(dano):
        problemas.append(f"{onde}: dano '{dano}' fora do formato esperado (ex.: 3d6).")
        dano = None

    alvos = _inteiro(bruto.get("alvos"))
    alvos = 1 if alvos is None else alvos
    atordoa = _inteiro(bruto.get("atordoa")) or 0
    debuff = _debuffs_do_monstro(bruto.get("debuff"), onde, problemas)
    cada = _inteiro(bruto.get("cada"))
    cada = 2 if cada is None else cada
    recarga = _inteiro(bruto.get("recarga"))
    repete = _marcado(bruto.get("save_repete"))
    metade = _marcado(bruto.get("metade"))
    if recarga is not None and not 2 <= recarga <= 6:
        problemas.append(
            f"{onde}: a recarga e a menor face do d6 que recarrega (de 2 a 6);"
            f" 'Recharge 5-6' e 5."
        )
        recarga = None
    if not 1 <= alvos <= MAX_ALVOS:
        problemas.append(f"{onde}: a habilidade precisa mirar de 1 a {MAX_ALVOS} alvos.")
    if cada < 1:
        problemas.append(f"{onde}: 'cada' é de quantas em quantas rodadas (1 ou mais).")
    if not dano and not atordoa and not debuff:
        problemas.append(
            f"{onde}: a habilidade não faz nada — falta dano, atordoamento ou debuff."
        )
    if e_ataque and not dano:
        problemas.append(f"{onde}: habilidade de ataque precisa de dano.")

    if len(save) != 1 or cd is None or (cd <= 0 and not e_ataque):
        return None
    return HabilidadeDoMonstro(
        nome=nome,
        save=save[0],
        cd=cd,
        texto=str(bruto.get("texto") or "").strip(),
        dano=dano,
        alvos=max(1, min(alvos, MAX_ALVOS)),
        atordoa=max(0, atordoa),
        debuff=debuff,
        cada=max(1, cada),
        recarga=recarga,
        save_repete=repete,
        metade=metade,
    )


def _debuffs_do_monstro(bruto: Any, onde: str, problemas: list[str]) -> list[str]:
    """As condições que a habilidade deixa em quem falha, pelos ids do catálogo.

    Só debuff: a criatura não abençoa ninguém. Condição que não existe no
    catálogo é erro, não silêncio — errar o nome de um debuff some com ele.
    """
    if not bruto:
        return []
    nomes = bruto if isinstance(bruto, (list, tuple)) else [bruto]
    achados: list[str] = []
    for item in nomes:
        chave = str(item).strip()
        if not chave:
            continue
        condicao = condicoes.POR_ID.get(chave) or condicoes.POR_NOME.get(chave)
        if condicao is None:
            problemas.append(f"{onde}: '{chave}' não é uma condição conhecida.")
            continue
        if not condicao.ruim:
            problemas.append(f"{onde}: '{condicao.nome}' é um buff — criatura não dá buff.")
            continue
        if condicao.id not in achados:
            achados.append(condicao.id)
    return achados


def _marcado(valor: Any) -> bool:
    """Uma coluna de 'x': marcada com x, sim, 1 ou verdadeiro."""
    if isinstance(valor, bool):
        return valor
    return str(valor).strip().lower() in ("1", "sim", "true", "x", "v") if valor else False


def _golpes_do_monstro(bruto: Any, onde: str, problemas: list[str]) -> list[GolpeDoMonstro]:
    """A sequencia de golpes da criatura, cada um com acerto e dano proprios."""
    if not bruto:
        return []
    if not isinstance(bruto, list):
        problemas.append(f"{onde}: 'golpes' precisa ser uma lista.")
        return []
    golpes = []
    for posicao, item in enumerate(bruto, start=1):
        if not isinstance(item, dict):
            problemas.append(f"{onde}: o golpe {posicao} precisa ser um objeto.")
            continue
        nome = str(item.get("nome") or "").strip() or f"Golpe {posicao}"
        ataque = _inteiro(item.get("ataque"))
        dano = str(item.get("dano") or "").strip()
        if ataque is None:
            problemas.append(f"{onde}: o golpe '{nome}' não tem 'ataque'.")
            continue
        if not EXPR_DANO.match(dano):
            problemas.append(f"{onde}: dano '{dano}' do golpe '{nome}' fora do formato.")
            continue
        efeito = None
        if item.get("efeito"):
            # O teste do golpe e uma habilidade sem ritmo: sai quando o golpe acerta.
            efeito = _habilidade_do_monstro(
                {"nome": nome, **item["efeito"]}, f"{onde} (golpe '{nome}')", problemas
            )
        golpes.append(GolpeDoMonstro(nome, ataque, dano, efeito))
    return golpes


def _monstros_de_dict(bruto: dict[str, Any], onde: str, problemas: list[str]) -> list[Monstro]:
    """Uma entrada de criatura vira N monstros, conforme a quantidade.

    Com quantidade > 1 cada cópia ganha um número no nome ('Lobo 1', 'Lobo 2'),
    para o grupo saber em qual está batendo.
    """
    nome = str(bruto.get("nome") or "").strip()
    if nome and all(bruto.get(c) in (None, "") for c in ("ca", "ataque", "hp", "dano")):
        # So o nome: a criatura vem do bestiario, com os numeros do livro.
        from .bestiario import buscar

        do_livro = buscar(nome)
        if do_livro is None:
            problemas.append(
                f"{onde}: '{nome}' não está no bestiário, e a linha não traz os números "
                f"da criatura (ca, ataque, dano, hp)."
            )
            return []
        bruto = {**do_livro, "quantidade": bruto.get("quantidade")}
        nome = do_livro["nome"]
    ca, ataque, hp = (
        _inteiro(bruto.get("ca")),
        _inteiro(bruto.get("ataque")),
        _inteiro(bruto.get("hp")),
    )
    dano = str(bruto.get("dano") or "").strip()
    quantidade = _inteiro(bruto.get("quantidade"))
    if quantidade is None:
        quantidade = 1
    ataques = _inteiro(bruto.get("ataques"))
    ataques = 1 if ataques is None else ataques
    saves = _saves_do_monstro(bruto.get("saves"), f"{onde}: criatura '{nome or '?'}'", problemas)
    vantagem = _atributos(
        bruto.get("saves_vantagem"),
        f"{onde}: criatura '{nome or '?'}'",
        "saves_vantagem",
        problemas,
    )
    habilidade = _habilidade_do_monstro(
        bruto.get("habilidade"), f"{onde}: criatura '{nome or '?'}'", problemas
    )
    golpes = _golpes_do_monstro(
        bruto.get("golpes"), f"{onde}: criatura '{nome or '?'}'", problemas
    )
    if golpes:
        # A lista manda: o golpe de 'ataque'/'dano' vira o primeiro dela.
        ataque, dano, ataques = golpes[0].ataque, golpes[0].dano, len(golpes)
    regeneracao = _inteiro(bruto.get("regeneracao")) or 0
    if not 1 <= ataques <= MAX_ATAQUES_DO_MONSTRO:
        problemas.append(
            f"{onde}: '{nome or '?'}' precisa ter de 1 a "
            f"{MAX_ATAQUES_DO_MONSTRO} ataques por rodada."
        )
        return []

    if not nome:
        problemas.append(f"{onde}: a criatura precisa de um nome.")
    for rotulo, valor in (("ca", ca), ("ataque", ataque), ("hp", hp)):
        if valor is None:
            problemas.append(f"{onde}: criatura '{nome or '?'}' sem '{rotulo}'.")
    if hp is not None and hp <= 0:
        problemas.append(f"{onde}: o HP de '{nome or '?'}' precisa ser maior que zero.")
    if not EXPR_DANO.match(dano):
        problemas.append(f"{onde}: dano '{dano}' fora do formato esperado (ex.: 2d6+3).")
    if not 1 <= quantidade <= MAX_INIMIGOS:
        problemas.append(
            f"{onde}: quantidade de '{nome or '?'}' precisa ser de 1 a {MAX_INIMIGOS}."
        )
        return []
    if not nome or None in (ca, ataque, hp) or not EXPR_DANO.match(dano):
        return []

    def criatura(como_se_chama: str) -> Monstro:
        return Monstro(
            como_se_chama, ca, ataque, dano, hp,
            ataques=ataques,
            saves=dict(saves),
            saves_vantagem=list(vantagem),
            habilidade=habilidade,
            golpes=list(golpes),
            matilha=_marcado(bruto.get("matilha")),
            regeneracao=max(0, regeneracao),
        )

    if quantidade == 1:
        return [criatura(nome)]
    return [criatura(f"{nome} {n}") for n in range(1, quantidade + 1)]


def monstros_de_criatura(
    bruto: dict[str, Any], onde: str = "criatura"
) -> list[Monstro]:
    """As criaturas de uma entrada só, para quem monta sala fora da planilha.

    É o caminho do bestiário, igual ao do importador: só o nome preenchido já
    traz os números do livro. Devolve lista vazia se a entrada não fechar, em
    vez de levantar — quem chama decide o que fazer sem a criatura.
    """
    problemas: list[str] = []
    monstros = _monstros_de_dict(bruto, onde, problemas)
    return [] if problemas else monstros


def _conferir_tamanho(
    texto: str, limite: int, rotulo: str, onde: str, problemas: list[str]
) -> None:
    """Barra o texto que o Discord recusaria. Ver os LIMITE_* lá em cima."""
    if len(texto) > limite:
        problemas.append(
            f"{onde}: {rotulo} tem {len(texto)} caracteres e o Discord recusa "
            f"acima de {limite}. A mensagem inteira falharia na hora de mostrar "
            f"isto aos jogadores."
        )


def _por_tier_de_dict(
    bruto: Any, onde: str, campo: str, problemas: list[str]
) -> dict[int, list[Monstro]]:
    """`{"2": [...], "4": [...]}` virado em criaturas, conferindo o tier.

    Um só para os dois eixos: `monstros_por_tier` e cada variante de
    `monstros_por_tema` têm a mesma forma, e duas cópias desta leitura
    acabariam divergindo em qual tier é válido ou em quantas criaturas cabem.
    """
    saida: dict[int, list[Monstro]] = {}
    if not isinstance(bruto, dict):
        if bruto:
            problemas.append(
                f"{onde}: {campo} precisa ser um objeto com o tier na chave, "
                f'como {{"2": [...]}}.'
            )
        return saida
    for chave, lista in bruto.items():
        numero = _inteiro(chave)
        if numero is None or not 1 <= numero <= TIER_MAXIMO:
            problemas.append(
                f"{onde}: '{chave}' nao e um tier de 1 a {TIER_MAXIMO} em {campo}."
            )
            continue
        do_tier: list[Monstro] = []
        for item in lista or []:
            do_tier.extend(
                _monstros_de_dict(item, f"{onde}: tier {numero}", problemas)
            )
        if len(do_tier) > MAX_INIMIGOS:
            problemas.append(
                f"{onde}: tier {numero} tem {len(do_tier)} criaturas na mesma "
                f"sala; o maximo e {MAX_INIMIGOS}."
            )
            do_tier = do_tier[:MAX_INIMIGOS]
        if do_tier:
            saida[numero] = do_tier
    return saida


def _temas_de_dict(bruto: Any, onde: str, problemas: list[str]) -> list[str]:
    """A lista de temas, conferida contra TEMAS e sem repetição.

    Aceita lista (`["arcano", "agua"]`) e também texto separado por vírgula
    (`"arcano, agua"`), porque é o que sai da planilha e é o que quem escreve
    JSON à mão acaba digitando.

    Tema desconhecido é PROBLEMA e não aviso: aceitar em silêncio é o jeito de
    a sala sumir do sorteio sem ninguém notar.
    """
    if bruto is None or bruto == "":
        return []
    if isinstance(bruto, str):
        brutos: list[Any] = [p for p in bruto.split(",") if p.strip()]
    elif isinstance(bruto, (list, tuple)):
        brutos = list(bruto)
    else:
        problemas.append(
            f"{onde}: 'temas' precisa ser uma lista ou texto separado por vírgula."
        )
        return []

    temas: list[str] = []
    for item in brutos:
        canonico = _INDICE_TEMAS.get(chave_comparacao(str(item)))
        if not canonico:
            problemas.append(
                f"{onde}: tema '{str(item).strip()}' não existe. "
                f"Use um de: {', '.join(TEMAS)}."
            )
        elif canonico not in temas:
            temas.append(canonico)
    return temas


def _ids_de_dict(bruto: Any, campo: str, onde: str, problemas: list[str]) -> list[str]:
    """Uma lista de sala_id, aceitando lista ou texto separado por vírgula."""
    if bruto is None or bruto == "":
        return []
    if isinstance(bruto, str):
        brutos: list[Any] = bruto.replace(";", ",").split(",")
    elif isinstance(bruto, (list, tuple)):
        brutos = list(bruto)
    else:
        problemas.append(
            f"{onde}: '{campo}' precisa ser uma lista de sala_id ou texto "
            f"separado por vírgula."
        )
        return []
    ids: list[str] = []
    for item in brutos:
        sala_id = str(item).strip()
        if sala_id and sala_id not in ids:
            ids.append(sala_id)
    return ids


def _filtro_de_dict(bruto: Any, problemas: list[str]) -> FiltroDeSalas:
    """O campo `salas` da incursão: quais salas do banco ela sorteia."""
    if bruto is None or bruto == "":
        return FiltroDeSalas()
    if not isinstance(bruto, dict):
        problemas.append(
            "'filtro' precisa ser um objeto com 'temas', 'incluir' e/ou "
            "'excluir'. Para usar o banco inteiro, não escreva o campo."
        )
        return FiltroDeSalas()

    onde = "o filtro de salas"
    conhecidos = {"temas", "incluir", "excluir"}
    for chave in bruto:
        if chave not in conhecidos:
            # Campo desconhecido e erro de digitacao, e erro de digitacao aqui
            # muda silenciosamente o caminho da dungeon inteira.
            problemas.append(
                f"{onde}: '{chave}' não é um campo do filtro. "
                f"Use {', '.join(sorted(conhecidos))}."
            )
    filtro = FiltroDeSalas(
        temas=_temas_de_dict(bruto.get("temas"), onde, problemas),
        incluir=_ids_de_dict(bruto.get("incluir"), "incluir", onde, problemas),
        excluir=_ids_de_dict(bruto.get("excluir"), "excluir", onde, problemas),
    )
    if filtro.incluir and filtro.temas:
        problemas.append(
            f"{onde}: 'incluir' e 'temas' juntos. Quando 'incluir' existe, ele "
            f"É o pool e o tema não vale — escolha um dos dois."
        )
    return filtro


def conferir_filtro(
    incursao: "Incursao", banco: BancoDeSalas
) -> tuple[list[str], list[str]]:
    """O filtro desta incursão contra o banco dela: problemas e avisos.

    Esta é a única conferência CRUZADA do bot. `de_dict` valida a incursão e
    `banco_de_dict` valida o banco, e nenhum dos dois vê o outro — mas "o
    filtro desta dungeon deixa sala suficiente?" só tem resposta com os dois
    na mão.

    Dois níveis, porque os dois casos são diferentes de verdade:

    - abaixo das salas que o tamanho atravessa é PROBLEMA: a run não tem como
      chegar ao objetivo, e o sorteio nunca repete sala, então ela trava numa
      parada do meio — na frente dos jogadores;
    - entre isso e ter três portas em toda parada é AVISO: a run termina, mas
      as últimas paradas oferecem menos escolha. Dungeon apertada de propósito
      é decisão de quem escreve.
    """
    problemas: list[str] = []
    avisos: list[str] = []
    sorteaveis = salas_sorteaveis(banco)
    por_id = {s.id: s for s in sorteaveis}
    filtro = incursao.filtro

    desconhecidas = [i for i in filtro.incluir if i not in por_id]
    if desconhecidas:
        problemas.append(
            f"'incluir' cita sala que não existe no banco de {banco.organizacao}: "
            f"{', '.join(desconhecidas)}. Como 'incluir' É o pool, cada id "
            f"errado é uma sala a menos no caminho."
        )
    fantasmas = [i for i in filtro.excluir if i not in por_id]
    if fantasmas:
        avisos.append(
            f"'excluir' cita sala que não existe no banco: {', '.join(fantasmas)}. "
            f"Não quebra nada, mas provavelmente é engano — a sala que você "
            f"queria tirar continua no sorteio."
        )
    if filtro.temas:
        fora_do_tema = [
            i for i in filtro.incluir
            if i in por_id and not por_id[i].serve_ao_tema(filtro.temas)
        ]
        if fora_do_tema:
            avisos.append(
                f"'incluir' traz sala fora dos temas pedidos: "
                f"{', '.join(fora_do_tema)}. Vale assim mesmo — 'incluir' manda."
            )

    pool = filtro.aplicar(sorteaveis)
    if filtro.temas:
        # Sala sem tema escrito entra em QUALQUER filtro. Enquanto o banco nao
        # estiver etiquetado, o filtro "funciona" e nao tira nada — o que e
        # pior do que falhar, porque parece que funcionou. O aviso conta
        # quantas entraram por omissao, e so se cala quando nenhuma entrou
        # assim.
        sem_tema = [s for s in pool if not s.temas]
        if sem_tema:
            avisos.append(
                f"{len(sem_tema)} das {len(pool)} sala(s) do pool entram por NÃO "
                f"TER tema escrito, e não por combinarem com o pedido "
                f"({', '.join(filtro.temas)}): sala sem tema entra em qualquer "
                f"filtro. Enquanto o banco de {banco.organizacao} não estiver "
                f"etiquetado, este filtro tira menos do que parece."
            )
    passos = incursao.passos
    folga = passos + OPCOES_POR_PASSO - 1
    conta = (
        f"o filtro deixa {len(pool)} sala(s) do banco de {banco.organizacao} "
        f"({len(sorteaveis)} sorteáveis). Uma {incursao.tamanho} atravessa {passos}"
    )
    if len(pool) < passos:
        problemas.append(
            f"{conta}: faltam {passos - len(pool)} para a run poder terminar, e "
            f"{folga - len(pool)} para ter {OPCOES_POR_PASSO} portas em toda parada."
            + (f" Salas que entram: {', '.join(s.id for s in pool)}." if pool else "")
        )
    elif len(pool) < folga:
        avisos.append(
            f"{conta}: dá para terminar, mas faltam {folga - len(pool)} para "
            f"oferecer {OPCOES_POR_PASSO} portas em toda parada — as últimas "
            f"saem com menos escolha."
        )
    return problemas, avisos


def _sala_de_dict(dados: dict[str, Any], onde: str, problemas: list[str]) -> Optional[Sala]:
    sala_id = str(dados.get("id") or "").strip()
    if not sala_id:
        problemas.append(f"{onde}: sala sem 'id'.")
        return None

    onde = f"{onde} (sala {sala_id})"
    nome = str(dados.get("nome") or "").strip()
    if not nome:
        problemas.append(f"{onde}: falta o nome.")
    _conferir_tamanho(nome, LIMITE_TITULO, "o nome", onde, problemas)

    tipo = _INDICE_TIPOS.get(chave_comparacao(str(dados.get("tipo") or "")))
    if not tipo:
        problemas.append(
            f"{onde}: tipo '{dados.get('tipo')}' inválido. Use um de: {', '.join(TIPOS_SALA)}."
        )
        return None

    descricao = str(dados.get("descricao") or "").strip()
    if not descricao:
        problemas.append(f"{onde}: falta a descrição mostrada aos jogadores.")
    _conferir_tamanho(descricao, LIMITE_DESCRICAO, "a descrição", onde, problemas)

    temas = _temas_de_dict(dados.get("temas"), onde, problemas)

    dificuldade = None
    cd = _inteiro(dados.get("cd"))
    alvo = _inteiro(dados.get("alvo_progresso"))
    pericias: list[str] = []

    bruto_dif = str(dados.get("dificuldade") or "").strip()
    if bruto_dif:
        dificuldade = _INDICE_DIFS.get(chave_comparacao(bruto_dif))
        if not dificuldade:
            problemas.append(
                f"{onde}: dificuldade '{bruto_dif}' inválida. Use {', '.join(DIFICULDADES)}."
            )

    for nome_pericia in dados.get("pericias") or []:
        canonico = normalizar_pericia(str(nome_pericia))
        if canonico:
            if canonico not in pericias:
                pericias.append(canonico)
        else:
            problemas.append(f"{onde}: perícia '{nome_pericia}' não existe.")

    if tipo in TIPOS_COM_TESTE:
        if not dificuldade:
            problemas.append(f"{onde}: sala de {tipo} precisa de uma dificuldade.")
        elif cd is None:
            cd = CD_DA_DIFICULDADE[dificuldade]
        if alvo is None:
            alvo = ALVO_PADRAO
        elif alvo <= 0:
            problemas.append(f"{onde}: sala de {tipo} precisa de um alvo_progresso maior que zero.")
        if not pericias:
            problemas.append(f"{onde}: sala de {tipo} precisa de pelo menos uma perícia.")

    pontos_sala = _inteiro(dados.get("pontos_organizacao")) or 0
    buff = _condicao_da_sala(dados, "buff", tipo, "Evento", condicoes.BUFFS, onde, problemas)
    debuff = _condicao_da_sala(
        dados, "debuff", tipo, "Armadilha", condicoes.DEBUFFS_DE_ARMADILHA, onde, problemas
    )
    if pontos_sala < 0:
        problemas.append(f"{onde}: pontos_organizacao não pode ser negativo.")
        pontos_sala = 0

    # 'monstro' (singular) e o formato antigo: uma criatura so por sala.
    brutos = dados.get("monstros") or []
    if not brutos and dados.get("monstro"):
        brutos = [dados["monstro"]]
    monstros: list[Monstro] = []
    for bruto in brutos:
        monstros.extend(_monstros_de_dict(bruto, onde, problemas))

    # As criaturas por tier do grupo. A mesma sala serve incursoes de tiers
    # diferentes, e o que muda entre eles e QUEM mora nela — nao o tamanho
    # da mesma criatura.
    por_tier = _por_tier_de_dict(
        dados.get("monstros_por_tier"), onde, "monstros_por_tier", problemas
    )

    por_tema: dict[str, dict[int, list[Monstro]]] = {}
    for chave, bruto_tema in (dados.get("monstros_por_tema") or {}).items():
        tema = _INDICE_TEMAS.get(chave_comparacao(str(chave)))
        if not tema:
            problemas.append(
                f"{onde}: '{chave}' não é um tema em monstros_por_tema. "
                f"Use um de: {', '.join(TEMAS)}."
            )
            continue
        if tema not in temas:
            # Variante de um tema que a sala nao carrega nunca seria escolhida:
            # so entra em jogo o tema que a sala TEM e a incursao PEDIU. Sem
            # este erro, o combate escrito morreria calado no arquivo.
            problemas.append(
                f"{onde}: monstros_por_tema tem '{tema}', mas a sala não "
                f"carrega esse tema em 'temas' "
                f"({', '.join(temas) if temas else 'nenhum'}). Essa variante "
                f"nunca seria usada."
            )
            continue
        do_tema = _por_tier_de_dict(
            bruto_tema, f"{onde}: tema {tema}", "monstros_por_tema", problemas
        )
        if do_tema:
            por_tema[tema] = do_tema

    if tipo == "Combate":
        if not brutos and not por_tier:
            problemas.append(
                f"{onde}: sala de Combate precisa de pelo menos uma criatura, "
                f"em 'monstros' ou em 'monstros_por_tier'."
            )
        elif len(monstros) > MAX_INIMIGOS:
            problemas.append(
                f"{onde}: {len(monstros)} criaturas na mesma sala; o máximo é {MAX_INIMIGOS}."
            )
            monstros = monstros[:MAX_INIMIGOS]
    elif brutos or por_tier or por_tema:
        problemas.append(f"{onde}: só salas de Combate têm criatura.")

    return Sala(
        id=sala_id,
        nome=nome,
        tipo=tipo,
        descricao=descricao,
        dificuldade=dificuldade,
        cd=cd,
        alvo_progresso=alvo,
        pericias=pericias,
        temas=temas,
        imagem=(str(dados.get("imagem")).strip() or None) if dados.get("imagem") else None,
        monstros=monstros,
        monstros_por_tier=por_tier,
        monstros_por_tema=por_tema,
        recompensa=(str(dados.get("recompensa")).strip() or None) if dados.get("recompensa") else None,
        pontos_organizacao=pontos_sala,
        buff=buff,
        debuff=debuff,
    )


def _condicao_da_sala(
    dados: dict[str, Any],
    campo: str,
    tipo: str,
    tipo_certo: str,
    validos: Sequence[str],
    onde: str,
    problemas: list[str],
) -> Optional[str]:
    """O `buff` do Evento ou o `debuff` da Armadilha. Vazio é sorteio."""
    bruto = str(dados.get(campo) or "").strip()
    if not bruto or chave_comparacao(bruto) in ("aleatorio", "sorteio"):
        return None
    if tipo != tipo_certo:
        problemas.append(f"{onde}: só sala de {tipo_certo} tem '{campo}'.")
        return None
    achado = next(
        (c for c in validos
         if chave_comparacao(c) == chave_comparacao(bruto)
         or chave_comparacao(condicoes.POR_ID[c].nome) == chave_comparacao(bruto)),
        None,
    )
    if not achado:
        problemas.append(
            f"{onde}: {campo} '{bruto}' inválido. Use um de: {', '.join(validos)}, ou deixe vazio para sortear."
        )
    return achado


def sala_de_dict(dados: dict[str, Any]) -> Sala:
    """Valida e converte UMA sala, fora de um banco. Levanta ErroDeValidacao.

    O banco tem regras que são dele e não da sala — o mínimo de salas para o
    sorteio montar um passo, o id único, a sala de Descanso. Quem está
    escrevendo uma sala sozinha, no estúdio, precisa das regras DELA: cobrar
    as do banco ali seria reprovar uma sala correta por causa das vizinhas que
    ainda não existem.
    """
    problemas: list[str] = []
    sala = _sala_de_dict(dados, "a sala", problemas)
    if problemas or sala is None:
        raise ErroDeValidacao(problemas or ["a sala não pôde ser lida."])
    return sala


def banco_de_dict(dados: dict[str, Any]) -> BancoDeSalas:
    """Valida e converte o banco de salas de uma Organização."""
    problemas: list[str] = []

    organizacao = _INDICE_ORGS.get(chave_comparacao(str(dados.get("organizacao") or "")))
    if not organizacao:
        problemas.append(
            f"organizacao '{dados.get('organizacao')}' inválida. "
            f"Use uma de: {', '.join(ORGANIZACOES)}."
        )

    brutas = dados.get("salas") or []
    salas = [s for s in (_sala_de_dict(b, "banco", problemas) for b in brutas) if s]

    if len(salas) < OPCOES_POR_PASSO:
        problemas.append(
            f"O banco precisa de pelo menos {OPCOES_POR_PASSO} salas para o sorteio "
            f"montar um passo (tem {len(salas)})."
        )

    vistos: dict[str, int] = {}
    for sala in salas:
        vistos[sala.id] = vistos.get(sala.id, 0) + 1
    for sala_id, quantas in vistos.items():
        if quantas > 1:
            problemas.append(f"sala_id '{sala_id}' aparece {quantas} vezes no banco.")

    if problemas:
        raise ErroDeValidacao(problemas)
    return BancoDeSalas(organizacao=organizacao, salas=salas)


def de_dict(dados: dict[str, Any]) -> Incursao:
    """Valida e converte o dicionário cru numa Incursao. Levanta ErroDeValidacao."""
    problemas: list[str] = []

    incursao_id = str(dados.get("id") or "").strip()
    if not incursao_id:
        problemas.append("A incursão precisa de um 'id'.")
    elif not re.fullmatch(r"[a-z0-9_]+", incursao_id):
        problemas.append(
            f"id '{incursao_id}': use só letras minúsculas, números e '_' (vira nome de arquivo)."
        )

    nome = str(dados.get("nome") or "").strip()
    if not nome:
        problemas.append("A incursão precisa de um nome.")
    _conferir_tamanho(nome, LIMITE_TITULO, "o nome", "a incursão", problemas)

    organizacao = _INDICE_ORGS.get(chave_comparacao(str(dados.get("organizacao") or "")))
    if not organizacao:
        problemas.append(
            f"organizacao '{dados.get('organizacao')}' inválida. "
            f"Use uma de: {', '.join(ORGANIZACOES)}."
        )

    # 'descricao' era o nome antigo da lore de abertura.
    lore_inicial = str(dados.get("lore_inicial") or dados.get("descricao") or "").strip()
    if not lore_inicial:
        problemas.append("Falta a lore de abertura (lore_inicial).")
    _conferir_tamanho(
        lore_inicial, LIMITE_DESCRICAO, "a lore de abertura", "a incursão", problemas
    )

    lore_final = str(dados.get("lore_final") or "").strip() or None
    _conferir_tamanho(
        lore_final or "", LIMITE_DESCRICAO, "a lore de fecho", "a incursão", problemas
    )

    tamanho = _INDICE_TAMANHOS.get(chave_comparacao(str(dados.get("tamanho") or "Média")))
    if not tamanho:
        problemas.append(
            f"tamanho '{dados.get('tamanho')}' inválido. Use "
            + ", ".join(f"{t} ({n} salas)" for t, n in TAMANHOS.items())
            + "."
        )
        tamanho = "Média"

    tier_incursao = _inteiro(dados.get("tier"))
    if tier_incursao is None:
        tier_incursao = TIER_MAXIMO  # sem tier declarado, ninguém fica de fora
    elif not 1 <= tier_incursao <= TIER_MAXIMO:
        problemas.append(
            f"tier '{dados.get('tier')}' inválido: use de 1 a {TIER_MAXIMO} "
            "(um tier a cada 2 níveis: o tier N aceita até o nível 2N)."
        )
        tier_incursao = TIER_MAXIMO

    recompensa = _inteiro(dados.get("recompensa_mes"))
    if recompensa is None or recompensa < 0:
        problemas.append("recompensa_mes precisa ser um número de MEs (ex.: 10).")
        recompensa = 10

    pontos_conclusao = _inteiro(dados.get("pontos_conclusao"))
    if pontos_conclusao is None:
        pontos_conclusao = 10
    elif pontos_conclusao < 0:
        problemas.append("pontos_conclusao não pode ser negativo.")
        pontos_conclusao = 10

    objetivo = None
    if not dados.get("objetivo"):
        problemas.append("Falta a sala de Objetivo.")
    else:
        objetivo = _sala_de_dict(dados["objetivo"], "objetivo", problemas)
        if objetivo and objetivo.tipo != "Combate":
            problemas.append(
                f"objetivo: o desafio final é sempre Combate (veio como '{objetivo.tipo}')."
            )

    # Antes do `raise`, e não dentro da chamada do construtor: lá embaixo os
    # problemas que ele encontrasse chegariam tarde demais para serem
    # levantados, e um filtro inválido passaria calado.
    filtro = _filtro_de_dict(dados.get("filtro"), problemas)

    if problemas:
        raise ErroDeValidacao(problemas)

    return Incursao(
        id=incursao_id,
        nome=nome,
        organizacao=organizacao,
        lore_inicial=lore_inicial,
        lore_final=lore_final,
        filtro=filtro,
        tamanho=tamanho,
        tier=tier_incursao,
        objetivo=objetivo,
        imagem_capa=(str(dados.get("imagem_capa")).strip() or None)
        if dados.get("imagem_capa")
        else None,
        imagem_epilogo=str(dados.get("imagem_epilogo") or "").strip() or None,
        recompensa_mes=recompensa,
        pontos_conclusao=pontos_conclusao,
    )


def carregar(caminho: Path) -> Incursao:
    return de_dict(json.loads(Path(caminho).read_text(encoding="utf-8")))


def carregar_banco(caminho: Path) -> BancoDeSalas:
    return banco_de_dict(json.loads(Path(caminho).read_text(encoding="utf-8")))


def carregar_todas(pasta: Path) -> dict[str, Incursao]:
    """Carrega toda incursão válida da pasta. Uma inválida derruba o carregamento."""
    incursoes = {}
    for arquivo in sorted(Path(pasta).glob("*.json")):
        incursao = carregar(arquivo)
        incursoes[incursao.id] = incursao
    return incursoes


def carregar_bancos(pasta: Path) -> dict[str, BancoDeSalas]:
    """Carrega os bancos de salas, indexados pelo nome da Organização."""
    bancos = {}
    for arquivo in sorted(Path(pasta).glob("*.json")):
        banco = carregar_banco(arquivo)
        bancos[banco.organizacao] = banco
    return bancos


def _um_por_um(pasta: Path, carregar_um) -> tuple[list[Any], list[str]]:
    """Carrega arquivo por arquivo, guardando o problema de cada um que falhar.

    O arquivo que não fecha não interrompe os outros: ele entra na lista de
    problemas com o nome dele na frente, e o laço segue.
    """
    bons: list[Any] = []
    problemas: list[str] = []
    for arquivo in sorted(Path(pasta).glob("*.json")):
        try:
            bons.append(carregar_um(arquivo))
        except ErroDeValidacao as erro:
            # `.problemas`, e não `args[0]`: args[0] é o resumo ("2 problema(s)
            # encontrado(s)"), e iterar uma string devolve letra por letra.
            problemas.extend(f"{arquivo.name}: {d}" for d in erro.problemas)
        except json.JSONDecodeError as erro:
            problemas.append(
                f"{arquivo.name}: JSON inválido na linha {erro.lineno}, "
                f"coluna {erro.colno}: {erro.msg}"
            )
        except OSError as erro:
            problemas.append(f"{arquivo.name}: não deu para ler o arquivo: {erro}")
    return bons, problemas


def carregar_todas_tolerante(pasta: Path) -> tuple[dict[str, Incursao], list[str]]:
    """As incursões que deram, mais a lista do que ficou de fora.

    `carregar_todas` aborta no primeiro arquivo inválido, e quem chamava ela no
    boot subia o bot SEM NENHUMA incursão: a vírgula errada de um colaborador
    tirava o catálogo inteiro do ar, e não só a dungeon dele. Aqui o arquivo
    ruim fica de fora sozinho, e quem chama decide como contar o problema.

    As duas continuam existindo de propósito: ferramenta e teste querem a
    versão que levanta, porque lá um arquivo quebrado é para parar tudo.
    """
    carregadas, problemas = _um_por_um(pasta, carregar)
    return {i.id: i for i in carregadas}, problemas


def carregar_bancos_tolerante(pasta: Path) -> tuple[dict[str, BancoDeSalas], list[str]]:
    """O mesmo para os bancos de salas. Ver `carregar_todas_tolerante`."""
    carregados, problemas = _um_por_um(pasta, carregar_banco)
    return {b.organizacao: b for b in carregados}, problemas
