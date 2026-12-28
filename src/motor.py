"""Resolução de regras da run, sem nenhuma dependência do Discord.

Tudo aqui é função pura sobre dados simples, para que as mecânicas possam mudar
sem tocar na camada de comandos — e para que o playtest possa ser simulado.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Iterable, Optional, Sequence

from . import aleatorio, ameaca
from .incursoes import OPCOES_POR_PASSO, Monstro, Sala
from .rules import PESO_TIER, melhor_pericia, tier

# Uma expressao de dano e uma soma de termos: "3d8+3", "1d6", "3d8+3+2d6".
# Cada termo e NdM ou um numero solto, com sinal opcional.
TERMO_DANO = re.compile(r"([+-]?)(?:(\d*)d(\d+)|(\d+))", re.IGNORECASE)
EXPR_DANO = re.compile(
    r"^[+-]?(?:\d*d\d+|\d+)(?:[+-](?:\d*d\d+|\d+))*$", re.IGNORECASE
)


def _rng(rng: Optional[random.Random]) -> random.Random:
    return aleatorio.gerador(rng)


def rolar_d20(
    rng: Optional[random.Random] = None,
    vantagem: bool = False,
    desvantagem: bool = False,
) -> int:
    """Um d20, com vantagem ou desvantagem. As duas juntas se anulam."""
    gerador = _rng(rng)
    if vantagem and desvantagem:
        return gerador.randint(1, 20)
    if vantagem:
        # Vantagem: rola dois e fica com o melhor.
        return max(gerador.randint(1, 20), gerador.randint(1, 20))
    if desvantagem:
        # Desvantagem: rola dois e fica com o pior. E o Heightened Spell do
        # feiticeiro, do lado do inimigo.
        return min(gerador.randint(1, 20), gerador.randint(1, 20))
    return gerador.randint(1, 20)


def termos_de_dano(expressao: str) -> list[tuple[int, int, int]]:
    """Quebra '3d8+2d6+3' em termos (sinal, quantidade, faces).

    Faces 0 é um número solto: ('+3' vira (1, 3, 0)). Uma criatura que bate de
    corte e de veneno no mesmo golpe cabe numa expressão só.
    """
    limpa = str(expressao).replace(" ", "")
    if not limpa or not EXPR_DANO.match(limpa):
        raise ValueError(f"expressão de dano inválida: {expressao!r}")
    termos = []
    for sinal, quantidade, faces, constante in TERMO_DANO.findall(limpa):
        peso = -1 if sinal == "-" else 1
        if faces:
            termos.append((peso, int(quantidade or 1), int(faces)))
        else:
            termos.append((peso, int(constante), 0))
    return termos


def dobrar_dados(expressao: str) -> str:
    """A mesma expressão com os dados em dobro, para MOSTRAR um crítico.

    O crítico dobra os dados e deixa os números soltos quietos, então quem
    rolou "1d8+4" rolou de fato "2d8+4" — e é isso que o resumo tem de
    dizer. Só para texto: a conta de verdade é a do `rolar_dano`.
    """
    pedacos = []
    for peso, quantidade, faces in termos_de_dano(expressao):
        sinal = "-" if peso < 0 else "+"
        if faces:
            pedacos.append(f"{sinal}{quantidade * 2}d{faces}")
        else:
            pedacos.append(f"{sinal}{quantidade}")
    texto = "".join(pedacos)
    return texto[1:] if texto.startswith("+") else texto


def rolar_dano(
    expressao: str, rng: Optional[random.Random] = None, critico: bool = False
) -> int:
    """Rola uma expressão como '2d6+3' ou '3d8+3+2d6'. Nunca devolve menos que 1.

    Num crítico, os dados são rolados em dobro e os números soltos entram uma
    vez só, como manda a regra de 5e: 2d6+3 vira 4d6+3.
    """
    gerador = _rng(rng)
    total = 0
    for peso, quantidade, faces in termos_de_dano(expressao):
        if faces:
            dados = quantidade * (2 if critico else 1)
            total += peso * sum(gerador.randint(1, faces) for _ in range(dados))
        else:
            total += peso * quantidade
    return max(1, total)


@dataclass
class ResultadoTeste:
    """Uma rolagem de perícia de um personagem contra a CD da sala."""

    user_id: int
    personagem: str
    pericia: str
    d20: int
    modificador: int
    cd: int
    # O que alguém de fora somou depois da rolagem: o Flash of Genius do
    # artífice. Entra no total, então vale para passar e para a margem.
    ajuda: int = 0
    # Quem ajudou, para a linha dizer de quem veio.
    quem_ajudou: str = ""

    @property
    def total(self) -> int:
        return self.d20 + self.modificador + self.ajuda

    @property
    def passou(self) -> bool:
        return self.total >= self.cd

    @property
    def margem(self) -> int:
        """Progresso que este personagem contribui. Nunca negativo."""
        return max(0, self.total - self.cd)


def vale_ajudar(resultado: "ResultadoTeste", bonus: int) -> bool:
    """Se somar `bonus` viraria aquela falha em sucesso.

    O Flash of Genius dispara sozinho, como as outras reações do bot, então
    precisa de um critério para não queimar o uso de graça: só entra quando
    muda o veredito. Sobre quem já passou, e sobre quem falhou por mais do que
    o bônus cobre, não mexe.
    """
    if resultado.passou or bonus <= 0:
        return False
    return resultado.total + bonus >= resultado.cd


def maior_do_dado(expressao: str) -> int:
    """O melhor resultado possível de '1d8' ou '2d6+3'. Zero sem expressão.

    Sem expressão é zero, e não erro: quem pergunta o teto de um dado que não
    existe está perguntando "dá para socorrer?", e a resposta é não.
    """
    if not str(expressao or "").strip():
        return 0
    total = 0
    for sinal, quantas, faces in termos_de_dano(expressao):
        total += sinal * quantas * (faces if faces else 1)
    return total


def pode_virar(falta: int, dado: str) -> bool:
    """Se o dado AINDA PODE cobrir aquela diferença.

    A Inspiração Bárdica é um dado, não um número: quem socorre não sabe se
    vai bastar. O critério é o teto — entra quando o melhor resultado
    cobriria, e aí rola. Às vezes não dá, e o uso se perde: é o que acontece
    na mesa, e é o que torna o dado um dado.
    """
    return 0 < falta <= maior_do_dado(dado)


def testar(
    ficha: dict[str, Any],
    sala: Sala,
    rng: Optional[random.Random] = None,
    saldo: Optional[Any] = None,
    tier: Optional[int] = None,
) -> ResultadoTeste:
    """Rola o teste da sala usando a melhor perícia da ficha entre as listadas.

    `saldo` é o `condicoes.Penalidades` do personagem: Envenenamento, Exaustão,
    as maldições de perícia e a Orientação entram por aqui, na escolha da
    perícia e no modificador.

    `tier` é o da incursão, e sobe a CD no mesmo passo em que o bônus de
    proficiência sobe — sem ele a mesma sala é impossível no tier 1 e fácil no
    tier 5.
    """
    cd = sala.cd_efetiva(tier)
    if not sala.tem_teste or cd is None:
        raise ValueError(f"a sala {sala.id} ({sala.tipo}) não é resolvida por teste de perícia")
    efeitos = ficha.get("efeitos") or {}
    ajuste = {p: saldo.no_teste(p) for p in sala.pericias} if saldo else None
    pericia, modificador = melhor_pericia(
        sala.pericias,
        ficha["numeros"],
        ficha["pericias"],
        ficha.get("bonus_pericias"),
        efeitos,
        ajuste,
    )
    return ResultadoTeste(
        user_id=ficha["user_id"],
        personagem=ficha["nome"],
        pericia=pericia,
        d20=rolar_d20(rng),
        modificador=modificador,
        cd=cd,
    )


def sortear_passo(
    salas: list[Sala],
    visitadas: Iterable[str] = (),
    opcoes: int = OPCOES_POR_PASSO,
    rng: Optional[random.Random] = None,
) -> list[str]:
    """As salas oferecidas num passo, sorteadas do banco da Organização.

    Nenhuma sala que o grupo já atravessou volta a ser oferecida: o caminho é
    sorteado passo a passo, quando o passo abre, e não de uma vez no começo.
    Se sobrarem menos salas novas que o número de opções, o passo sai menor —
    melhor escolher entre duas portas do que voltar para a mesma câmara.
    """
    ja_visitadas = set(visitadas)
    candidatas = [s for s in salas if s.id not in ja_visitadas]
    if not candidatas:
        raise ValueError(
            f"o banco tem {len(salas)} sala(s) e o grupo já passou por todas elas"
        )
    return [s.id for s in _rng(rng).sample(candidatas, min(opcoes, len(candidatas)))]


# ------------------------------------------------------- janela semanal


def segunda_da_semana(momento: datetime) -> datetime:
    """A segunda-feira 00:00 da semana daquele momento."""
    return (momento - timedelta(days=momento.weekday())).replace(
        hour=0, minute=0, second=0, microsecond=0
    )


def virada_da_vaga(ultima: datetime, semanas: int = 1) -> datetime:
    """Quando a vaga do jogador volta: a segunda-feira N semanas depois da que ele jogou.

    Contando pela segunda, e não por 7 dias corridos: quem entrou no sábado joga
    de novo na segunda, e a semana do grupo inteiro vira junto.
    """
    return segunda_da_semana(ultima) + timedelta(weeks=max(1, semanas))


def entrada_liberada(
    ultima: Optional[datetime], agora: datetime, semanas: int = 1
) -> bool:
    """Se o jogador já pode entrar numa nova incursão."""
    if semanas <= 0 or ultima is None:
        return True
    return agora >= virada_da_vaga(ultima, semanas)


# Consequência individual de falhar, por tipo de sala (tabela do documento de design).
# O que falhar custa, por tipo de sala. Quem aplica é `src/consequencias.py`;
# aqui fica só a linha que o grupo lê no embed.
CONSEQUENCIA_FALHA = {
    "Armadilha": "leva dano e sai com um debuff",
    "Evento": "carrega uma maldição ou um ponto de Exaustão pelo resto da incursão",
    "Tesouro": "não leva o item — e pode ter acordado o que dormia no baú",
    "Combate": "sofre dano e fica fora do resto do combate",
}


# Quanto o grupo espera por quem não age antes de poder agir no lugar dele.
ESPERA_PARA_SUBSTITUIR = timedelta(minutes=15)


def pode_propor_substituicao(
    vez_desde: datetime, agora: datetime, ja_substituido: bool
) -> bool:
    """Se o grupo já pode propor agir no lugar de quem está com a vez.

    A espera é de uma vez só por ausência, e não por rodada. Quem sumiu custa
    15 minutos ao grupo na primeira vez; da segunda rodada em diante, enquanto
    continuar sumido, a proposta sai na hora — fazer o grupo esperar 15 minutos
    a cada rodada seria o travamento de novo, em parcelas.

    `ja_substituido` é "o turno anterior dele neste combate também foi
    escolhido por outra pessoa". Ele aparecer e agir uma única vez desliga
    isso, e a próxima ausência volta a custar os 15 minutos: voltar ao controle
    é voltar ao controle, inclusive ao direito de pensar.
    """
    if ja_substituido:
        return True
    return agora - vez_desde >= ESPERA_PARA_SUBSTITUIR


def falta_para_substituir(vez_desde: datetime, agora: datetime) -> timedelta:
    """Quanto ainda falta da espera. Zero quando ela já passou."""
    falta = ESPERA_PARA_SUBSTITUIR - (agora - vez_desde)
    return falta if falta > timedelta(0) else timedelta(0)


def maioria_dos_outros(presentes: int) -> int:
    """Quantos acordos fecham uma substituição.

    É a maioria de QUEM PODE CONCORDAR, e quem pode concordar é o grupo menos
    o ausente — ele não vota sobre a própria vez. Com cinco de pé e um sumido,
    são três dos quatro restantes.

    Grupo de dois (um de pé e o ausente) precisa de 1: quem propôs decide
    sozinho, porque não há mais ninguém para consultar. É o único caso em que
    "a maioria dos outros" e "quem propôs" são a mesma pessoa.
    """
    return max(1, (presentes - 1) // 2 + 1)


@dataclass
class ResolucaoSala:
    """Estado de uma sala depois que o grupo rolou."""

    sala: Sala
    resultados: list[ResultadoTeste]
    total_participantes: int

    @property
    def progresso(self) -> int:
        return sum(r.margem for r in self.resultados)

    @property
    def alvo(self) -> int:
        return self.sala.alvo_progresso or 0

    @property
    def superada(self) -> bool:
        return self.progresso >= self.alvo

    @property
    def todos_rolaram(self) -> bool:
        return len(self.resultados) >= self.total_participantes

    @property
    def encerrada(self) -> bool:
        """A sala para de aceitar rolagens quando o alvo é atingido ou todos rolaram."""
        return self.superada or self.todos_rolaram

    @property
    def quem_falhou(self) -> list[ResultadoTeste]:
        return [r for r in self.resultados if not r.passou]


def peso_do_grupo(niveis: list[int]) -> int:
    """Soma dos pesos por tier dos participantes (fórmula do objetivo principal)."""
    return sum(PESO_TIER[tier(n)] for n in niveis)


def pode_encarar(nivel: int, tier_incursao: int) -> bool:
    """Se um personagem daquele nível pode entrar numa incursão daquele tier.

    Abaixo do tier pode: o personagem novo pega carona com o grupo e sobe. Acima
    não: uma incursão feita para quem está começando não é lugar de quem já
    passou dela.
    """
    return tier(nivel) <= tier_incursao


@dataclass
class Combatente:
    user_id: int
    nome: str
    ca: int
    bonus_ataque: int
    dano_arma: str
    hp_max: int
    hp_atual: int
    # Vida temporaria: absorve dano antes do HP e some no fim do combate.
    thp: int = 0
    # O que as passivas da classe somam. Os defaults sao o personagem sem
    # nenhuma habilidade automatica.
    ataques: int = 1
    critico_em: int = 20
    dano_extra: int = 0
    dano_ferido: int = 0
    # Efeitos com prazo, ligados por habilidade dentro do combate.
    reducao_dano: float = 0.0
    # Corte PLANO no dano recebido, depois da fração acima (a Poção de
    # Resistência). Separado de `reducao_dano` porque as duas contas são
    # diferentes de propósito: fração protege contra golpe grande e não faz
    # nada contra golpe de 4; o corte plano é o contrário.
    reducao_plana: int = 0
    vantagem: bool = False
    ca_extra: int = 0
    cura_por_turno: float = 0.0
    # Ameaca: o peso dele no sorteio de alvo. `ameaca` e a da classe (a linha
    # de frente virando numero) e `ameaca_extra` e o que as habilidades somam
    # enquanto estao ligadas. Ver src/ameaca.py.
    ameaca: int = 0
    ameaca_extra: int = 0
    # O que ele GEROU agindo, acumulado desde o comeco do combate. Separado do
    # `ameaca_extra` de proposito: a marca do painel quer dizer "tem
    # habilidade chamando atencao", e se a acumulacao caisse no mesmo campo a
    # marca apareceria em todo mundo que ja agiu — deixando de dizer nada.
    ameaca_gerada: int = 0
    # A classe por nome, que e o fator de quanto cada acao dele GERA de
    # ameaca: o guerreiro chama o dobro do mago pelo mesmo golpe. Ver
    # `ameaca.gerada_por`.
    classe: str = ""
    # Fly: multiplica o PESO dele no sorteio, nao a ameaca crua. A curva
    # x/(x+Y) e quase reta embaixo — ameaca 1 e 2 estao a 1,8x de distancia —,
    # entao mexer na ameaca so daria "modesto" ou "imune", sem meio-termo. O
    # fator e esse meio-termo: 0.2 deixa dificil de alcancar sem invulneravel.
    # Em 0 e imunidade de verdade, que e o Antilife Shell do druida.
    ameaca_fator: float = 1.0
    # Wild Shape: enquanto dura, o corpo dele e de outro bicho. O nome entra
    # para o painel dizer de que forma ele esta.
    forma: str = ""
    # A forma de aranha: cada golpe que acerta atrapalha o ataque do alvo.
    veneno_no_golpe: int = 0
    # Circle of Power: quem passa no save da criatura nao leva nem metade.
    save_anula: bool = False
    # Invocacao: o user_id de quem a trouxe. Preenchido, este combatente nao e
    # um jogador — e um aliado conjurado, que age sozinho na vez dele. Ele e um
    # Combatente comum de proposito: assim herda a ameaca (os inimigos miram
    # nele), o HP, a iniciativa e a linha do painel sem codigo novo.
    dono: Optional[int] = None
    # Dado de dano a mais em todo golpe, de buff curto que o grupo recebeu
    # (a Danca totemica). Diferente de `dano_extra`, que e numero fixo, e de
    # `dano_por_alvo`, que so vale contra o inimigo marcado.
    dano_bonus: str = ""
    # De quem veio o `dano_bonus`, para o resumo do golpe poder nomear.
    rotulo_dano_bonus: str = ""
    # Marca do Cacador e afins: valem so contra aquele inimigo.
    dano_por_alvo: dict = field(default_factory=dict)
    vantagem_contra: set = field(default_factory=set)
    # Resistencias: {atributo: modificador}, ja com os saves fortes da classe.
    saves: dict = field(default_factory=dict)
    # Perde a proxima vez: habilidade de criatura que atordoa.
    atordoado: bool = False
    # O que as condicoes da incursao deixaram (src/condicoes.py). O ataque, os
    # saves e o HP maximo ja vem corrigidos de quem monta o combatente; estes
    # dois precisam valer na hora de rolar e de curar.
    mod_iniciativa_extra: int = 0
    cura_recebida_pct: int = 0

    @property
    def ca_efetiva(self) -> int:
        return self.ca + self.ca_extra

    @property
    def ameaca_total(self) -> int:
        """A ameaça que conta no sorteio.

        As quatro partes: a da classe, a das habilidades ligadas agora, a que
        ele acumulou agindo e o bônus de estar por cair. Ver src/ameaca.py.
        """
        return max(
            0,
            self.ameaca
            + self.ameaca_extra
            + self.ameaca_gerada
            + ameaca.de_ferido(self.hp_atual, self.hp_max),
        )

    @property
    def e_invocacao(self) -> bool:
        """Se é um aliado conjurado, e não um jogador que clica."""
        return self.dono is not None

    @property
    def tem_thp(self) -> bool:
        return self.thp > 0

    @property
    def caido(self) -> bool:
        return self.hp_atual <= 0


@dataclass
class ParteDoDano:
    """De onde saiu um pedaço do dano de um golpe.

    `expressao` fica vazia quando a parte é número solto (a passiva que
    soma +3), e é o que foi rolado quando são dados ("1d6"). Serve para o
    resumo privado dizer quanto foi da arma e quanto foi da habilidade.
    """

    rotulo: str
    expressao: str
    valor: int


@dataclass
class GolpeAtaque:
    atacante: str
    alvo: str
    d20: int
    bonus: int
    ca_alvo: int
    dano: int = 0
    # Improved Critical desce este numero: o critico deixa de ser so o 20.
    critico_em: int = 20
    # Ativas que dispensam a rolagem: o golpe acerta, ou ja sai critico.
    garantido: bool = False
    critico_forcado: bool = False
    # O nome do golpe, quando a criatura tem mais de um (Mordida, Garra).
    arma: str = ""
    # Quanto do dano a vida temporaria do alvo segurou.
    absorvido: int = 0
    # O dano aberto por origem, na ordem em que foi somado. A soma das
    # partes e `dano` — o resumo privado mostra as duas coisas.
    partes: list = field(default_factory=list)

    @property
    def total(self) -> int:
        return self.d20 + self.bonus

    @property
    def acertou(self) -> bool:
        if self.garantido:
            return True
        # 20 natural sempre acerta; 1 natural sempre erra, por maior que seja o bonus.
        if self.d20 == 20:
            return True
        if self.critico:  # o critico de 19 tambem acerta por si so
            return True
        if self.d20 == 1:
            return False
        return self.total >= self.ca_alvo

    @property
    def critico(self) -> bool:
        return self.critico_forcado or self.d20 >= self.critico_em

    @property
    def falha_critica(self) -> bool:
        return self.d20 == 1


def atacar(
    atacante_nome: str,
    bonus: int,
    dano: str,
    alvo_nome: str,
    ca_alvo: int,
    rng: Optional[random.Random] = None,
    critico_em: int = 20,
    somas: Sequence[tuple[str, int]] = (),
    extras: Sequence[tuple[str, str]] = (),
    garantido: bool = False,
    critico_forcado: bool = False,
    vantagem: bool = False,
    desvantagem: bool = False,
) -> GolpeAtaque:
    """Uma rolagem de ataque: d20 + bônus contra a CA. Acertou, rola o dano.

    `somas` são os números que entram por golpe (a passiva que dá +3), e
    `extras` as expressões a mais (o +3d8 do Golpe Divino, o 1d6 da marca).
    Cada um vem com a origem, e o golpe guarda a conta aberta em `partes`:
    o resumo privado precisa dizer quanto foi da arma e quanto foi da
    habilidade, e para isso a soma pronta não serve.

    Antes era um número e UMA expressão. Duas coisas davam errado: a conta
    chegava fechada, e quem tinha duas fontes de dado extra — a marca no
    inimigo mais um buff do grupo — perdia uma delas, porque só a primeira
    era passada adiante.

    `garantido`/`critico_forcado` são as ativas que dispensam a rolagem.
    """
    golpe = GolpeAtaque(
        atacante_nome,
        alvo_nome,
        rolar_d20(rng, vantagem, desvantagem),
        bonus,
        ca_alvo,
        critico_em=critico_em,
        garantido=garantido,
        critico_forcado=critico_forcado,
    )
    if golpe.acertou:
        golpe.dano = _abrir_o_dano(golpe, dano, somas, extras, rng)
    return golpe


def _abrir_o_dano(
    golpe: GolpeAtaque,
    dano_arma: str,
    somas: Sequence[tuple[str, int]],
    extras: Sequence[tuple[str, str]],
    rng: Optional[random.Random],
) -> int:
    """Rola a arma e os extras, anotando cada pedaço, e devolve o total.

    Dois caminhos precisam da MESMA conta: o golpe normal e o golpe que a
    Inspiração Bárdica faz acertar depois. Quando eram dois trechos
    parecidos, eles se separaram — um aplicava todos os dados extras e o
    outro só o primeiro.
    """
    golpe.partes = []
    total = rolar_dano(dano_arma, rng, critico=golpe.critico)
    golpe.partes.append(ParteDoDano("arma", dano_arma, total))
    for rotulo, quanto in somas:
        if not quanto:
            continue
        golpe.partes.append(ParteDoDano(rotulo, "", quanto))
        total += quanto
    for rotulo, expressao in extras:
        valor = rolar_dano(expressao, rng, critico=golpe.critico)
        golpe.partes.append(ParteDoDano(rotulo, expressao, valor))
        total += valor
    return total


def progresso_da_run(linha_atual: int, total_linhas: int = 3) -> str:
    """Barra textual do avanço pelas linhas, para o embed de status."""
    cheias = max(0, min(linha_atual, total_linhas))
    return "▰" * cheias + "▱" * (total_linhas - cheias)


def barra(valor: int, maximo: int, casas: int = 10) -> str:
    """Barra proporcional para progresso de sala ou HP."""
    if maximo <= 0:
        return "▱" * casas
    cheias = max(0, min(casas, round(casas * valor / maximo)))
    return "▰" * cheias + "▱" * (casas - cheias)


# ------------------------------------------------------------ combate

# Rodada de combate: todo personagem de pé ataca uma vez o inimigo que escolher,
# depois cada inimigo de pé revida num alvo sorteado. Repete até um dos lados cair.


@dataclass
class Inimigo:
    """Uma criatura da sala, com HP próprio. Uma sala pode ter várias."""

    indice: int
    nome: str
    ca: int
    ataque: int
    dano: str
    hp_max: int
    hp_atual: int
    # Perde a vez na proxima rodada: Stunning Strike e afins.
    atordoado: bool = False
    # Quanto desconta do ataque dela: o Synaptic Static do bruxo.
    penalidade_ataque: int = 0
    # Cunning Strike do ladino: ataca com desvantagem ate passar no save.
    envenenado: bool = False
    # Resistencias da criatura: {atributo: modificador}. O que nao vier aqui
    # cai no padrao de DEFASAGEM_DE_SAVE.
    saves: dict = field(default_factory=dict)
    # Recharge: comeca carregada e so volta quando o d6 deixar.
    carregada: bool = True
    # Quantos golpes por rodada, e em que resiste com vantagem.
    ataques: int = 1
    saves_vantagem: list = field(default_factory=list)
    # A acao especial da criatura (HabilidadeDoMonstro), se tiver uma.
    habilidade: Optional[Any] = None
    # A sequencia de golpes (GolpeDoMonstro), quando cada um e diferente.
    golpes: list = field(default_factory=list)
    # Taticas de Matilha e Regeneracao, os traits que o bot sabe jogar.
    matilha: bool = False
    regeneracao: int = 0

    @property
    def caido(self) -> bool:
        return self.hp_atual <= 0

    def usa_habilidade(self, rodada: int, rng: Optional[random.Random] = None) -> bool:
        """Se a criatura usa a habilidade nesta rodada, em vez de atacar.

        Com ritmo fixo (`cada`) a conta e do numero da rodada. Com recarga
        (Recharge 5-6), ela sai carregada, e depois de usada so volta quando o
        d6 da criatura tirar o numero da recarga ou mais — por isso este metodo
        mexe no estado dela.
        """
        if self.habilidade is None:
            return False
        if not self.habilidade.recarga:
            return self.habilidade.disponivel(rodada)
        if not self.carregada:
            self.carregada = self.habilidade.recarregou(rng)
        if self.carregada:
            self.carregada = False  # gasta a carga ao usar
            return True
        return False

    def save(self, atributo: str) -> int:
        """O modificador de resistência desta criatura naquele atributo.

        Enquanto o banco de criaturas não trouxer os saves, a criatura resiste
        com o próprio bônus de ataque menos uma defasagem — é um número
        provisório, que some assim que a planilha tiver a coluna.
        """
        if atributo in self.saves:
            return self.saves[atributo]
        return self.ataque - DEFASAGEM_DE_SAVE


@dataclass
class EstadoCombate:
    inimigos: list[Inimigo]
    rodada: int
    combatentes: list[Combatente]

    @property
    def vivos(self) -> list[Combatente]:
        return [c for c in self.combatentes if not c.caido]

    @property
    def caidos(self) -> list[Combatente]:
        return [c for c in self.combatentes if c.caido]

    @property
    def ativos(self) -> list[Combatente]:
        """Quem ainda age nesta rodada: de pé e sem atordoamento.

        A rodada fecha quando todos estes já agiram — quem está atordoado não
        segura o combate esperando um clique que não vai vir.
        """
        return [c for c in self.vivos if not c.atordoado]

    @property
    def inimigos_vivos(self) -> list[Inimigo]:
        return [i for i in self.inimigos if not i.caido]

    @property
    def inimigos_derrotados(self) -> bool:
        """Só acaba quando a sala inteira cai, não o primeiro inimigo."""
        return not self.inimigos_vivos

    @property
    def grupo_caido(self) -> bool:
        return not self.vivos

    @property
    def encerrado(self) -> bool:
        return self.inimigos_derrotados or self.grupo_caido

    def combatente(self, user_id: int) -> Optional[Combatente]:
        for c in self.combatentes:
            if c.user_id == user_id:
                return c
        return None

    def inimigo(self, indice: int) -> Optional[Inimigo]:
        for i in self.inimigos:
            if i.indice == indice:
                return i
        return None

    def alvo_preferido(self, indice: Optional[int] = None) -> Optional[Inimigo]:
        """O inimigo escolhido, se ainda estiver de pé; senão o primeiro vivo.

        Com um inimigo só na sala ninguém precisa escolher nada.
        """
        if indice is not None:
            alvo = self.inimigo(indice)
            if alvo is not None and not alvo.caido:
                return alvo
            return None
        vivos = self.inimigos_vivos
        return vivos[0] if vivos else None


def esta_ferido(inimigo: Inimigo) -> bool:
    """Metade ou menos do HP — o gatilho do Predador."""
    return inimigo.hp_atual * 2 <= inimigo.hp_max


# Quanto uma criatura sem save na planilha fica abaixo do próprio bônus de ataque.
DEFASAGEM_DE_SAVE = 3


@dataclass
class ResultadoSave:
    """Um teste de resistência: d20 + modificador contra a CD de quem forçou."""

    quem: str
    atributo: str
    d20: int
    modificador: int
    cd: int

    @property
    def total(self) -> int:
        return self.d20 + self.modificador

    @property
    def passou(self) -> bool:
        # Diferente do ataque, um 1 ou um 20 natural não decidem nada sozinhos:
        # o save é só o total contra a CD.
        return self.total >= self.cd


def salvar(
    quem: str,
    atributo: str,
    modificador: int,
    cd: int,
    rng: Optional[random.Random] = None,
    vantagem: bool = False,
    desvantagem: bool = False,
) -> ResultadoSave:
    """A rolagem crua, para quem já sabe o modificador."""
    return ResultadoSave(
        quem, atributo, rolar_d20(rng, vantagem, desvantagem), modificador, cd
    )


def salvar_combatente(
    combatente: Combatente,
    atributo: str,
    cd: int,
    rng: Optional[random.Random] = None,
    vantagem: bool = False,
) -> ResultadoSave:
    """O save de um personagem. Quem não tem o atributo na ficha resiste com 0."""
    modificador = (combatente.saves or {}).get(atributo, 0)
    return salvar(
        combatente.nome, atributo, modificador, cd, rng, vantagem or combatente.vantagem
    )


def salvar_inimigo(
    inimigo: Inimigo,
    atributo: str,
    cd: int,
    rng: Optional[random.Random] = None,
    vantagem: bool = False,
    desvantagem: bool = False,
) -> ResultadoSave:
    """O save de uma criatura, pela planilha dela ou pelo padrão provisório."""
    com_vantagem = vantagem or atributo in (inimigo.saves_vantagem or ())
    return salvar(
        inimigo.nome, atributo, inimigo.save(atributo), cd, rng,
        com_vantagem, desvantagem,
    )


def soma_por_golpe(combatente: Combatente, inimigo: Inimigo) -> int:
    """O que soma de número no dano de um golpe contra aquele inimigo.

    Está separado porque dois caminhos precisam da MESMA resposta: o golpe
    normal e o golpe que a Inspiração Bárdica faz acertar depois. Duplicar a
    conta fazia o golpe socorrido dar menos que o golpe que acertou sozinho.
    """
    return sum(quanto for _rotulo, quanto in somas_por_golpe(combatente, inimigo))


def somas_por_golpe(
    combatente: Combatente, inimigo: Inimigo
) -> list[tuple[str, int]]:
    """O mesmo que `soma_por_golpe`, mas dizendo de onde veio cada número."""
    somas = []
    if combatente.dano_extra:
        somas.append(("passiva", combatente.dano_extra))
    if combatente.dano_ferido and esta_ferido(inimigo):
        somas.append(("contra ferido", combatente.dano_ferido))
    return somas


def dados_de_dano(
    combatente: Combatente,
    inimigo: Inimigo,
    dano_bonus: Optional[str] = None,
    rotulo_bonus: str = "habilidade",
) -> list[tuple[str, str]]:
    """Os dados de dano a mais daquele golpe, todos eles, com a origem.

    O da própria habilidade, a marca naquele inimigo e o buff curto que o
    grupo recebeu. Mesma razão de `soma_por_golpe` para estar aqui.
    """
    marcado = combatente.dano_por_alvo.get(inimigo.indice)
    extras = []
    if dano_bonus:
        extras.append((rotulo_bonus, dano_bonus))
    if marcado:
        # {indice: (rotulo, expressao)} — o rotulo e o nome da habilidade
        # que marcou, para o resumo poder dizer "Hunters Mark".
        extras.append(marcado if isinstance(marcado, tuple) else ("marca", marcado))
    if combatente.dano_bonus:
        extras.append(
            (combatente.rotulo_dano_bonus or "bônus", combatente.dano_bonus)
        )
    return extras


def refazer_o_golpe(
    combatente: Combatente,
    inimigo: Inimigo,
    golpe: GolpeAtaque,
    rng: Optional[random.Random] = None,
) -> bool:
    """O golpe cujo bônus subiu: se agora acerta, rola o dano e desconta.

    A Inspiração Bárdica é a única coisa do jogo que mexe num golpe já
    rolado. O dano tem de sair pela mesma conta do golpe normal, e sai —
    `soma_por_golpe` e `dados_de_dano` são as mesmas que `atacar_inimigo`
    usa. Devolve se o golpe passou a acertar.

    Um 1 natural não é socorrível: `acertou` é False para ele por maior que
    seja o total, então quem chama perde o recurso sem mexer em nada. Por
    isso a checagem está aqui, e não só em quem chama.
    """
    if golpe.falha_critica or not golpe.acertou:
        return False
    golpe.dano = _abrir_o_dano(
        golpe,
        combatente.dano_arma,
        somas_por_golpe(combatente, inimigo),
        dados_de_dano(combatente, inimigo),
        rng,
    )
    inimigo.hp_atual = max(0, inimigo.hp_atual - golpe.dano)
    return True


def atacar_inimigo(
    combatente: Combatente,
    inimigo: Inimigo,
    rng: Optional[random.Random] = None,
    dano_bonus: Optional[str] = None,
    garantido: bool = False,
    critico_forcado: bool = False,
    bonus_extra: int = 0,
    rotulo_bonus: str = "habilidade",
) -> GolpeAtaque:
    """O personagem ataca um inimigo. O dano já sai descontado do HP dele."""
    vantagem = combatente.vantagem or inimigo.indice in combatente.vantagem_contra
    golpe = atacar(
        combatente.nome,
        combatente.bonus_ataque + bonus_extra,
        combatente.dano_arma,
        inimigo.nome,
        inimigo.ca,
        rng,
        critico_em=combatente.critico_em,
        somas=somas_por_golpe(combatente, inimigo),
        # Todos os dados extras de uma vez. Antes o primeiro ia por aqui e
        # os outros eram somados num laco depois da chamada: o total saia
        # certo, mas metade da conta ficava fora do golpe, e o resumo nao
        # tinha como dizer de onde veio cada pedaco.
        extras=dados_de_dano(combatente, inimigo, dano_bonus, rotulo_bonus),
        garantido=garantido,
        critico_forcado=critico_forcado,
        vantagem=vantagem,
    )
    if golpe.acertou:
        inimigo.hp_atual = max(0, inimigo.hp_atual - golpe.dano)
    return golpe


def sortear_um(itens: Sequence[Any], rng: Optional[random.Random] = None) -> Any:
    """Um da lista, sem peso nenhum. Lista vazia devolve None."""
    return _rng(rng).choice(list(itens)) if itens else None


def sortear_alvo(
    estado: EstadoCombate, rng: Optional[random.Random] = None
) -> Optional[Combatente]:
    """Quem um inimigo ataca. Só quem está de pé pode ser alvo.

    A Ameaça pesa o sorteio: quem está na frente aparece mais. Ninguém fica
    imune nem é alvo certo — o apoio ainda leva pancada, só menos.
    """
    vivos = estado.vivos
    if not vivos:
        return None
    return ameaca.sortear(
        vivos, ameaca.de_quem(vivos), rng, ameaca.fatores_de(vivos)
    )


def sortear_alvos(
    estado: EstadoCombate, quantos: int, rng: Optional[random.Random] = None
) -> list[Combatente]:
    """Vários alvos diferentes, para habilidades que pegam mais de um.

    Quem já está atordoado não é sorteado enquanto houver alguém de pé sem
    atordoamento — atordoar duas vezes a mesma pessoa não faz nada. Entre os
    que sobram, a Ameaça pesa o sorteio como no alvo único.
    """
    vivos = estado.vivos
    if not vivos:
        return []
    preferidos = [c for c in vivos if not c.atordoado] or vivos
    return ameaca.sortear_varios(
        preferidos, ameaca.de_quem(preferidos), quantos, rng,
        ameaca.fatores_de(preferidos),
    )


def contra_atacar(
    inimigo: Inimigo,
    alvo: Combatente,
    rng: Optional[random.Random] = None,
    golpe_do_monstro: Optional[Any] = None,
    vantagem: bool = False,
) -> GolpeAtaque:
    """Um inimigo revida contra um personagem. O dano já sai descontado do HP dele.

    Sem `golpe_do_monstro`, bate com o ataque e o dano da criatura.
    """
    bonus = golpe_do_monstro.ataque if golpe_do_monstro else inimigo.ataque
    # Synaptic Static e afins: a criatura atrapalhada erra mais.
    bonus -= inimigo.penalidade_ataque
    dano = golpe_do_monstro.dano if golpe_do_monstro else inimigo.dano
    golpe = atacar(
        inimigo.nome, bonus, dano, alvo.nome, alvo.ca_efetiva, rng,
        vantagem=vantagem, desvantagem=inimigo.envenenado,
    )
    if golpe_do_monstro:
        golpe.arma = golpe_do_monstro.nome
    if golpe.acertou:
        golpe.dano = reduzido(alvo, golpe.dano)
        golpe.absorvido, _ = absorver(alvo, golpe.dano)
    return golpe


@dataclass
class Investida:
    """Uma habilidade de criatura resolvida contra um personagem."""

    inimigo: str
    habilidade: str
    alvo: Combatente
    # Quem rolou. Habilidade de resistencia tem `save`; a de ataque tem
    # `ataque`, porque quem rola e a criatura, contra a CA do alvo.
    save: Optional[ResultadoSave] = None
    ataque: Optional[GolpeAtaque] = None
    dano: int = 0
    absorvido: int = 0
    atordoou: bool = False
    # Por quantas rodadas o alvo fica atordoado, quando fica.
    atordoa_por: int = 0
    # Condicoes que o alvo leva para fora da sala, por ter falhado.
    debuffs: list[str] = field(default_factory=list)
    # Se o alvo refaz o save no fim do turno para se livrar.
    repete_save: bool = False
    # Veio do acerto de um golpe (a garra que paralisa), nao de acao propria.
    do_golpe: bool = False
    # Dano deste MESMO lance se a falha virar sucesso pela Inspiracao.
    # A metade do dano rolado vem antes das reducoes e arredonda para baixo.
    dano_no_sucesso: int = 0

    @property
    def escapou(self) -> bool:
        """Saiu ileso: passou no save, ou a criatura errou o ataque."""
        if self.ataque is not None:
            return not self.ataque.acertou
        return self.save is not None and self.save.passou


def usar_habilidade_do_inimigo(
    inimigo: Inimigo, estado: EstadoCombate, rng: Optional[random.Random] = None
) -> list[Investida]:
    """A criatura conjura em vez de atacar: cada alvo rola a resistência dela.

    Quem passa escapa inteiro; quem falha leva o dano (pela vida temporária
    primeiro, como qualquer golpe) e fica atordoado, se for o caso. Quem cai
    com o dano não fica atordoado — já está fora do combate.
    """
    habilidade = inimigo.habilidade
    if habilidade is None:
        return []
    alvos = sortear_alvos(estado, habilidade.alvos, rng)
    if e_ataque(habilidade):
        # Rolagem de ataque é outra coisa: cada alvo leva um golpe SEU, com
        # acerto e dano próprios, como qualquer multiataque. O dado único
        # abaixo é do efeito de área, não do ataque múltiplo.
        vantagem = tem_matilha(inimigo, estado)
        return [investir_atacando(inimigo, habilidade, a, rng, vantagem) for a in alvos]
    # UM dado para a mesa inteira. O sopro é um sopro: ele sai uma vez, e o
    # que muda de pessoa para pessoa é quem resistiu — não quanto fogo veio.
    # Rolando por alvo, a mesma baforada dava cinco números diferentes, e com
    # cinco alvos a chance de ALGUÉM tirar perto do máximo virava quase certa:
    # o efeito ficava mais forte quanto mais gente houvesse para acertar.
    #
    # O que continua por alvo é tudo que é da pessoa: o save, a redução de
    # dano, a vida temporária e a metade de quem passou. A rolagem é
    # compartilhada; o que ela custa, não.
    cheio = rolar_dano(habilidade.dano, rng) if habilidade.dano else None
    return [impor_save(inimigo, habilidade, alvo, rng, cheio) for alvo in alvos]


def tem_matilha(inimigo: Inimigo, estado: EstadoCombate) -> bool:
    """Táticas de Matilha: vantagem enquanto outra criatura da sala estiver de pé."""
    return bool(inimigo.matilha) and any(
        i is not inimigo for i in estado.inimigos_vivos
    )


def e_ataque(efeito: Any) -> bool:
    """A habilidade rola ataque contra a CA, em vez de impor resistência."""
    return bool(getattr(efeito, "e_ataque", False))


def investir_atacando(
    inimigo: Inimigo,
    efeito: Any,
    alvo: Combatente,
    rng: Optional[random.Random] = None,
    vantagem: bool = False,
) -> Investida:
    """A habilidade que é uma pancada: a criatura rola ataque contra a CA do alvo.

    O alvo não rola nada — a armadura dele defende sozinha. O bônus é o da
    criatura, o mesmo dos golpes dela: a ficha não dá um número próprio para a
    habilidade, e o Golpe Poderoso do troll acerta com a perícia da garra.
    """
    golpe = atacar(
        inimigo.nome,
        inimigo.ataque,
        efeito.dano or "0",
        alvo.nome,
        alvo.ca_efetiva,
        rng,
        vantagem=vantagem,
        desvantagem=inimigo.envenenado,
    )
    golpe.arma = efeito.nome
    investida = Investida(inimigo.nome, efeito.nome, alvo, ataque=golpe)
    if golpe.acertou:
        golpe.dano = reduzido(alvo, golpe.dano)
        golpe.absorvido, _ = absorver(alvo, golpe.dano)
        investida.dano = golpe.dano
        investida.absorvido = golpe.absorvido
    return investida


def impor_save(
    inimigo: Inimigo,
    efeito: Any,
    alvo: Combatente,
    rng: Optional[random.Random] = None,
    dano_rolado: Optional[int] = None,
) -> Investida:
    """Um alvo rola o save de um efeito da criatura e sofre o que falhar.

    Quem passa escapa inteiro, ou leva metade do dano se o efeito disser.

    `dano_rolado` é o dado que JÁ saiu, quando o efeito pega mais de um alvo:
    o sopro é um só, e todo mundo debaixo dele enfrenta o mesmo número. Sem
    ele — efeito de alvo único, como a garra que paralisa — a rolagem é aqui.
    """
    resultado = salvar_combatente(alvo, efeito.save, efeito.cd, rng)
    investida = Investida(inimigo.nome, efeito.nome, alvo, resultado)
    # Circle of Power: quem passa no save escapa inteiro, mesmo que o efeito
    # diga "metade no sucesso".
    meia_entra = getattr(efeito, "metade", False) and not alvo.save_anula
    if efeito.dano and (not resultado.passou or meia_entra):
        cheio = rolar_dano(efeito.dano, rng) if dano_rolado is None else dano_rolado
        investida.dano_no_sucesso = reduzido(alvo, cheio // 2) if meia_entra else 0
        sofrido = reduzido(alvo, cheio if not resultado.passou else cheio // 2)
        investida.dano = sofrido
        investida.absorvido, _ = absorver(alvo, sofrido)
    # Atordoar quem ja esta atordoado nao renova nada: o alvo perde uma rodada,
    # nao uma sequencia infinita delas.
    if (
        not resultado.passou
        and efeito.atordoa
        and not alvo.caido
        and not alvo.atordoado
    ):
        alvo.atordoado = True
        investida.atordoou = True
        investida.atordoa_por = efeito.atordoa
        investida.repete_save = bool(efeito.save_repete)
    # As condicoes sao as mesmas da armadilha, e saem da sala junto com o
    # grupo. Quem cai no combate nao as leva: ja esta fora.
    if not resultado.passou and not alvo.caido:
        investida.debuffs = list(getattr(efeito, "debuff", ()) or ())
    return investida


@dataclass
class RodadaInimiga:
    """O que as criaturas fizeram na vez delas."""

    golpes: list[tuple[GolpeAtaque, Combatente]] = field(default_factory=list)
    investidas: list[Investida] = field(default_factory=list)
    # O teste que cada golpe impos ao acertar, pela posicao dele em `golpes`.
    efeitos_dos_golpes: dict[int, Investida] = field(default_factory=dict)
    # Quanto a criatura regenerou no comeco da vez.
    regenerou: int = 0
    # Antes da criatura agir: necessario para refazer dano letal sem curar
    # o excesso que absorver() descartou ao limitar o HP a zero.
    vida_inicial: dict[int, tuple[int, int]] = field(default_factory=dict)

    @property
    def atingidos(self) -> list[Combatente]:
        """Quem teve HP ou THP mexido, sem repetir."""
        saida = []
        for _golpe, alvo in self.golpes:
            if alvo not in saida:
                saida.append(alvo)
        for investida in self.investidas:
            if investida.alvo not in saida:
                saida.append(investida.alvo)
        return saida


def refazer_o_save(vez: RodadaInimiga, investida: Investida, bonus: int) -> bool:
    """Converte a falha em sucesso e refaz o dano da criatura naquele alvo.

    Reaplica todos os golpes e efeitos na ordem original: desfazer so o dano
    de uma investida poderia ressuscitar quem caiu num golpe posterior.
    Os dados nao sao rolados novamente e o HP nunca excede o que havia.
    `vez` e o resultado de turno_do_inimigo, com a vida anterior a acao.
    """
    resultado = investida.save
    if resultado is None or resultado.passou or resultado.total + bonus < resultado.cd:
        return False
    alvo = investida.alvo
    resultado.modificador += bonus
    investida.dano = investida.dano_no_sucesso
    if investida.atordoou:
        investida.atordoou = False
        alvo.atordoado = False
    investida.debuffs = []
    investida.repete_save = False
    _refazer_a_vida(vez, alvo)
    return True


def reduzir_ataque(vez: RodadaInimiga, origem: Any, alvo: Combatente, quanto: int) -> int:
    """Tira `quanto` do dano de um ataque que ja saiu. Devolve o que tirou.

    `origem` e o GolpeAtaque, ou a Investida quando o ataque e a habilidade da
    criatura. Refaz a vida do alvo do comeco da vez, em vez de devolver HP:
    devolver curaria o excesso de um golpe letal que so ficou menor.
    """
    tirado = min(max(0, quanto), origem.dano)
    origem.dano -= tirado
    golpe = getattr(origem, "ataque", None)
    if golpe is not None:
        golpe.dano = origem.dano
    _refazer_a_vida(vez, alvo)
    if golpe is not None:
        golpe.absorvido = origem.absorvido
    return tirado


def _refazer_a_vida(vez: RodadaInimiga, alvo: Combatente) -> None:
    """Reaplica no alvo, na ordem, tudo que a criatura fez nesta vez."""
    alvo.hp_atual, alvo.thp = vez.vida_inicial[alvo.user_id]
    for indice, (golpe, atingido) in enumerate(vez.golpes):
        if atingido is alvo:
            golpe.absorvido, _ = absorver(alvo, golpe.dano)
        efeito = vez.efeitos_dos_golpes.get(indice)
        if efeito is not None and efeito.alvo is alvo:
            efeito.absorvido, _ = absorver(alvo, efeito.dano)
    for efeito in vez.investidas:
        if not efeito.do_golpe and efeito.alvo is alvo:
            efeito.absorvido, _ = absorver(alvo, efeito.dano)


def turno_do_inimigo(
    inimigo: Inimigo, estado: EstadoCombate, rng: Optional[random.Random] = None
) -> RodadaInimiga:
    """A vez de uma criatura, quando a iniciativa chega nela.

    Se tem habilidade pronta nesta rodada, conjura em vez de atacar; senão
    bate, tantas vezes quanto o multiataque permitir, **tudo no mesmo alvo**.
    Caída ou atordoada, perde a vez; e não se ataca quem já está no chão.

    O alvo é UM por vez da criatura, e não um por golpe. Sorteando por golpe,
    o multiataque virava uma máquina de espalhar dano: o tanque com 38% da
    atenção levava, em três garras, um golpe e meio — e a Ameaça prometia que
    a criatura ia nele. A promessa valia para o primeiro golpe só, e o resto
    diluía de volta para o uniforme. Três garras agora caem no mesmo peito.
    """
    vez = RodadaInimiga(vida_inicial={
        c.user_id: (c.hp_atual, c.thp) for c in estado.combatentes
    })
    if inimigo.caido or inimigo.atordoado or not estado.vivos:
        return vez
    if inimigo.regeneracao and inimigo.hp_atual < inimigo.hp_max:
        antes = inimigo.hp_atual
        inimigo.hp_atual = min(inimigo.hp_max, inimigo.hp_atual + inimigo.regeneracao)
        vez.regenerou = inimigo.hp_atual - antes
    if inimigo.usa_habilidade(estado.rodada, rng):
        vez.investidas.extend(usar_habilidade_do_inimigo(inimigo, estado, rng))
        return vez
    alvo = sortear_alvo(estado, rng)
    for golpe_do_monstro in sequencia_de_golpes(inimigo):
        # Caindo no meio da sequência, o resto da vez vai para outro: não se
        # bate em quem já está no chão, e o golpe não se perde por isso.
        if alvo is None or alvo.caido:
            alvo = sortear_alvo(estado, rng)
        if alvo is None:
            break
        golpe = contra_atacar(
            inimigo, alvo, rng, golpe_do_monstro, tem_matilha(inimigo, estado)
        )
        vez.golpes.append((golpe, alvo))
        efeito = getattr(golpe_do_monstro, "efeito", None)
        if efeito and golpe.acertou and not alvo.caido:
            investida = impor_save(inimigo, efeito, alvo, rng)
            investida.do_golpe = True
            vez.investidas.append(investida)
            vez.efeitos_dos_golpes[len(vez.golpes) - 1] = investida
    return vez


def sequencia_de_golpes(inimigo: Inimigo) -> list[Any]:
    """Os golpes da vez: a lista da criatura, ou N vezes o golpe basico (None)."""
    if inimigo.golpes:
        return list(inimigo.golpes)
    return [None] * max(1, inimigo.ataques)


def media_do_dano(expressao: str) -> float:
    """A média de uma expressão de dano, sem rolar nada.

    `2d10+5` dá 16,0. É a mesma leitura de `rolar_dano` — os mesmos termos,
    com a face trocada pela média dela —, e existe para responder "quanto
    esta criatura daria" sem gastar dado nem sorte.
    """
    try:
        termos = termos_de_dano(expressao)
    except ValueError:
        return 0.0
    total = 0.0
    for peso, quantidade, faces in termos:
        total += peso * quantidade * ((faces + 1) / 2 if faces else 1)
    return max(0.0, total)


def chance_de_acerto(bonus: int, ca: int) -> float:
    """A fração de d20 que acerta uma CA com aquele bônus.

    O 1 natural erra sempre e o 20 acerta sempre, então a chance vive entre
    5% e 95% — é a mesma regra que `atacar` aplica, só que resolvida de
    cabeça em vez de no dado.
    """
    precisa = ca - bonus
    return min(0.95, max(0.05, (21 - precisa) / 20))


def media_por_rodada(inimigo: Inimigo, ca_do_grupo: int) -> float:
    """O dano que uma vez desta criatura daria, em média, contra aquela CA.

    É o preço de tirar a vez dela: é esta conta que vira ameaça quando
    alguém a prende (ver `ameaca.pontos_do_hp`).

    **Com a chance de acerto dentro**, e não só a média do dado. O texto da
    regra é "o dano que poderia ter sido dado e não foi", e o que a criatura
    daria não é o máximo do dado dela — é o dado vezes a chance de passar da
    armadura de quem está na frente. Sem isso, prender valeria uns 50% mais
    que o dano real, que também erra.

    A habilidade da criatura fica de fora: ela sai num ritmo próprio (`cada`
    ou recarga), então contá-la em toda rodada presa inflaria o controle
    sobre quem tem sopro. O que entra é a sequência de golpes, que é o que
    ela faz na maioria das vezes.
    """
    total = 0.0
    for golpe in sequencia_de_golpes(inimigo):
        expressao = getattr(golpe, "dano", None) or inimigo.dano
        bonus = getattr(golpe, "ataque", None)
        bonus = inimigo.ataque if bonus is None else bonus
        chance = chance_de_acerto(bonus - inimigo.penalidade_ataque, ca_do_grupo)
        # Com desvantagem, os dois dados precisam acertar.
        total += media_do_dano(expressao) * (
            chance ** 2 if inimigo.envenenado else chance
        )
    return total


def rodada_dos_inimigos(
    estado: EstadoCombate, rng: Optional[random.Random] = None
) -> RodadaInimiga:
    """Todas as criaturas de pé, uma depois da outra, na ordem da sala.

    É aqui que um grupo de criaturas pesa: cinco lobos batem cinco vezes por
    rodada.
    """
    rodada = RodadaInimiga()
    for inimigo in estado.inimigos_vivos:
        vez = turno_do_inimigo(inimigo, estado, rng)
        rodada.golpes.extend(vez.golpes)
        rodada.investidas.extend(vez.investidas)
    return rodada


# ---------------------------------------------------------- iniciativa

PERSONAGEM = "personagem"
INIMIGO = "inimigo"


@dataclass
class Iniciativa:
    """A rolagem de iniciativa de quem está no combate: 1d20 + mod. de Destreza.

    As fichas não têm atributos, então o modificador de Destreza é o save de
    DES — o do personagem sai da classe, o da criatura da planilha (ou do
    padrão provisório de `Inimigo.save`).
    """

    tipo: str  # PERSONAGEM ou INIMIGO
    ident: int  # user_id do jogador, ou o índice da criatura na sala
    nome: str
    d20: int
    modificador: int
    # Sorteado junto: decide o empate de total e modificador sem preferir ninguém.
    desempate: int = 0

    @property
    def total(self) -> int:
        return self.d20 + self.modificador

    @property
    def chave(self) -> tuple[str, int]:
        return self.tipo, self.ident


def mod_iniciativa(quem: Any) -> int:
    """O modificador de Destreza de um personagem ou de uma criatura.

    No personagem, a Exaustao entra aqui: ela nao mexe no save de DES, mexe só
    na ordem do combate.
    """
    if isinstance(quem, Inimigo):
        return quem.save("DES")
    return (quem.saves or {}).get("DES", 0) + quem.mod_iniciativa_extra


def iniciativa_da_ficha(personagem: dict[str, Any]) -> int:
    """A mesma conta de `mod_iniciativa`, pela ficha em vez do combatente.

    A ficha vive fora da run, então aqui não há Exaustão nem condição de sala
    para entrar — é só o save de DES mais o que o equipamento e as passivas
    somam. É o número que o jogador vai rolar quando o combate começar, e
    estava invisível: as botas do mercado existem para mexer nele.

    Separada e não um `if` dentro de `mod_iniciativa` porque o que entra é
    diferente: lá o `mod_iniciativa_extra` já vem somado com as condições,
    e aqui elas não existem.
    """
    saves = personagem.get("saves") or {}
    efeitos = personagem.get("efeitos") or {}
    return saves.get("DES", 0) + efeitos.get("bonus_iniciativa", 0)


def rolar_iniciativa(
    tipo: str, ident: int, nome: str, modificador: int, rng: Optional[random.Random] = None
) -> Iniciativa:
    gerador = _rng(rng)
    return Iniciativa(
        tipo, ident, nome, gerador.randint(1, 20), modificador, gerador.randint(1, 10**6)
    )


def ordenar_iniciativa(rolagens: Iterable[Iniciativa]) -> list[Iniciativa]:
    """Maior total primeiro; no empate, o maior modificador; depois, a sorte."""
    return sorted(
        rolagens, key=lambda r: (r.total, r.modificador, r.desempate), reverse=True
    )


def rolar_iniciativas(
    estado: EstadoCombate, rng: Optional[random.Random] = None
) -> list[Iniciativa]:
    """A ordem do combate inteiro, rolada uma vez quando ele começa."""
    rolagens = [
        rolar_iniciativa(PERSONAGEM, c.user_id, c.nome, mod_iniciativa(c), rng)
        for c in estado.combatentes
    ] + [
        rolar_iniciativa(INIMIGO, i.indice, i.nome, mod_iniciativa(i), rng)
        for i in estado.inimigos
    ]
    return ordenar_iniciativa(rolagens)


def ganhar_thp(combatente: Combatente, quantidade: int) -> int:
    """Vida temporária empilha: soma na que já havia. Devolve quanto ficou.

    É a regra do Espírito Guardião do xamã — "ganhar novos THPs não substitui
    os antigos, se soma a eles" —, e ela vale para todas as fontes, porque o
    xamã ganha THP por gatilho de d20: substituindo, o quarto gatilho da luta
    não daria nada. O teto do xamã com substituição era 16, e o tier 5 dele
    pede 20 para a versão melhorada: a habilidade era inalcançável.

    Quem está caído não ganha THP — voltar a lutar é outra história.
    """
    if combatente.caido or quantidade <= 0:
        return combatente.thp
    combatente.thp += quantidade
    return combatente.thp


# ===================================================== o que uma ação moveu
#
# Duas coisas precisam saber "quanto de HP esta ação mexeu": a Ameaça, que
# converte isso em atenção da criatura (`ameaca.pontos_do_hp`), e a bancada de
# simulação, que atribui dano e cura a cada habilidade. Eram duas contas
# escritas separadas, e discordavam no detalhe — uma somava os totais da sala,
# a outra clampava por criatura —, o que significa que o "dano" que o
# simulador reportava podia não ser o "dano" que o jogo pagava em ameaça.
#
# Aqui é uma só, e a escolha do clamp é feita UMA vez e explicada: por
# criatura e por pessoa, porque quem regenerou não desconta o dano que outra
# levou, e quem apanhou não anula a cura que outro recebeu. Somando totais, um
# aliado sangrando enquanto outro é curado daria "cura zero", e a ação que
# curou deixaria de chamar atenção.


@dataclass(frozen=True)
class RetratoDaSala:
    """Quanto HP cada lado tinha num instante. Dois deles dão o que mudou."""

    inimigos: tuple[int, ...] = ()
    # user_id -> (HP, vida temporária). A THP entra porque dar THP é devolver
    # vida: para quem recebe não há diferença.
    grupo: dict[int, tuple[int, int]] = field(default_factory=dict)


def retrato(estado: EstadoCombate) -> RetratoDaSala:
    """O HP dos dois lados agora, para comparar com depois."""
    return RetratoDaSala(
        inimigos=tuple(max(0, i.hp_atual) for i in estado.inimigos),
        grupo={
            c.user_id: (max(0, c.hp_atual), max(0, c.thp))
            for c in estado.combatentes
        },
    )


def dano_tomado(antes: RetratoDaSala, depois: RetratoDaSala) -> int:
    """O HP que saiu das criaturas entre os dois retratos.

    O overkill fica de fora por consequência de medir HP que de fato saiu:
    bater 40 numa criatura de 5 move 5, e matar o que já ia morrer não é mais
    notável do que isso.
    """
    return sum(
        max(0, a - b) for a, b in zip(antes.inimigos, depois.inimigos)
    )


def hp_devolvido(antes: RetratoDaSala, depois: RetratoDaSala) -> int:
    """O HP e a vida temporária que entraram no grupo entre os dois retratos."""
    total = 0
    for uid, (hp, thp) in depois.grupo.items():
        antigo_hp, antigo_thp = antes.grupo.get(uid, (hp, thp))
        total += max(0, hp - antigo_hp) + max(0, thp - antigo_thp)
    return total


def potes_de_hp(estado: EstadoCombate) -> tuple[int, int]:
    """Os denominadores: o HP MÁXIMO de cada lado.

    O máximo, e não o atual: a poça não encolhe conforme a luta anda, senão o
    mesmo golpe valeria mais no fim do combate que no começo e a última
    rodada viraria a mais importante de todas.

    O grupo conta só os jogadores. Invocação movimenta HP e pode levar cura,
    mas somar o corpo dela ao denominador faria o druida diluir a conta de
    todo mundo só por ter conjurado.
    """
    inimigos = sum(i.hp_max for i in estado.inimigos)
    grupo = sum(c.hp_max for c in estado.combatentes if not c.e_invocacao)
    return inimigos, grupo


def reduzido(combatente: Combatente, dano: int) -> int:
    """O dano depois da reducao do alvo: Rage e companhia cortam antes do HP.

    Duas camadas, nesta ordem: a FRAÇÃO (Rage, 50%) e depois o corte PLANO
    (Poção de Resistência, 2 por X). É a ordem que o jogador espera — "reduz
    todo dano recebido, depois da resistência" — e a única que faz o corte
    plano valer contra golpe pequeno.

    A fração nunca leva o golpe a zero: metade de 1 ainda dói. O corte plano
    leva — é disso que ele vive. Uma Resistência 3 contra mordidas de 1d4+2
    simplesmente acaba com a sala, e é para isso que ela custa 180.
    """
    if combatente.reducao_dano:
        dano = max(1, int(round(dano * (1 - combatente.reducao_dano))))
    if combatente.reducao_plana:
        dano = max(0, dano - combatente.reducao_plana)
    return dano


def absorver(combatente: Combatente, dano: int) -> tuple[int, int]:
    """Passa o dano pela vida temporária primeiro. Devolve (do THP, do HP)."""
    if dano <= 0:
        return 0, 0
    no_thp = min(combatente.thp, dano)
    combatente.thp -= no_thp
    no_hp = dano - no_thp
    combatente.hp_atual = max(0, combatente.hp_atual - no_hp)
    return no_thp, no_hp


def vale_esquivar(combatente: Combatente, dano: int, limiar: float) -> bool:
    """Se um golpe merece gastar a esquiva do combate.

    Gasta quando o golpe derrubaria, ou quando leva uma fatia grande do que
    resta — não faz sentido queimar o recurso num arranhão.
    """
    if dano <= 0:
        return False
    restante = combatente.hp_atual + combatente.thp
    return dano >= restante or dano >= max(1, int(restante * limiar))


def proxima_sequencia(
    pilha: int, acertou: bool, por_acerto: int, teto: Optional[int] = None
) -> int:
    """Martial Arts: acerto empilha, erro zera.

    `teto` em None é SEM TETO, que é como o Martial Arts ficou. Com o teto em
    2 a pilha chegava lá no segundo acerto e não saía mais: o monge tinha +2
    fixo e a mecânica de emendar não emendava nada. Sem teto ela volta a ser
    uma aposta, e o freio passa a ser o prazo — a pilha morre com o combate.
    """
    if not acertou:
        return 0
    somada = pilha + por_acerto
    return somada if teto is None else min(teto, somada)


def cura_liquida(combatente: Combatente, bruta: int) -> int:
    """Quanto de uma cura chega de fato.

    `cura_recebida_pct` vem assinado de `condicoes`: a Debilidade manda -10%
    por stack e o Vigor +10%, então o mesmo campo corta ou acrescenta. O piso
    é zero — nem a Debilidade mais empilhada transforma cura em dano.
    """
    pct = combatente.cura_recebida_pct
    if bruta <= 0 or pct == 0:
        return bruta
    return max(0, bruta + (bruta * max(-100, pct)) // 100)


def curar_quanto(combatente: Combatente, bruta: int) -> int:
    """Cura uma quantidade já rolada, sem passar do teto. Devolve quanto curou.

    **Levanta caído.** Quem está em 0 HP volta com o que a cura der — era a
    única coisa no jogo que o grupo não tinha como fazer por si, e deixava
    o descanso como saída única de uma queda. A conta é a mesma de sempre,
    de 0 para cima: a cura não ganha nem perde nada por o alvo estar no
    chão.

    Quem a cura levanta volta a contar em `vivos` na hora, porque `caido`
    é lido do HP e não guardado — então ele age na próxima vez dele.
    """
    if bruta <= 0:
        return 0
    antes = combatente.hp_atual
    combatente.hp_atual = min(combatente.hp_max, antes + cura_liquida(combatente, bruta))
    return combatente.hp_atual - antes


def curar(combatente: Combatente, fracao: float) -> int:
    """Cura uma fração do HP máximo. Devolve quanto curou.

    As habilidades do clérigo e do xamã curam por dado ('2d8+3'); as do
    guerreiro e do paladino, por fração do máximo. As duas descem em
    `curar_quanto`, que é onde a conta de verdade mora — inclusive a parte
    de levantar quem está caído.
    """
    return curar_quanto(combatente, max(1, int(combatente.hp_max * fracao)))


# Quanto do HP máximo um personagem caído recupera ao descansar.
FRACAO_DESCANSO_CAIDO = 0.5

# Quanto do HP máximo quem está de pé recupera. O descanso não cura mais tudo:
# ele cura uma fatia e ainda deixa o grupo escolher o que limpar.
FRACAO_DESCANSO = 0.5


@dataclass
class Recuperacao:
    """O que o descanso fez com um personagem."""

    ganho: int
    voltou: bool  # estava caido e volta a lutar


def aplicar_descanso(combatentes: list[Combatente]) -> dict[int, Recuperacao]:
    """Descanso: cura uma fração do HP máximo; quem caiu volta com metade.

    A Maldição da Debilidade corta esta cura como corta qualquer outra.

    Devolve o que aconteceu com CADA UM, por user_id — e nao as frases
    prontas de antes. Quem desenha o cartao do descanso precisa do grupo
    inteiro, inclusive de quem ja estava com a vida cheia, e precisa poder
    desenhar de novo (o cartao e reescrito a cada limpeza). Frase pronta
    nao serve para nenhuma das duas coisas.
    """
    feito: dict[int, Recuperacao] = {}
    for c in combatentes:
        antes = c.hp_atual
        if c.caido:
            c.hp_atual = max(1, int(c.hp_max * FRACAO_DESCANSO_CAIDO))
            feito[c.user_id] = Recuperacao(c.hp_atual - antes, True)
        elif c.hp_atual < c.hp_max:
            ganho = cura_liquida(c, max(1, int(c.hp_max * FRACAO_DESCANSO)))
            c.hp_atual = min(c.hp_max, antes + ganho)
            feito[c.user_id] = Recuperacao(c.hp_atual - antes, False)
        else:
            feito[c.user_id] = Recuperacao(0, False)
    return feito
