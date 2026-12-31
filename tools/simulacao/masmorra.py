"""Uma incursão do bot do começo ao fim, com o grupo jogando para ganhar.

As salas são sorteadas do banco da Organização como o bot sorteia, os descansos
caem nas paradas deles e o combate final é o que a incursão escreve, com as
criaturas exatamente como estão no jogo. Armadilha, Evento, Tesouro e o descanso
duro são resolvidos pelas funções do bot: perder uma sala cobra HP, deixa debuff
ou acorda os Mímicos, e o grupo leva isso para o combate seguinte.

O grupo FOGE do combate: entre as três portas, abre a sala de teste em que é
melhor, e só luta quando as três são de Combate. É o que a mesa faz quando quer
ganhar. Com a porta ao acaso, o grupo lutava quase o dobro e perdia a metade.

HP, caídos, condições e usos atravessam as salas. Ficam de fora itens e poções.
"""
from __future__ import annotations

import random

from src import aleatorio, classes, condicoes, consequencias, database as db, habilidades, incursoes as I, motor, rules
from src.cogs.incursao.descanso import Descanso
from src.cogs.incursao.salas import Salas
from src.combate.mesa import emboscada_de
from . import politica
from .execucao import Bancada, Ficha, _Combate

ACERTO = 0.6   # a mesma chance de acertar que `tools/balanco.py` usa


class _CombateDaMasmorra(_Combate, Salas, Descanso):
    """O combate da bancada mais as salas e o descanso do bot, sem canal nenhum.

    Cada parada é um passo novo: é ele que renova o "1x por combate".
    """
    passo_atual = 1
    proibidas: dict = {}

    def _passo(self, run):
        return self.passo_atual

    async def _habilidades_disponiveis(self, run, personagem, passo):
        fora = self.proibidas.get(personagem["user_id"])
        return [par for par in await super()._habilidades_disponiveis(run, personagem, passo)
                if par[0].id != fora]

    async def _canal(self, run):
        return None

    async def _creditar(self, *_a):
        return False

    async def _nada(self, *_a):
        """O que só mexe em mensagem, e o passo seguinte: quem anda é `atravessar`."""

    async def _perguntar_pela_marca(self, run, dono, _caiu, marcas, expira, sobraram):
        """O ladino passa as marcas para quem ainda aguenta mais golpes."""
        alvo = max(sobraram, key=lambda i: i.hp_atual)
        await db.aplicar_efeito(self.bot.db, run["id"], self._passo(run), "inimigo", alvo.indice,
                                self.EFEITO_DA_MARCA, {"marcas": marcas}, expira, dono=dono)

    _limpar_botoes = _limpar_efemeras = _seguir_do_descanso = _nada

    async def _encerrar_run(self, run, como):
        await db.atualizar_run(self.bot.db, run["id"], status=como)


# ------------------------------------------------------------- quem joga
def _golpe(c) -> float:
    return (politica.media_dado(c.dano_arma) + c.dano_extra) * ACERTO


def _ameaca(i) -> float:
    """O dano que uma vez desta criatura tira do grupo."""
    dano = (sum(politica.media_dado(g.dano) for g in i.golpes) if i.golpes
            else politica.media_dado(i.dano) * i.ataques)
    return dano * ACERTO


def _falha(i, acao, cd, desvantagem) -> float:
    """A chance de a criatura falhar no save, pela ficha dela."""
    if acao.get("sem_save"):
        return 1.0
    p = min(1, max(0, (cd - i.save(acao["save"]) - 1) / 20))
    if acao["save"] in (i.saves_vantagem or ()):
        return p * p
    return 1 - (1 - p) ** 2 if desvantagem else p


def valor(h, quem, estado, tier, ficha, ja_agiram=frozenset()) -> tuple:
    """(quanto vale usar `h` AGORA, em quem). O valor é em HP: causado, curado ou evitado.

    `politica.pontuar_acao` escolhe FICHA, sem ver a mesa. Aqui a nota olha
    quantas criaturas estão de pé, quem já agiu e quanto HP falta, que é o que
    um jogador olha antes de gastar o que só volta no descanso.

    Os alvos são None quando a bancada já escolhe bem.
    """
    a = habilidades.no_tier(h.acao or {}, tier)
    tipo = a.get("tipo")
    media = politica.media_dado
    vivos, grupo = estado.inimigos_vivos, estado.combatentes
    de_pe = [c for c in grupo if not c.caido]
    basico = _golpe(quem) * quem.ataques
    revide = sum(map(_ameaca, vivos)) / len(vivos)
    efeitos = a.get("efeitos") or {}
    passivas = ficha.get("efeitos") or {}
    turnos = min(a.get("turnos") or 3, 3)

    def curar(c, fracao):
        quanto = min(c.hp_max - c.hp_atual, fracao * c.hp_max)
        return quanto + (2 * revide if c.caido else 0)

    def rodadas(c):
        """O efeito vence na virada: quem já agiu aproveita uma rodada a menos."""
        return turnos - ((motor.PERSONAGEM, c.user_id) in ja_agiram or c is quem)

    total, alvos = 0.0, None
    if tipo == "cura":
        em = [quem] if a.get("alvo") == "proprio" else [c for c in grupo if not c.e_invocacao]
        total = max(curar(c, a.get("fracao", 0)) for c in em)
    elif tipo == "grupo":
        fonte = a
        melhoria = a.get("melhoria") or {}
        if melhoria and quem.thp >= melhoria.get("custo_thp", 0):
            fonte = {**a, **melhoria}
        efeitos = fonte.get("efeitos") or {}
        total = sum(curar(c, fonte.get("cura_fracao", 0)) for c in grupo if fonte.get("cura_fracao"))
        total += media(fonte.get("thp", "")) * len(de_pe)
        total += media(fonte.get("dano_em_todos", "")) * len(vivos)
        for c in de_pe:
            total += rodadas(c) * c.ataques * ACERTO * media(efeitos.get("dano_bonus", ""))
            total += rodadas(c) * 0.25 * _golpe(c) * c.ataques * bool(efeitos.get("vantagem"))
            total += turnos * sum(map(_ameaca, vivos)) / len(de_pe) * efeitos.get("reducao_dano", 0)
            total += min(c.hp_max - c.hp_atual, turnos * efeitos.get("cura_por_turno", 0) * c.hp_max)
    elif tipo == "save":
        cd = classes.cd_de_habilidade(ficha["classe"], ficha["nivel"]) + passivas.get("cd_magia", 0)
        dano = media(a.get("dano", "")) + media(passivas.get("dano_magia") or "") * bool(a.get("dano"))

        def no_inimigo(i):
            falha = _falha(i, a, cd, passivas.get("save_com_desvantagem"))
            v = min(i.hp_atual, dano) * (falha + (1 - falha) / 2 * bool(a.get("metade")))
            v += a.get("atordoa", 0) * _ameaca(i) * falha
            v += media(a.get("dano_por_rodada", "")) * turnos * falha
            v += 2 * _ameaca(i) * falha * bool(a.get("vira_contra")) * (len(vivos) > 1)
            v += 0.15 * turnos * _ameaca(i) * bool(a.get("penalidade_ataque"))
            if a.get("vantagem_do_grupo"):
                v += 0.25 * falha * sum(
                    _golpe(c) * c.ataques * (1 if turnos == 1 else rodadas(c)) for c in de_pe)
            return v
        em = sorted(vivos, key=no_inimigo, reverse=True)
        if a.get("alvos") == "todos":
            alvos = []
        else:
            em = em[:a.get("alvos", 1) + passivas.get("alvos_extra", 0)]
            alvos = [i.indice for i in em]
        total = sum(map(no_inimigo, em))
    elif tipo == "golpes":
        n = len(vivos) if a.get("alvos") == "todos" else min(len(vivos), a.get("alvos", 1))
        golpes = a.get("quantidade") or a.get("acoes", 1) * quem.ataques
        golpes = (golpes + a.get("golpes_extras", 0)) * max(1, n)
        total = golpes * _golpe(quem) * (2 if a.get("critico") else 1)
        total += (media(a.get("dano_bonus", "")) + media(a.get("bonus_uma_vez", ""))
                  + media(a.get("thp_proprio", ""))) * ACERTO
        total += a.get("atordoa", 0) * revide * ACERTO * 0.55
        # Marca e Furtividade rendem nos golpes seguintes, e não neste.
        total += 0.5 * basico * (h.id == "marca_fatal" or bool(a.get("furtividade")))
    elif tipo == "duracao":
        def no_aliado(c):
            r = turnos if a.get("acoes") else rodadas(c)
            v = r * c.ataques * ACERTO * (efeitos.get("dano_extra", 0) + media(efeitos.get("dano_bonus", "")))
            # `ataques` é teto, e não soma: não dá nada a quem já ataca duas vezes.
            v += r * max(0, efeitos.get("ataques", 0) - c.ataques) * _golpe(c)
            v += r * 0.25 * c.ataques * _golpe(c) * bool(efeitos.get("vantagem"))
            v += turnos * revide * (efeitos.get("reducao_dano", 0) + 0.05 * efeitos.get("ca", 0))
            v += min(c.hp_max - c.hp_atual, turnos * efeitos.get("cura_por_turno", 0) * c.hp_max)
            if efeitos.get("ameaca_fator") is not None and c.hp_atual < c.hp_max / 2:
                v += turnos * revide * 0.5
            return v
        if a.get("alvo") in ("proprio", "inimigo"):
            em = [quem]
        else:
            em = sorted((c for c in de_pe if not c.e_invocacao), key=no_aliado,
                        reverse=True)[:a.get("alvos", 1)]
            alvos = [c.user_id for c in em]
        total = basico * bool(a.get("acoes")) + sum(map(no_aliado, em))
    elif tipo == "forma":
        dado = a.get("dano") or {}
        fera = media(dado.get(tier) or dado[max(dado)]) if isinstance(dado, dict) else media(dado)
        dono = quem if a.get("alvo") != "aliado" else max(de_pe, key=lambda c: c.hp_atual)
        total = turnos * max(0, fera * max(1, a.get("ataques", 1)) * ACERTO - _golpe(dono) * dono.ataques)
        total += basico * bool(a.get("ataca_ao_transformar")) + a.get("thp_por_tier", 0) * tier
    elif tipo == "invocar":
        total = 3 * media(a["dano"]) * ACERTO + 0.3 * a["hp"]
    return total, alvos


class Masmorra(Bancada):
    """`prudente` joga olhando a mesa; `simples` é a política da bancada antiga.

    Existem as duas porque o resultado depende de quem joga: um achado que só
    aparece numa delas é sobre a política, e não sobre a classe.
    """
    combate = _CombateDaMasmorra

    def __init__(self, fichas, caminho, final, *, tier, prudente=True, proibidas=None):
        super().__init__(fichas, final, tier=tier, coletar_detalhes=False)
        self.caminho = list(caminho)
        self.descansos = I.DESCANSOS_DO_CAMINHO.get(len(self.caminho), {})
        self.prudente, self.proibidas = prudente, proibidas or {}
        self.no_final = False
        self.testes: list[bool] = []   # as salas de teste: venceu ou não
        self.hp_final = 0.0            # a fração de HP com que o grupo venceu

    async def escolher(self, run, estado, uid):
        if not self.prudente:
            return await super().escolher(run, estado, uid)
        quem = estado.combatente(uid)
        personagem = await self.cog._personagem_na_run(run, uid)
        vida = sum(c.hp_atual for c in estado.combatentes) / sum(c.hp_max for c in estado.combatentes)
        passo = self.cog._passo(run)
        ordem = await self.cog._garantir_iniciativa(run, estado)
        vez = (await db.estado_combate(self.conn, run["id"], passo))["vez"]
        ja_agiram = {(a["tipo"], a["alvo_id"]) for a in ordem[:vez]}
        melhor, nota, alvos = None, _golpe(quem) * quem.ataques, None
        for h, _ in await self.cog._habilidades_disponiveis(run, personagem, passo):
            if h.escopo == "incursao" and not self.no_final and vida > 0.5:
                continue   # só volta na próxima incursão: guarda para o fim
            v, em = valor(h, quem, estado, self.tier, personagem, ja_agiram)
            if v > nota:
                melhor, nota, alvos = h, v, em
        if melhor is None:
            return None, []
        if alvos is not None:
            return melhor, alvos
        # O resto segue a bancada: a política dela decide em quem.
        original, politica.escolher = politica.escolher, lambda *_a: melhor
        try:
            return await super().escolher(run, estado, uid)
        finally:
            politica.escolher = original

    async def _descanso_duro(self):
        """O da Longa: três trocas do bot, e o grupo fica com a que mais ajuda."""
        run = await db.buscar_run(self.conn, self.run_id)
        grupo = await self.cog._combatentes(run)
        falta = 100 * sum(c.hp_max - c.hp_atual for c in grupo) / sum(c.hp_max for c in grupo)
        sujos = sum(bool(consequencias.a_limpar(m, (condicoes.DEBUFF,)))
                    for m in (await db.condicoes_da_run(self.conn, self.run_id)).values())

        def nota(t):
            # ponytail: pesos de cabeça, em % de HP; medir se a Longa virar o foco.
            return (min(falta, t.cura_pct) - 15 * t.exaustao + 10 * t.buff
                    + 5 * sujos * t.limpa_debuffs)
        await self.cog._resolver_descanso_duro(
            run, self.cog.passo_atual, max(consequencias.trocas_oferecidas(), key=nota))

    async def _descansar(self):
        """O descanso normal: metade do HP, e cada um tira uma condição sua."""
        await db.contar_descanso(self.conn, self.run_id)
        grupo = await self.cog._combatentes(await db.buscar_run(self.conn, self.run_id))
        motor.aplicar_descanso(grupo)
        await db.definir_hp_varios(self.conn, self.run_id, {c.user_id: c.hp_atual for c in grupo})
        for uid, minhas in (await db.condicoes_da_run(self.conn, self.run_id)).items():
            saem = (consequencias.a_limpar(minhas, (condicoes.EXAUSTAO,))
                    or consequencias.a_limpar(minhas, (condicoes.DEBUFF,)))
            if saem:
                await db.reduzir_condicao(self.conn, self.run_id, uid, saem[0])

    async def _quem_age(self, estado, ja_tentou):
        """De quem é a vez, e antes dele quem foi levantado depois da própria.

        A vez perdida no chão não é gasta (`_avancar`): curado na mesma rodada, age.
        """
        passo = self.cog._passo(self.run)
        ordem = await self.cog._garantir_iniciativa(self.run, estado)
        vez = (await db.estado_combate(self.conn, self.run_id, passo))["vez"]
        for posicao in ordem[:vez]:
            uid = posicao["alvo_id"]
            quem = estado.combatente(uid) if posicao["tipo"] == motor.PERSONAGEM else None
            if (quem is None or quem.caido or quem.atordoado or quem.e_invocacao
                    or (estado.rodada, uid) in ja_tentou):
                continue
            if not await db.acao_do_turno(self.conn, self.run_id, passo, estado.rodada, uid):
                ja_tentou.add((estado.rodada, uid))
                return uid
        return await self.cog._de_quem_e_a_vez(self.run, estado)

    async def _lutar(self, monstros) -> float:
        """Um combate no passo atual. Devolve a fração vencida: 1.0 é vitória."""
        self.cog.final = None
        self.sala.monstros = list(monstros)
        await db.atualizar_run(self.conn, self.run_id, status="em_sala", sala_atual="OBJ")
        self.run = await db.buscar_run(self.conn, self.run_id)
        await self.cog._abrir_combate(self.run, self.sala)
        ja_tentou: set = set()
        while self.cog.final is None and not self.cog.limite_atingido:
            self.run = await db.buscar_run(self.conn, self.run_id)
            estado = await self.cog._estado_combate(self.run, self.sala)
            uid = await self._quem_age(estado, ja_tentou)
            if uid is None:
                await self.cog._avancar(self.run, self.sala)
            else:
                h, alvos = await self.escolher(self.run, estado, uid)
                await self.agir(uid, h.id if h else None, alvos)
        estado = self.cog.final or await self.cog._estado_combate(self.run, self.sala)
        if not estado.inimigos_derrotados:
            total = sum(i.hp_max for i in estado.inimigos)
            return 1 - sum(max(0, i.hp_atual) for i in estado.inimigos) / total
        # A mesma ordem de `_apos_combate_vencido`: quem estourou sai antes de decair.
        await self.cog._expulsar_estourados(self.run)
        await db.decair_condicoes(self.conn, self.run_id)
        return 1.0

    async def _encarar(self, sala) -> float:
        """A sala de teste, como em `Salas.rolar`: um rola por vez, até o alvo."""
        # Relida: o descanso muda a chave de recarga de quem socorre o teste.
        self.run = await db.buscar_run(self.conn, self.run_id)
        de_pe = await db.participantes_de_pe(self.conn, self.run_id)
        ordem = aleatorio.gerador(None, padrao=random).sample(de_pe, len(de_pe))
        resolucao = motor.ResolucaoSala(sala, [], len(de_pe))
        for uid in ordem:
            ficha = await db.personagem_da_run(self.conn, self.run_id, uid)
            ficha["user_id"] = uid
            r = motor.testar(ficha, sala, saldo=await self.cog._saldo(self.run, uid), tier=self.tier)
            await self.cog._socorrer_o_teste(self.run, r)
            resolucao.resultados.append(r)
            if resolucao.encerrada:
                break
        self.testes.append(resolucao.superada)
        desfecho = await self.cog._consequencias_da_sala(self.run, sala, resolucao)
        await self.cog._expulsar_estourados(self.run)
        if desfecho.mimicos:
            return await self._lutar(emboscada_de(sala, self.tier).monstros)
        return 1.0

    async def _parada(self, sala) -> float:
        if not await db.participantes_de_pe(self.conn, self.run_id):
            return 0.0   # a armadilha derrubou o último: ninguém abre a porta
        if sala.e_combate:
            return await self._lutar(sala.monstros_do_tier(self.tier))
        return await self._encarar(sala)

    async def atravessar(self, rng) -> float:
        """A fração da incursão vencida: 1.0 é o objetivo cumprido."""
        with aleatorio.usar(rng):
            await self.iniciar(abrir=False)
            self.cog.proibidas = self.proibidas
            paradas = list(self.caminho)
            for parada in sorted(self.descansos):
                paradas.insert(parada - 1, None)
            feito = 0.0
            for passo, sala in enumerate([*paradas, self.sala], 1):
                self.cog.passo_atual = passo
                self.no_final = sala is self.sala
                if sala is None:
                    duro = self.descansos[passo] == I.DESCANSO_DURO
                    await (self._descanso_duro() if duro else self._descansar())
                    continue
                parte = (await self._parada(sala) if not self.no_final
                         else await self._objetivo())
                feito += parte
                if parte < 1:
                    break
            else:
                gente = await db.personagens_da_run(self.conn, self.run_id)
                # Quem saiu no caminho conta como zero: o divisor é quem entrou.
                self.hp_final = sum(max(0, p["hp_atual"]) for p in gente) / self.hp_inicial
            await self.conn.execute("DELETE FROM runs WHERE id = ?", (self.run_id,))
            await self.conn.commit()
            return feito / (len(self.caminho) + 1)

    async def _objetivo(self) -> float:
        if not await db.participantes_de_pe(self.conn, self.run_id):
            return 0.0
        return await self._lutar(self.monstros)


def _progresso(sala, fichas, tier) -> float:
    """O quanto o grupo espera avançar na sala, sobre o que ela pede."""
    cd, total = sala.cd_efetiva(tier), 0.0
    for f in fichas:
        _p, bonus = motor.melhor_pericia(
            sala.pericias, classes.numeros(f.classe, f.nivel), list(f.pericias), None,
            classes.efeitos(f.classe, f.nivel, f.escolhas))
        total += sum(max(0, d20 + bonus - cd) for d20 in range(1, 21)) / 20
    return total / max(1, sala.alvo_progresso or 1)


def escolher_porta(portas, fichas, tier):
    """O voto de quem quer ganhar: a sala de teste em que o grupo é melhor."""
    testes = [s for s in portas if not s.e_combate]
    return max(testes, key=lambda s: _progresso(s, fichas, tier)) if testes else portas[0]


def tracar_caminho(incursao, banco, fichas, rng) -> list:
    """As salas que este grupo atravessa: três portas por passo, e uma escolhida."""
    salas = {s.id: s for s in incursao.filtro.aplicar(I.salas_sorteaveis(banco))}
    caminho: list = []
    for _ in range(incursao.passos):
        portas = motor.sortear_passo(list(salas.values()), [s.id for s in caminho], rng=rng)
        caminho.append(escolher_porta([salas[i] for i in portas], fichas, incursao.tier))
    return caminho


# --------------------------------------------------------- quem é sorteado
def decisoes(classe: str, tier: int) -> list:
    """As decisões com opções fechadas que esta ficha tem, na ordem dos tiers."""
    return [h for t, hs in sorted(classes.CLASSES[classe].habilidades.items()) if t <= tier
            for h in hs if (h.escolha or {}).get("tipo") == "opcao"]


def sortear_ficha(classe: str, tier: int, rng, fixas: dict | None = None) -> Ficha:
    """Escolhas ao acaso, menos as de `fixas`: é o que mede uma opção contra a outra."""
    feitas: dict = {}
    for h in decisoes(classe, tier):
        if h.exige_escolha and feitas.get(h.exige_escolha[0]) != h.exige_escolha[1]:
            continue
        ids = [o["id"] for o in classes.opcoes_disponiveis(h, feitas)
               if _alcancavel(classe, o, feitas)]
        fixa = (fixas or {}).get(h.id)
        feitas[h.id] = fixa if fixa in ids else rng.choice(ids)
    # As perícias, ao acaso: a cota da classe, e o que as escolhas dão por cima.
    nivel = rules.nivel_do_tier(tier)
    treinadas = rng.sample(sorted(rules.PERICIAS), classes.numeros(classe, nivel).pericias)
    for _t, h in classes.habilidades(classe, nivel, feitas):
        forma = h.escolha or {}
        if forma.get("tipo") == "pericias":
            de = (treinadas if forma["entre"] == "proficientes"
                  else [p for p in sorted(rules.PERICIAS) if p not in treinadas])
            feitas[h.id] = rng.sample(de, min(forma["quantidade"], len(de)))
    ficha = Ficha(classe, nivel, feitas, pericias=tuple(treinadas))
    ficha.escolhas = feitas   # sem as automáticas: elas abririam o que não se escolheu
    return ficha


def _alcancavel(classe, opcao, feitas) -> bool:
    """O Mystic Arcanum só vale uma magia que o bruxo NÃO pegou antes."""
    return opcao.get("destrava") not in set(feitas.values()) if opcao.get("destrava") else True
