"""O mago: a tabela de d6, a forma fixa das classes (ativa nos tiers ímpares,
passiva nos pares) e as magias — a que sempre acerta, a que apaga a sala, a que
tira o grupo de alcance e a que faz o save escapar inteiro."""
from __future__ import annotations

import asyncio
import collections
import random
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from src import (  # noqa: E402
    aleatorio,
    ameaca,
    ameaca,
    classes as cl,
    habilidades as H,
    config,
    database as db,
    motor,
)
from src.cogs.incursao import Incursoes  # noqa: E402
from fakes import (  # noqa: E402
    leu,
    CANAL,
    GUILD,
    INDEFESO,
    JOGADORES,
    FakeBot,
    FakeCanal,
    FakeInteraction,
    criar_grupo,
    montar_conteudo,
    salas_sem_combate,
)

_ABERTAS = []

SACO = {**INDEFESO, "hp": 500, "ataque": 1, "dano": "1d1"}
# Para medir CONTROLE: uma criatura que bate de verdade (senao o dano evitado
# e zero) e que nao resiste a SAB (senao o save decide o caso, e nao a regra).
BRUTAMONTES = {
    "nome": "Brutamontes", "ca": 13, "ataque": 7, "dano": "2d8+4", "hp": 400,
    "ataques": 2, "saves": "SAB -20",
}

DOC = [
    (15, 13, 4, 3, 5, 5, "1d10"),
    (27, 14, 4, 4, 7, 7, "1d10+2"),
    (39, 15, 5, 4, 8, 8, "2d10+2"),
    (51, 16, 5, 5, 10, 9, "3d10"),
    (63, 17, 6, 5, 11, 11, "3d10"),
]


async def preparar(nivel=9, escolhas=None, quantos=3, monstros=2, monstro=None):
    while _ABERTAS:
        try:
            await _ABERTAS.pop().close()
        except Exception:
            pass
    config.DB_PATH = Path(__file__).resolve().parent / "teste_mago.db"
    config.DB_PATH.unlink(missing_ok=True)
    config.TAMANHO_GRUPO = 5
    conn = await db.conectar()
    _ABERTAS.append(conn)
    await db.criar_schema(conn)
    await criar_grupo(conn, nivel=nivel, classe="mago")
    canal = FakeCanal(CANAL)
    cog = Incursoes(FakeBot(conn, canal))
    incursao, _ = montar_conteudo(
        cog, tamanho="Curta", salas=salas_sem_combate(),
        monstro_objetivo=monstro or SACO, inimigos_objetivo=monstros,
    )
    run_id = await db.criar_run(conn, GUILD, CANAL, incursao.id, JOGADORES[0])
    for user_id in JOGADORES[:quantos]:
        p = await db.personagem_por_nome(conn, GUILD, user_id, f"Heroi{user_id}")
        await db.adicionar_participante(conn, run_id, user_id, p["id"])
        for escolha, opcao in (escolhas or {}).items():
            await db.definir_escolha(conn, p["id"], escolha, opcao)
    await db.inicializar_hp(conn, run_id)
    await db.atualizar_run(
        conn, run_id, status="objetivo", sala_atual="OBJ",
        linha_atual=incursao.passos + 1,
    )
    run = await db.buscar_run(conn, run_id)
    await cog._abrir_combate(run, incursao.objetivo)
    return conn, canal, cog, incursao, await db.buscar_run(conn, run_id)


# ------------------------------------------------------------------- a tabela


def caso_tabela_de_d6():
    mago = cl.CLASSES["mago"]
    campos = ("hp", "ca", "pericias", "bonus_pericia", "bonus_proficiencia",
              "acerto", "dano")
    for i, linha in enumerate(DOC, start=1):
        for campo, esperado in zip(campos, linha):
            assert getattr(mago.tiers[i], campo) == esperado, (i, campo)

    # O HP segue o padrao exato por dado de vida: d12 sobe 20, d10 sobe 18,
    # d8 sobe 14. O d6 sobe 12.
    saltos = {
        mago.tiers[t + 1].hp - mago.tiers[t].hp for t in range(1, 5)
    }
    assert saltos == {12}, saltos
    assert {
        cl.CLASSES["barbaro"].tiers[2].hp - cl.CLASSES["barbaro"].tiers[1].hp
    } == {20}, "o barbaro de d12 sobe 20"

    # E a CA e a mais baixa do jogo em todo tier — SALVO O BARDO, que desceu
    # por baixo dele no tier 4 e no 5 quando o grupo pediu CA 15/16 para ele.
    # O principio continua valendo para o resto da ficha: o mago nao veste
    # armadura, entao ninguem que veste pode estar abaixo dele.
    for t in range(1, 6):
        abaixo = [
            cid for cid, c in cl.CLASSES.items()
            if c.tiers[t].ca < mago.tiers[t].ca
        ]
        assert abaixo in ([], ["bardo"]), (t, abaixo)
    assert mago.saves == ("CON", "INT")
    print("  d6 sobe 12 por tier, e a CA e a pior do jogo: ok")


def caso_forma_das_classes():
    """A forma combinada: ativa nos tiers ímpares, passiva nos pares."""
    mago = cl.CLASSES["mago"]
    for t in (1, 3, 5):
        escolhas = [h for h in mago.habilidades[t] if h.tipo == cl.ESCOLHA]
        assert len(escolhas) == 1, f"T{t} tem de ter uma escolha"
        opcoes = escolhas[0].escolha["opcoes"]
        assert len(opcoes) == 3, f"T{t}: tres magias, nao {len(opcoes)}"
        # e cada opcao destrava uma ativa
        destravadas = {
            h.exige_escolha[1] for h in mago.habilidades[t] if h.exige_escolha
        }
        assert destravadas == {o["id"] for o in opcoes}, (t, destravadas)
        for h in mago.habilidades[t]:
            if h.exige_escolha:
                assert h.tipo == cl.ATIVA, f"T{t}/{h.nome} devia ser ativa"
    for t in (2, 4):
        assert len(mago.habilidades[t]) == 1, f"T{t} tem uma habilidade so"
        unica = mago.habilidades[t][0]
        assert unica.tipo in (cl.PASSIVA, cl.ESCOLHA), f"T{t} nao e ativa"
        if unica.tipo == cl.PASSIVA:
            # Passiva pura (o Scholar): ja vem com o numero no bolso.
            assert unica.efeito, f"T{t}/{unica.nome} nao soma nada"
            continue
        # Passiva escolhida: cada opcao soma numero, nenhuma destrava ativa.
        for o in unica.escolha["opcoes"]:
            assert o.get("efeito"), f"T{t}/{o['id']} nao soma nada"
    print("  tiers 1/3/5 sao ativa com tres magias; 2/4 sao passiva: ok")


def caso_scholar_e_passiva_nas_seis_de_saber():
    """O T2 do mago não pede clique: ele estudou as seis, e pronto."""
    scholar = cl.CLASSES["mago"].habilidades[2][0]
    assert scholar.id == "scholar" and scholar.tipo == cl.PASSIVA
    # Nada a decidir: o tier 2 nao entra na fila de pendencias.
    pendentes = {h.id for _t, h in cl.escolhas_pendentes("mago", 4, {})}
    assert "scholar" not in pendentes, pendentes

    saber = ["Arcanismo", "História", "Investigação", "Medicina",
             "Natureza", "Religião"]
    efeitos = cl.efeitos("mago", 4, {})
    assert efeitos["bonus_pericia"] == {p: 3 for p in saber}, efeitos

    # E o +3 chega na conta do teste, tanto na treinada como na que falta.
    from src import rules
    numeros = cl.numeros("mago", 4)
    assert rules.mod_pericia("Arcanismo", numeros, ["Arcanismo"], None, efeitos) == (
        numeros.bonus_proficiencia + 3
    )
    assert rules.mod_pericia("Religião", numeros, [], None, efeitos) == (
        numeros.bonus_pericia + 3
    )
    # Fora do saber nao soma nada: ele estudou, nao treinou.
    assert rules.mod_pericia("Atletismo", numeros, [], None, efeitos) == (
        numeros.bonus_pericia
    )
    print("  Scholar soma 3 nas seis de saber, sem clique e sem vazar: ok")


def caso_cantrip_e_o_ataque_basico():
    """O mago não tem arma: a coluna de dano é o cantrip dele."""
    from src.habilidades import media_do_dado
    mago = cl.CLASSES["mago"]
    dados = [mago.tiers[t].dano for t in range(1, 6)]
    assert dados == ["1d10", "1d10+2", "2d10+2", "3d10", "3d10"], dados
    # A curva nunca desce, e o dado e sempre o d10 do cantrip.
    medias = [media_do_dado(d) for d in dados]
    assert medias == sorted(medias), medias
    assert all("d10" in d for d in dados), dados
    # sem Multiattack: o cantrip sai uma vez por rodada
    assert cl.efeitos("mago", 10, {}).get("ataques", 1) == 1
    print(f"  o cantrip vai de {dados[0]} a {dados[-1]} e sai uma vez por rodada: ok")


# --------------------------------------------------------------- as magias


async def caso_magic_missile_sempre_acerta():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_mago_t1": "magic_missile"}
    )
    estado = await cog._estado_combate(run, incursao.objetivo)
    alvo = estado.inimigos[0].indice
    antes = estado.inimigos[0].hp_atual

    inter = FakeInteraction(canal, JOGADORES[0])
    await cog.usar_habilidade(inter, run["id"], "OBJ", "magic_missile", [alvo])
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    levou = antes - estado.inimigo(alvo).hp_atual
    assert 6 <= levou <= 15, levou  # 3d4+3
    # nao ha rolagem de save na linha: os dardos nao se resistem
    assert "vs CD" not in leu(inter), leu(inter)
    print(f"  Magic Missile entra sem save ({levou} de dano): ok")


async def caso_fireball_pega_todos():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_mago_t3": "fireball"}, monstros=3
    )
    estado = await cog._estado_combate(run, incursao.objetivo)
    antes = {i.indice: i.hp_atual for i in estado.inimigos}

    inter = FakeInteraction(canal, JOGADORES[0])
    await cog.usar_habilidade(inter, run["id"], "OBJ", "fireball")
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    for i in estado.inimigos:
        levou = antes[i.indice] - i.hp_atual
        assert levou >= 4, (i.nome, levou)  # 8d6, metade no sucesso
    assert "CD 19" in leu(inter)
    print("  Fireball cobra save de DES de todos, com metade no sucesso: ok")


async def caso_a_bola_de_fogo_e_uma_so():
    """Um dado para a sala: o que muda de criatura para criatura e o save.

    Rolando 8d6 por inimigo, a mesma magia dava um numero para cada um — e
    quanto mais gente na sala, maior a chance de ALGUM levar perto do maximo,
    de modo que a magia rendia mais so por haver mais alvos. Os danos agora
    cabem em dois valores: o cheio de quem falhou e a metade de quem passou.
    """
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_mago_t3": "fireball"}, monstros=3
    )
    estado = await cog._estado_combate(run, incursao.objetivo)
    antes = {i.indice: i.hp_atual for i in estado.inimigos}

    inter = FakeInteraction(canal, JOGADORES[0])
    with aleatorio.usar(random.Random(31)):
        await cog.usar_habilidade(inter, run["id"], "OBJ", "fireball")
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    levados = sorted({antes[i.indice] - i.hp_atual for i in estado.inimigos})
    assert 8 <= levados[-1] <= 48, levados  # 8d6, e ninguem morre: o saco tem 500
    assert len(levados) <= 2, f"um dado, logo no maximo o cheio e a metade: {levados}"
    if len(levados) == 2:
        assert levados[0] == levados[-1] // 2, levados
    print("  a bola de fogo rola um dado para a sala, nao um por inimigo: ok")


async def caso_hold_monster_prende_tres_rodadas():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_mago_t5": "hold_monster"}
    )
    estado = await cog._estado_combate(run, incursao.objetivo)
    alvo = estado.inimigos[0].indice
    inter = FakeInteraction(canal, JOGADORES[0])
    await cog.usar_habilidade(inter, run["id"], "OBJ", "hold_monster", [alvo])
    ligados = await db.efeitos_ativos(conn, run["id"], cog._passo(run), 0)
    presos = [
        l for l in ligados
        if l["alvo_tipo"] == "inimigo" and l["efeito"] == "atordoado"
    ]
    if presos:
        assert presos[0]["expira"] - estado.rodada - await _agiu_antes(conn, run, cog, alvo) == 3, presos[0]
    else:
        assert "resistiu" in leu(inter), leu(inter)
    print("  Hold Monster prende por tres rodadas quando pega: ok")


async def _agiu_antes(conn, run, cog, alvo) -> bool:
    """A criatura joga antes de quem lançou: a vez desta rodada ela já teve."""
    ordem = [(a["tipo"], a["alvo_id"])
             for a in await db.iniciativa(conn, run["id"], cog._passo(run))]
    return ordem.index(("inimigo", alvo)) < ordem.index(("personagem", JOGADORES[0]))


async def caso_quem_ja_agiu_perde_a_proxima():
    """O controle tira as vezes que promete, tenha a criatura agido ou não."""
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_mago_t5": "hold_monster"},
        monstro=BRUTAMONTES, monstros=1,
    )
    passo = cog._passo(run)
    estado = await cog._estado_combate(run, incursao.objetivo)
    fila = len(await db.iniciativa(conn, run["id"], passo))
    for vez, prazo in ((0, 3), (fila, 4)):
        await db.definir_vez(conn, run["id"], passo, vez)
        await cog._resolver_habilidade(
            run, estado, JOGADORES[0], H.POR_ID["hold_monster"], [0]
        )
        preso = (await cog._prisoes(run, estado))[0]
        assert preso - estado.rodada == prazo, (vez, preso, estado.rodada)
    print("  quem ja agiu perde as proximas tres vezes, e nao duas: ok")


async def caso_prender_chama_atencao_sem_dano():
    """Prender vale o dano que a criatura NAO vai dar — sem machucar ninguem.

    E o ponto de a regua ser "HP movido" e nao "dano feito": o Hold Monster
    nao tira um ponto de HP de ninguem, e ainda assim devolve ao grupo o HP
    de tres rodadas de criatura. Chamar atencao por isso e o mesmo que chamar
    por ter curado o mesmo tanto.
    """
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_mago_t5": "hold_monster"},
        monstro=BRUTAMONTES, monstros=1,
    )
    passo = cog._passo(run)
    dono = JOGADORES[0]
    estado = await cog._estado_combate(run, incursao.objetivo)
    assert estado.rodada == 1
    hp_antes = estado.inimigos[0].hp_atual
    bicho = estado.inimigos[0]
    ca = cog._ca_que_a_criatura_enfrenta(estado)
    pote = sum(c.hp_max for c in estado.combatentes if not c.e_invocacao)

    alvo = estado.inimigos[0].indice
    inter = FakeInteraction(canal, dono)
    await cog.usar_habilidade(inter, run["id"], "OBJ", "hold_monster", [alvo])

    atual = await db.buscar_run(conn, run["id"])
    estado = await cog._estado_combate(atual, incursao.objetivo)
    presos = [
        e for e in await db.efeitos_ativos(conn, run["id"], passo, 0)
        if e["alvo_tipo"] == "inimigo" and e["efeito"] == "atordoado"
    ]
    assert presos, f"o Brutamontes tinha de falhar o save: {leu(inter)}"
    rodadas = presos[0]["expira"] - 1 - await _agiu_antes(conn, run, cog, alvo)
    assert rodadas == 3, presos[0]

    # Nenhum HP saiu de lugar nenhum: so o controle pode ter gerado ameaca.
    assert estado.inimigos[0].hp_atual == hp_antes, "o Hold Monster nao faz dano"

    conta = sum(
        (e["valor"] or {}).get("ameaca", 0)
        for e in await db.efeitos_ativos(conn, run["id"], passo, 0)
        if e["alvo_id"] == dono and e["efeito"] == ameaca.efeito_da_rodada(1)
    )
    evitado = rodadas * motor.media_por_rodada(bicho, ca)
    esperado = ameaca.pontos_do_hp(evitado=round(evitado), hp_do_grupo=pote)
    assert esperado > 0, (evitado, pote)
    assert abs(conta - esperado) <= 1, (conta, esperado, evitado, pote)
    print(f"  prender tres rodadas de criatura rende {conta} de ameaca, "
          f"sem dano nenhum: ok")


async def caso_fly_protege_tres():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_mago_t3": "fly"}
    )
    # Fly pede alvo, como a cura: o jogador escolhe quem sobe.
    inter = FakeInteraction(canal, JOGADORES[0])
    await cog.usar_habilidade(
        inter, run["id"], "OBJ", "fly", list(JOGADORES[:3])
    )
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    voando = [c for c in estado.vivos if c.reducao_dano]
    assert len(voando) == 3, [c.nome for c in estado.vivos]
    # O fator sai da propria habilidade: o caso afirma que ele CHEGA no
    # combatente, nao qual e o numero dele neste mes.
    esperado = H.POR_ID["fly"].acao["efeitos"]["reducao_dano"]
    for c in voando:
        assert c.reducao_dano == esperado, (c.nome, c.reducao_dano, esperado)
    print(f"  Fly corta {esperado:.0%} do dano em tres: ok")


def caso_o_fator_reduz_sem_zerar():
    """Com o fator ele é raramente alvo, mas não imune — e o sorteio comprova."""
    rng = random.Random(4)
    tanque = motor.Combatente(1, "Tanque", 15, 5, "1d8", 100, 100, ameaca=6)
    mago = motor.Combatente(2, "Mago", 13, 5, "1d8", 60, 60, ameaca=2)
    sem_voar = ameaca.porcentagens([6, 2])[1]
    mago.ameaca_fator = 0.2
    inimigo = motor.Inimigo(0, "Bicho", 12, 4, "1d4", 50, 50)
    estado = motor.EstadoCombate([inimigo], 1, [tanque, mago])
    n = 20000
    conta = collections.Counter(
        motor.sortear_alvo(estado, rng).nome for _ in range(n)
    )
    fatia = conta["Mago"] / n * 100
    esperado = ameaca.porcentagens([6, 2], [1.0, 0.2])[1]
    assert abs(fatia - esperado) < 1.0, (fatia, esperado)
    # cortou de verdade, e nao virou imunidade
    assert fatia < sem_voar / 3, (fatia, sem_voar)
    assert conta["Mago"] > 0, "o mago nao fica imune"
    print(f"  com o fator ele leva {fatia:.1f}% (sem, {sem_voar:.0f}%): ok")


# ---------------------------------------------------------- as duas passivas


async def caso_escudo_arcano_entra_no_combate():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"tradicao_arcana": "escudo_arcano"}
    )
    estado = await cog._estado_combate(run, incursao.objetivo)
    # 2 por tier, e o grupo esta no tier 5
    for c in estado.vivos:
        assert c.thp == 10, (c.nome, c.thp)

    # E NAO empilha. `ganhar_thp` soma em vez de substituir — e correto, e a
    # regra do xama —, e o escudo morava no remontador de estado, que roda a
    # cada clique: cada leitura somava 10 de novo, e o THP e gravado. Agora
    # ele e aplicado uma vez, ao abrir o combate.
    for _ in range(4):
        outra = await cog._estado_combate(
            await db.buscar_run(conn, run["id"]), incursao.objetivo
        )
        for c in outra.vivos:
            assert c.thp == 10, (c.nome, c.thp)
    print("  Escudo Arcano abre o combate com 10 de THP, uma vez: ok")


async def caso_sabedoria_arcana_pega_o_grupo():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"tradicao_arcana": "sabedoria_arcana"}
    )
    estado = await cog._estado_combate(run, incursao.objetivo)
    base = cl.saves("mago", 9)
    for c in estado.vivos:
        for atributo, valor in base.items():
            assert c.saves[atributo] == valor + 2, (c.nome, atributo, c.saves)
    print("  Sabedoria Arcana da +2 em todo save do grupo inteiro: ok")


def caso_evocacao_potente_usa_o_dano_bonus():
    efeitos = cl.efeitos("mago", 9, {"tradicao_arcana": "evocacao_potente"})
    assert efeitos["dano_bonus"] == "1d8"
    print("  Evocacao Potente entra pelo dano_bonus que o motor ja le: ok")


# ------------------------------------------------------- o Circle of Power


def caso_save_anula_tira_a_metade():
    """Passar no save passa a escapar inteiro, em vez de levar metade."""
    class Sopro:
        nome, save, cd, dano, metade = "Sopro", "DES", 1, "10d6", True
        atordoa, save_repete, debuff = 0, False, ()

    inimigo = motor.Inimigo(0, "Dragao", 18, 10, "2d10", 200, 200)
    # CD 1: o alvo sempre passa
    normal = motor.Combatente(1, "Normal", 15, 5, "1d8", 200, 200)
    protegido = motor.Combatente(2, "Protegido", 15, 5, "1d8", 200, 200)
    protegido.save_anula = True

    com_metade = motor.impor_save(inimigo, Sopro(), normal, random.Random(1))
    sem_metade = motor.impor_save(inimigo, Sopro(), protegido, random.Random(1))
    assert com_metade.escapou and sem_metade.escapou, "os dois passam no save"
    assert com_metade.dano > 0, "quem nao tem o circulo leva metade"
    assert sem_metade.dano == 0, "quem tem escapa inteiro"
    print(f"  Circle of Power: passar leva 0 em vez de {com_metade.dano}: ok")


async def caso_circle_of_power_liga_no_grupo():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_mago_t5": "circle_of_power"}
    )
    inter = FakeInteraction(canal, JOGADORES[0])
    await cog.usar_habilidade(inter, run["id"], "OBJ", "circle_of_power")
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    for c in estado.vivos:
        assert c.vantagem, f"{c.nome} devia rolar os saves com vantagem"
        assert c.save_anula, f"{c.nome} devia escapar inteiro ao passar"
    print("  Circle of Power liga vantagem e escape inteiro no grupo: ok")


async def main():
    try:
        caso_tabela_de_d6()
        caso_forma_das_classes()
        caso_scholar_e_passiva_nas_seis_de_saber()
        caso_cantrip_e_o_ataque_basico()
        await caso_magic_missile_sempre_acerta()
        await caso_fireball_pega_todos()
        await caso_a_bola_de_fogo_e_uma_so()
        await caso_hold_monster_prende_tres_rodadas()
        await caso_quem_ja_agiu_perde_a_proxima()
        await caso_prender_chama_atencao_sem_dano()
        await caso_fly_protege_tres()
        caso_o_fator_reduz_sem_zerar()
        await caso_escudo_arcano_entra_no_combate()
        await caso_sabedoria_arcana_pega_o_grupo()
        caso_evocacao_potente_usa_o_dano_bonus()
        caso_save_anula_tira_a_metade()
        await caso_circle_of_power_liga_no_grupo()
    finally:
        for conn in _ABERTAS:
            try:
                await conn.close()
            except Exception:
                pass
        (Path(__file__).resolve().parent / "teste_mago.db").unlink(missing_ok=True)


asyncio.run(main())
print("TESTES DO MAGO PASSARAM")
