"""Dublês mínimos do Discord para testar o cog sem rede."""
from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import asyncio  # noqa: E402
import copy  # noqa: E402

import discord  # noqa: E402

from src import database as db, motor  # noqa: E402
from src import incursoes  # noqa: E402
from src.incursoes import banco_de_dict, de_dict  # noqa: E402

GUILD = 1
CANAL = 99
JOGADORES = [101, 102, 103, 104, 105]

# A ficha nao tem mais atributos: a classe define os numeros, e o jogador so
# escolhe as pericias com proficiencia.
CLASSE_PADRAO = "guerreiro"
TREINADAS = ["Atletismo", "Percepção", "Intuição"]


# ------------------------------------------------------------- iniciativa

_ROLAR_DE_VERDADE = motor.rolar_iniciativas


def _ordem_de_antes(estado, rng=None):
    """Jogadores na ordem em que entraram, depois as criaturas.

    E a ordem do combate de antes da iniciativa: os testes que nao sao sobre
    ela continuam previsiveis. Os de iniciativa ligam a rolagem de verdade.
    """
    quem = [(motor.PERSONAGEM, c.user_id, c.nome) for c in estado.combatentes]
    quem += [(motor.INIMIGO, i.indice, i.nome) for i in estado.inimigos]
    return [
        motor.Iniciativa(tipo, ident, nome, len(quem) - posicao, 0)
        for posicao, (tipo, ident, nome) in enumerate(quem)
    ]


def iniciativa_de_verdade(ligada: bool = True) -> None:
    """Liga (ou desliga) a rolagem de iniciativa de verdade nos testes."""
    motor.rolar_iniciativas = _ROLAR_DE_VERDADE if ligada else _ordem_de_antes


iniciativa_de_verdade(False)


# ----------------------------------------------------------------- dublês


class _FakeAvatar:
    url = "https://exemplo.invalid/avatar.png"


class FakeUsuario:
    def __init__(self, user_id: int):
        self.id = user_id
        self.display_name = f"Jogador{user_id}"
        self.mention = f"<@{user_id}>"
        self.display_avatar = _FakeAvatar()


class FakeGuilda:
    """A guilda que a interacao carrega. Serve o `get_member`, que e o que
    o cog usa para citar o DONO de uma ficha — o admin apaga a ficha de
    outra pessoa, e o anuncio precisa dizer de quem era."""

    def __init__(self, guild_id: int):
        self.id = guild_id

    def get_member(self, user_id: int):
        return FakeUsuario(user_id)


class FakeMensagem:
    def __init__(self, canal, mensagem_id: int, **kw):
        self.id = mensagem_id
        self.canal = canal
        self.embeds = [kw["embed"]] if kw.get("embed") else []
        self.view = kw.get("view")
        self.content = kw.get("content")
        self.arquivo = kw.get("arquivo")
        self.apagada = False

    async def edit(self, **kw):
        if "embed" in kw:
            self.embeds = [kw["embed"]] if kw["embed"] else []
        if "view" in kw:
            self.view = kw["view"]
        # O texto tambem muda na edicao, como no Discord. O duble ignorava, e
        # isso so nao aparecia porque quase nada edita o texto de uma mensagem
        # do canal: a resposta adiada que vira texto depois e o primeiro caso.
        if kw.get("content") is not None:
            self.content = kw["content"]
        return self

    async def delete(self):
        self.apagada = True  # fica em canal.enviadas, sai de canal.mensagens
        if self in self.canal.mensagens:
            self.canal.mensagens.remove(self)


class FakeCanal:
    def __init__(self, canal_id: int):
        self.id = canal_id
        # `mensagens` e o canal como esta agora; `enviadas` guarda tudo que ja
        # foi postado, inclusive o que o bot apagou depois.
        self.mensagens: list[FakeMensagem] = []
        self.enviadas: list[FakeMensagem] = []
        self._proximo_id = 1000

    async def send(self, content=None, *, embed=None, embeds=None, view=None,
                   file=discord.utils.MISSING):
        # Mandar mensagem e uma ida a rede: ela SOLTA a vez. Sem este
        # `sleep(0)` o duble nunca cede, e dois cliques do grupo nunca se
        # entrelacam — nenhuma corrida aparece na suite, por mais larga
        # que seja a janela no bot de verdade. Num teste sequencial ele
        # nao muda nada: quem espera sozinho so continua.
        await asyncio.sleep(0)
        self._proximo_id += 1
        msg = FakeMensagem(
            self,
            self._proximo_id,
            content=content,
            embed=embed,
            view=view,
            arquivo=None if file is discord.utils.MISSING else file,
        )
        if embeds:
            msg.embeds = list(embeds)
        self.mensagens.append(msg)
        self.enviadas.append(msg)
        return msg

    async def fetch_message(self, mensagem_id: int):
        for m in self.mensagens:
            if m.id == mensagem_id:
                return m
        raise discord.NotFound(_RespostaFalsa(), "mensagem sumiu")

    def ultimo_embed(self):
        for m in reversed(self.mensagens):
            if m.embeds:
                return m.embeds[0]
        return None


class _RespostaFalsa:
    status = 404
    reason = "Not Found"


class FakeResposta:
    def __init__(self, interacao):
        self.interacao = interacao
        # O tipo da primeira resposta, como `InteractionResponse.type` no
        # discord.py. E por ele que quem fecha uma interacao com erro sabe se
        # ha um "pensando..." esperando ser preenchido.
        self.type = None

    async def send_message(self, content=None, *, embed=None, view=None, ephemeral=False,
                           file=discord.utils.MISSING):
        # O discord.py levanta se a resposta JA saiu, e o duble precisa
        # levantar tambem. Aceitando em silencio ele escondeu um bug que
        # travava o bot: depois de um `defer`, um caminho que respondia
        # por aqui estourava em producao e o "pensando..." ficava
        # pendurado para sempre.
        if self.is_done():
            raise discord.InteractionResponded(self.interacao)
        self.type = discord.InteractionResponseType.channel_message
        self.interacao.resposta = content or (embed.title if embed else None)
        self.interacao.view_enviada = view
        if ephemeral:
            self.interacao._mensagem_resposta = FakeMensagem(
                self.interacao.canal, -1, content=content, embed=embed, view=view
            )
            self.interacao._original_e_efemera = True
        else:
            self.interacao._mensagem_resposta = await self.interacao.canal.send(
                content, embed=embed, view=view
            )

    async def send_modal(self, modal):
        self.interacao.modal_enviado = modal

    def is_done(self) -> bool:
        """Se a primeira resposta ja saiu — por `send_message` ou por `defer`."""
        return self.interacao.adiado or self.interacao._mensagem_resposta is not None

    async def defer(self, *, ephemeral=False, thinking=False, **kw):
        """Adia a resposta, e registra QUAL mensagem vira a "original".

        A regra e do discord.py, e e traicoeira: num clique de BOTAO o
        `ephemeral` so vale junto com `thinking=True`. Sem ele o defer vira
        DEFERRED_MESSAGE_UPDATE — "vou editar a mensagem do botao" — e o
        `ephemeral` e ignorado em silencio. A original passa a ser a
        mensagem da view, e apagar a original apaga o PAINEL.

        Este duble ja modelou o que se QUERIA que acontecesse em vez do
        que acontece, e com isso deixou passar para producao um bug que
        apagava o painel do combate a cada troca de turno. Imitar a regra
        de verdade, com toda a pegadinha, e o trabalho dele.
        """
        self.interacao.adiado = True
        de_componente = self.interacao.message is not None
        nova = thinking or not de_componente
        self.type = (
            discord.InteractionResponseType.deferred_channel_message
            if nova
            else discord.InteractionResponseType.deferred_message_update
        )
        if ephemeral and nova:
            self.interacao._mensagem_resposta = FakeMensagem(
                self.interacao.canal, -1, content=None
            )
            self.interacao._original_e_efemera = True
        elif nova:
            # O "pensando..." PUBLICO: uma mensagem nova no canal, que vira a
            # original e e preenchida depois por `edit_original_response`. O
            # duble nao tinha este caso porque nenhum comando publico adiava.
            self.interacao._mensagem_resposta = await self.interacao.canal.send(None)
            self.interacao._original_e_nova = True

    async def edit_message(self, content=None, *, embed=None, view=None):
        """A resposta de um clique de botao: edita a mensagem da propria view."""
        alvo = self.interacao.message or self.interacao._mensagem_resposta
        if alvo is not None:
            campos = {}
            if content is not None:
                campos["content"] = content
            if embed is not None:
                campos["embed"] = embed
            if view is not None:
                campos["view"] = view
            await alvo.edit(**campos)
        self.interacao.editada = {"content": content, "embed": embed, "view": view}


class FakeFollowup:
    """O `interaction.followup`: o que vem DEPOIS de a resposta ja ter saido."""

    def __init__(self, interacao):
        self.interacao = interacao
        self.enviadas = []

    async def send(self, content=None, *, embed=None, view=None, ephemeral=False,
                   wait=False):
        self.enviadas.append(content or (embed.title if embed else None))
        self.interacao.seguimento = self.enviadas[-1]
        self.interacao.view_do_seguimento = view
        # Followup NAO efemero vai para o canal, como qualquer mensagem
        # do bot — o duble so guardava na interacao, e com isso um caso
        # que perguntava "o canal soube?" dava falso negativo.
        if ephemeral:
            mensagem = FakeMensagem(
                self.interacao.canal, -2, content=content, embed=embed, view=view
            )
        else:
            mensagem = await self.interacao.canal.send(
                content, embed=embed, view=view
            )
        self.interacao._mensagem_seguimento = mensagem
        # `wait=True` pede a mensagem de volta, para editar depois.
        return mensagem if wait else None


class _Namespace:
    """Os OUTROS campos que o Discord ja preencheu no comando.

    Um autocomplete nao recebe so o que esta sendo digitado: o
    `interaction.namespace` traz o que o jogador ja disse nos demais
    campos. O duble nao tinha isto, e por isso dois autocompletes do
    mercado puderam ignorar o `personagem` digitado sem nenhum teste
    reclamar — quem tinha dois personagens nunca via item para vestir.
    """

    def __init__(self, **campos):
        for nome, valor in campos.items():
            setattr(self, nome, valor)

    def __getattr__(self, _nome):  # campo que o comando nao tem
        return None


class FakeInteraction:
    def __init__(
        self,
        canal: FakeCanal,
        user_id: int,
        mensagem: FakeMensagem | None = None,
        **digitado,
    ):
        self.namespace = _Namespace(**digitado)
        self.canal = canal
        self.user = FakeUsuario(user_id)
        self.channel = canal
        self.channel_id = canal.id
        self.guild_id = GUILD
        self.guild = FakeGuilda(GUILD)
        self.message = mensagem
        self.response = FakeResposta(self)
        self.followup = FakeFollowup(self)
        self.resposta = None
        self.resposta_atual = None
        self.view_enviada = None
        self.modal_enviado = None
        self.adiado = False
        # Qual mensagem e a "resposta original": a efemera que o defer ou
        # o send_message criaram, ou — quando nao houve efemera — a
        # mensagem da view que foi clicada.
        self._original_e_efemera = False
        # A original e um "pensando..." publico, aberto por `defer`.
        self._original_e_nova = False
        self.efemera_apagada = False
        self._mensagem_resposta = None
        # O que um clique de botao deixou: a edicao e o aviso privado.
        self.editada = None
        self.seguimento = None
        self.view_do_seguimento = None
        self.view_editada = None
        self._mensagem_seguimento = None

    async def original_response(self):
        return self._mensagem_resposta

    async def delete_original_response(self):
        """Apaga a resposta original — que nem sempre e a efemera.

        Seguia so `_mensagem_resposta`, entao quando a original era a
        mensagem do botao o duble simplesmente nao apagava nada. Era a
        segunda razao de o bug do painel ter passado batido.
        """
        alvo = self._original()
        if alvo is not None:
            await alvo.delete()
            self.efemera_apagada = True

    def _original(self):
        """A mensagem que `edit_original_response` alcanca."""
        if self._original_e_efemera or self._original_e_nova:
            return self._mensagem_resposta
        return self.message or self._mensagem_resposta

    async def edit_original_response(self, **kw):
        alvo = self._original()
        if alvo:
            await alvo.edit(**kw)
        # Editar a original tambem troca a view dela. Sem registrar, um
        # caso que procura o menu nao o acha quando ele chega por edicao
        # — que e como todo menu sai depois de um `defer`.
        if kw.get("view") is not None:
            self.view_editada = kw["view"]
        # O jogador ve UMA efemera, cujo texto pode mudar por edicao. O duble
        # guarda as duas pontas: `resposta` e o que ele leu PRIMEIRO, e
        # `resposta_atual` e o que esta la agora.
        #
        # `resposta` so e preenchida se ainda estiver vazia, e e isso que faz
        # o `defer` ser transparente para os testes: sem defer, quem a
        # preenche e o `send_message`; com defer, a primeira edicao. Nos dois
        # casos ela guarda a primeira coisa dita, que e o que os casos
        # afirmam.
        #
        # So com `content`: as chamadas que mandam apenas embed e view (o
        # painel de recrutamento) nao estao falando com o jogador.
        if kw.get("content") is not None:
            self.resposta_atual = kw["content"]
            if self.resposta is None:
                self.resposta = kw["content"]
        elif self._original_e_nova and kw.get("embed") is not None:
            # O "pensando..." preenchido so com embed E a resposta, como o
            # `send_message(embed=...)` seria sem o defer: os casos de antes
            # continuam lendo o titulo em `resposta`. Editar o PAINEL so com
            # embed continua nao contando — ali a original e a mensagem do
            # botao, e nao uma resposta.
            self.resposta_atual = kw["embed"].title
            if self.resposta is None:
                self.resposta = kw["embed"].title
        return alvo


def menu_de(inter):
    """A view que o bot abriu, venha pela resposta ou pelo followup.

    O fluxo de decisao manda o menu pela porta que ainda estiver livre:
    o `upar` gasta a resposta no aviso do que vem e o menu sai por
    followup; o registro faz o contrario. Os casos afirmam o MENU, e
    isso nao deve depender de por qual das duas ele saiu.
    """
    return (
        inter.view_do_seguimento
        or inter.view_editada
        or inter.view_enviada
    )


async def resolver_fluxo(canal, dono: int, inter, limite: int = 8):
    """Responde todos os menus que o fluxo abrir, ate ele fechar.

    O `/ficha upar` e o `/ficha alterar` encadeiam: cada resposta pode
    abrir o proximo menu, e o nivel so sobe no fim. Um caso que responde
    um menu so para na metade e ve o personagem no tier antigo — correto,
    mas quase nunca e o que ele quer afirmar.

    Escolhe sempre as primeiras opcoes, na quantidade exata que o menu
    pede. Devolve a ultima interacao, que e onde o anuncio final caiu.
    """
    atual = inter
    for _ in range(limite):
        view = menu_de(atual)
        if view is None:
            return atual
        menu = view.menu
        quantas = max(1, getattr(menu, 'min_values', 1) or 1)
        menu._values = [o.value for o in menu.options[:quantas]]
        seguinte = FakeInteraction(canal, dono)
        await view._escolher(seguinte)
        atual = seguinte
    raise AssertionError("o fluxo nao fechou: menu demais, ou um laco")


def pericias_cheias(classe: str, nivel: int = 1) -> list[str]:
    """A cota INTEIRA de proficiencias daquela classe no nivel.

    Desde que o menu passou a exigir a quantidade exata, um personagem
    abaixo da cota e estado invalido: o `/ficha upar` cobra as que faltam
    antes de subir o nivel. Um caso que cria a ficha direto no banco e
    poe uma pericia so acaba testando essa cobranca sem querer.
    """
    from src import classes as _cl
    from src.rules import PERICIAS as _P

    quantas = _cl.CLASSES[classe].numeros(nivel).pericias
    return list(_P)[:quantas]


def leu(inter) -> str:
    """O que o jogador leu por causa deste clique — privado OU publico.

    A habilidade usada em combate sai no CANAL, para o grupo ver, e nao se
    repete em privado: o jogador via a propria magia duas vezes na tela.
    Quem clicou tem a efemera adiada apagada em vez de preenchida.

    O fluxo de decisao tambem fala duas vezes no mesmo clique: a resposta
    leva o aviso do que vem, e o menu sai por followup. As duas entram,
    porque as duas o jogador leu.

    Os casos afirmam o que o jogador LEU, e isso nao deve depender de por
    qual porta o texto saiu. Devolve string vazia quando nao houve
    nenhuma, para a assercao falhar em vez de passar.
    """
    partes = [inter.resposta, inter.seguimento]
    lido = " ".join(str(x) for x in partes if x)
    if lido:
        return lido
    for msg in reversed(getattr(inter.canal, 'enviadas', [])):
        texto = getattr(msg, 'content', None)
        if texto:
            return texto
    return ""


class FakeBot:
    def __init__(self, conn, canal: FakeCanal):
        self.db = conn
        self.canal = canal
        self.views_registradas = []

    def get_channel(self, canal_id):
        return self.canal if canal_id == self.canal.id else None

    def get_guild(self, guild_id):
        return None

    def get_user(self, user_id):
        return FakeUsuario(user_id)

    async def fetch_user(self, user_id):
        return FakeUsuario(user_id)

    def add_view(self, view, *, message_id=None):
        self.views_registradas.append((view, message_id))


# Monstro que todo mundo acerta e que morre num golpe.
INDEFESO = {"nome": "Saco de Pancada", "ca": 1, "ataque": -20, "dano": "1d1", "hp": 1}
# Monstro que todo mundo acerta, mas aguenta varias rodadas sem revidar.
DURAO = {"nome": "Saco Grande", "ca": 1, "ataque": -20, "dano": "1d1", "hp": 400}
# Monstro que ninguem acerta e que mata um personagem por rodada.
IMBATIVEL = {"nome": "Ceifador", "ca": 40, "ataque": 40, "dano": "1d1+998", "hp": 999}

ORG_PADRAO = "Vórtice Oculto"

# Dois paragrafos: o recrutamento mostra so o primeiro, a abertura mostra tudo.
LORE_TESTE = (
    "Gancho da lore, que o recrutamento mostra.\n\n"
    "Segundo parágrafo, que só aparece quando a run começa."
)


def sala(sala_id, tipo, **extra):
    """Monta o dicionário de uma sala, com defaults coerentes por tipo."""
    base = {
        "id": sala_id,
        "nome": f"Sala {sala_id}",
        "tipo": tipo,
        "descricao": f"Descrição da sala {sala_id}.",
        "pericias": [],
        "dificuldade": None,
        "cd": None,
        "alvo_progresso": None,
        "imagem": None,
        "monstros": [],
        "recompensa": None,
        "pontos_organizacao": 0,
    }
    if tipo in ("Armadilha", "Evento", "Tesouro"):
        base.update(dificuldade="Fácil", cd=10, alvo_progresso=5, pericias=["Percepção"])
    base.update(extra)
    return base


def salas_sem_combate(quantas=6, tipo="Evento", pontos=0):
    """Banco previsível: só salas resolvidas por teste de perícia."""
    return [sala(f"E{i}", tipo, pontos_organizacao=pontos) for i in range(1, quantas + 1)]


def salas_de_combate(monstro=INDEFESO, quantas=4, pontos=0, quantidade=1):
    return [
        sala(
            f"C{i}",
            "Combate",
            monstros=[dict(copy.deepcopy(monstro), quantidade=quantidade)],
            pontos_organizacao=pontos,
        )
        for i in range(1, quantas + 1)
    ]


def montar_conteudo(
    cog,
    *,
    incursao_id="t",
    organizacao=ORG_PADRAO,
    tamanho="Curta",
    tier=5,
    monstro_objetivo=INDEFESO,
    inimigos_objetivo=1,
    salas=None,
    pontos_conclusao=10,
    pontos_objetivo=0,
    lore_final="Epílogo de teste.",
    filtro=None,
):
    """Registra no cog uma incursão e o banco de salas da Organização dela.

    O padrão é tier 5, e não o teto: é o tier em que as provas foram medidas, e
    a run empresta o tier dela às magias. `tier=None` é a incursão sem tier.
    """
    incursao = de_dict(
        {
            **({"filtro": filtro} if filtro else {}),
            "id": incursao_id,
            "nome": f"Incursão {incursao_id}",
            "organizacao": organizacao,
            "tamanho": tamanho,
            "tier": tier,
            "lore_inicial": LORE_TESTE,
            "lore_final": lore_final,
            "imagem_capa": None,
            "recompensa_mes": 10,
            "pontos_conclusao": pontos_conclusao,
            "objetivo": sala(
                "OBJ",
                "Combate",
                monstros=[
                    dict(copy.deepcopy(monstro_objetivo), quantidade=inimigos_objetivo)
                ],
                pontos_organizacao=pontos_objetivo,
            ),
        }
    )
    do_banco = list(salas if salas is not None else salas_sem_combate())
    # O caminho procura uma sala de Descanso no banco da Organizacao, e a
    # Media e a Longa param numa. Entra uma se o teste nao trouxe.
    if not any(s["tipo"] == "Descanso" for s in do_banco):
        do_banco.append(sala("DESC", "Descanso"))
    banco = banco_de_dict({"organizacao": organizacao, "salas": do_banco})
    cog.incursoes[incursao.id] = incursao
    cog.bancos[banco.organizacao] = banco
    return incursao, banco


async def opcoes_ids(cog, conn, run_id, passo):
    """Os ids das salas sorteadas para aquele passo."""
    return await db.opcoes_do_passo(conn, run_id, passo)


async def criar_grupo(conn, nivel=8, classe=CLASSE_PADRAO, nomes=None, pericias=None):
    """Cria um personagem para cada jogador de teste. Devolve {user_id: personagem_id}."""
    ids = {}
    for user_id in JOGADORES:
        nome = (nomes or {}).get(user_id, f"Heroi{user_id}")
        ids[user_id] = await db.criar_personagem(
            conn,
            GUILD,
            user_id,
            nome,
            classe,
            list(pericias if pericias is not None else TREINADAS),
            nivel=nivel,
        )
    return ids


async def atacar_ate_cair(conn, canal, cog, run_id, sala_id, limite=30):
    """Ataca ate o combate terminar.

    Um golpe so nao basta nem contra CA 1: o 1 natural erra sempre.
    """
    ultima = None
    for _ in range(limite):
        atual = await db.buscar_run(conn, run_id)
        if atual["status"] not in ("em_sala", "objetivo") or atual["sala_atual"] != sala_id:
            return ultima
        incursao_atual = cog.incursoes[atual["incursao_id"]]
        estado = await cog._estado_combate(atual, cog._sala(incursao_atual, sala_id))
        if estado is None:
            return ultima
        msg = await canal.fetch_message(atual["mensagem_id"])
        for c in list(estado.vivos):
            depois = await db.buscar_run(conn, run_id)
            if depois["status"] not in ("em_sala", "objetivo") or depois["sala_atual"] != sala_id:
                return ultima
            ultima = FakeInteraction(canal, c.user_id, msg)
            await cog.atacar(ultima, run_id, sala_id)
    return ultima


# ------------------------------------------------------- paradas de descanso
#
# O descanso deixou de ser sala sorteada e votada: ele é PARADA FIXA do
# caminho (`incursoes.DESCANSOS_DO_CAMINHO`). Não dá mais para chegar nele
# clicando numa opção, então quem testa o que ele faz usa o que está aqui.


def parada_de_descanso(incursao, qual=incursoes.DESCANSO_NORMAL) -> int:
    """Em que parada desta incursão mora o descanso `qual`."""
    mapa = incursoes.DESCANSOS_DO_CAMINHO.get(incursao.passos, {})
    return next((p for p, tipo in mapa.items() if tipo == qual), 0)


async def abrir_o_descanso(cog, conn, canal, run_id, qual=incursoes.DESCANSO_NORMAL):
    """Abre a parada de descanso pelo mesmo caminho que o cog abre.

    Não grava estado na mão: chama `_abrir_votacao` na parada do descanso, que
    é exatamente o que o fecho da sala anterior chamaria. A run precisa ser de
    um tamanho que TENHA aquele descanso — Média para o normal, Longa para o
    duro.
    """
    run = await db.buscar_run(conn, run_id)
    incursao = cog.incursoes[run["incursao_id"]]
    parada = parada_de_descanso(incursao, qual)
    assert parada, (
        f"a incursão de {incursao.passos} salas não tem descanso {qual}"
    )
    await db.atualizar_run(
        conn, run_id, status="escolhendo", sala_atual=None, linha_atual=parada - 1
    )
    await cog._abrir_votacao(await db.buscar_run(conn, run_id), parada)
    return await db.buscar_run(conn, run_id)


async def passar_o_descanso(cog, conn, canal, run_id, troca_id=None):
    """Atravessa a parada de descanso em que o grupo está, normal ou dura.

    O normal chega sem votação e para nos botões de limpeza; quem carrega algo
    clica em "Seguir" e a parada fecha. O duro chega com três trocas e fecha na
    maioria — sem `troca_id`, o grupo vota na primeira da mesa.
    """
    run = await db.buscar_run(conn, run_id)
    parada = run["linha_atual"]
    if run["sala_atual"] == incursoes.ID_DO_DESCANSO_DURO or (
        run["status"] == "escolhendo" and cog._incursao_da_run(run)
        and cog._incursao_da_run(run).descanso_da_parada(parada)
        == incursoes.DESCANSO_DURO
    ):
        trocas = cog._trocas_da_parada(run_id, parada)
        escolhida = troca_id or trocas[0].id
        msg = await canal.fetch_message(run["mensagem_id"])
        for user_id in await db.participantes_de_pe(conn, run_id):
            await cog.votar_troca(
                FakeInteraction(canal, user_id, msg), run_id, parada, escolhida
            )
            if (await db.buscar_run(conn, run_id))["linha_atual"] != parada:
                break
        return escolhida
    # Descanso normal: cada pendente gasta (ou dispensa) a limpeza dele.
    for _ in range(len(JOGADORES) + 1):
        atual = await db.buscar_run(conn, run_id)
        if atual["linha_atual"] != parada:
            return None
        faltam = await cog._descanso_pendente(atual)
        if not faltam:
            return None
        msg = await canal.fetch_message(atual["mensagem_id"])
        for user_id in faltam:
            await cog.limpar_no_descanso(
                FakeInteraction(canal, user_id, msg),
                run_id,
                atual["sala_atual"],
                "nada",
            )
    return None


async def atravessar_o_caminho(cog, conn, canal, run, incursao, ate=None):
    """Leva o grupo parada por parada, sempre pela primeira opção.

    Conta PARADAS e não salas: numa Média são seis e numa Longa nove, porque o
    descanso é parada a mais. Devolve só os ids das SALAS escolhidas — o
    descanso não é escolha de ninguém.
    """
    escolhidas = []
    for parada in range(1, (ate or incursao.paradas) + 1):
        atual = await db.buscar_run(conn, run["id"])
        if incursao.descanso_da_parada(parada):
            await passar_o_descanso(cog, conn, canal, run["id"])
            continue
        if atual["status"] != "escolhendo":
            break
        alvo = (await cog._opcoes(atual, parada))[0]
        escolhidas.append(alvo.id)
        msg = await canal.fetch_message(atual["mensagem_id"])
        for user_id in JOGADORES:
            await cog.votar(
                FakeInteraction(canal, user_id, msg), run["id"], parada, alvo.id
            )
        depois = await db.buscar_run(conn, run["id"])
        if depois["status"] == "em_sala":
            msg_sala = await canal.fetch_message(depois["mensagem_id"])
            for user_id in JOGADORES:
                agora = await db.buscar_run(conn, run["id"])
                if agora["status"] != "em_sala":
                    break
                await cog.rolar(
                    FakeInteraction(canal, user_id, msg_sala), run["id"], alvo.id
                )
    return escolhidas
