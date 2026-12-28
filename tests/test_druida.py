"""O druida: o único com um trade de verdade — fora da forma é o pior atacante
do jogo, virado bicho bate como um marcial, e enquanto está virado não conjura.
Mais o bichinho, o bando conjurado e a esfera que ninguém atravessa."""
from __future__ import annotations

import asyncio
import collections
import random
import sys
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from src import ameaca, classes as cl, config, database as db, motor  # noqa: E402
from src.cogs.incursao import Incursoes  # noqa: E402
from src.habilidades import media_do_dado  # noqa: E402
from tools.simulacao.execucao import Bancada, Ficha  # noqa: E402
from src.incursoes import Monstro  # noqa: E402
from fakes import (  # noqa: E402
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

DOC = [
    (19, 15, 4, 3, 5, 5, "1d8"),
    (31, 16, 4, 4, 7, 7, "1d8"),
    (45, 17, 5, 4, 8, 8, "2d8"),
    (59, 18, 5, 5, 10, 9, "2d8"),
    (73, 19, 6, 5, 11, 11, "2d8"),
]


async def preparar(nivel=9, escolhas=None, quantos=3, monstros=2):
    while _ABERTAS:
        try:
            await _ABERTAS.pop().close()
        except Exception:
            pass
    config.DB_PATH = Path(__file__).resolve().parent / "teste_druida.db"
    config.DB_PATH.unlink(missing_ok=True)
    config.TAMANHO_GRUPO = 5
    conn = await db.conectar()
    _ABERTAS.append(conn)
    await db.criar_schema(conn)
    await criar_grupo(conn, nivel=nivel, classe="druida")
    canal = FakeCanal(CANAL)
    cog = Incursoes(FakeBot(conn, canal))
    incursao, _ = montar_conteudo(
        cog, tamanho="Curta", salas=salas_sem_combate(),
        monstro_objetivo=SACO, inimigos_objetivo=monstros,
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


def _formas():
    return {
        h.id: h.acao
        for lista in cl.CLASSES["druida"].habilidades.values()
        for h in lista
        if (h.acao or {}).get("tipo") == "forma"
    }


# ------------------------------------------------------------------- a tabela


def caso_tabela_e_o_trade():
    druida = cl.CLASSES["druida"]
    campos = ("hp", "ca", "pericias", "bonus_pericia", "bonus_proficiencia",
              "acerto", "dano")
    for i, linha in enumerate(DOC, start=1):
        for campo, esperado in zip(campos, linha):
            assert getattr(druida.tiers[i], campo) == esperado, (i, campo)

    # fora da forma ele e o pior atacante do jogo, empatado com o clerigo
    base = media_do_dado(druida.tiers[5].dano)
    piores = sorted(
        media_do_dado(c.tiers[5].dano) * cl.efeitos(cid, 10, {}).get("ataques", 1)
        for cid, c in cl.CLASSES.items()
    )
    assert base == piores[0], f"o druida base deveria ser o pior, nao {base}"
    print(f"  d8, CA 15-19, e o pior dano base do jogo ({base:.0f}/rodada): ok")


def caso_a_forma_dobra_o_dano_e_escala():
    """Dado fixo quebraria o tier 1 ou seria inútil no 5 — então escala."""
    druida = cl.CLASSES["druida"]
    formas = _formas()
    assert set(formas) == {"forma_urso", "forma_lobo", "forma_aranha"}
    for fid, acao in formas.items():
        assert set(acao["dano"]) == {1, 2, 3, 4, 5, 6}, (fid, acao["dano"])
        anterior = 0.0
        for t in range(1, 7):
            base = media_do_dado(druida.tiers[t].dano)
            na_forma = media_do_dado(acao["dano"][t]) * acao.get("ataques", 1)
            assert na_forma > base, f"{fid} T{t}: a forma tem de valer a pena"
            assert na_forma >= anterior, f"{fid} T{t}: a forma nunca piora"
            anterior = na_forma
    # e no topo ela chega ao nivel de um marcial medio, nao acima
    melhor = max(
        media_do_dado(a["dano"][5]) * a.get("ataques", 1) for a in formas.values()
    )
    patrulheiro = media_do_dado(cl.CLASSES["patrulheiro"].tiers[5].dano) * 2
    assert melhor <= patrulheiro, (melhor, patrulheiro)
    print(f"  a forma vai de 6,5 a {melhor:.0f} e nao passa do patrulheiro: ok")


def caso_forma_das_classes():
    druida = cl.CLASSES["druida"]
    for t in (1, 3, 5):
        escolha = [h for h in druida.habilidades[t] if h.tipo == cl.ESCOLHA]
        assert len(escolha) == 1 and len(escolha[0].escolha["opcoes"]) == 3, t
    for t in (2, 4):
        assert len([h for h in druida.habilidades[t] if h.tipo == cl.ESCOLHA]) == 1, t
    print("  tiers 1/3/5 com tres opcoes; 2/4 com a passiva: ok")


# ------------------------------------------------------------- o Wild Shape


async def caso_urso_troca_o_corpo():
    conn, canal, cog, incursao, run = await preparar(escolhas={"forma_t1": "urso"})
    estado = await cog._estado_combate(run, incursao.objetivo)
    antes = estado.combatente(JOGADORES[0])
    assert antes.dano_arma == "2d8", antes.dano_arma
    assert not antes.forma

    inter = FakeInteraction(canal, JOGADORES[0])
    with patch.object(motor, "rolar_d20", return_value=10):
        await cog.usar_habilidade(inter, run["id"], "OBJ", "forma_urso")
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    urso = estado.combatente(JOGADORES[0])
    # o dado de arma e SUBSTITUIDO, nao somado: e a forma que bate
    assert urso.dano_arma == "2d10+5", urso.dano_arma
    assert urso.forma == "Urso"
    assert urso.ca_extra == 3, urso.ca_extra
    # e a vida temporaria e o corpo da besta: 3 por tier, no tier 5
    assert urso.thp == 15, urso.thp
    assert urso.ameaca_extra == 4, urso.ameaca_extra
    ataques = await db.ataques_da_rodada(conn, run["id"], cog._passo(run), 1)
    assert len(ataques) == 1 and ataques[0]["dano"] >= 7, ataques
    await db.atualizar_rodada(conn, run["id"], cog._passo(run), 5)
    expirado = await cog._estado_combate(await db.buscar_run(conn, run["id"]), incursao.objetivo)
    assert expirado.combatente(JOGADORES[0]).ameaca_extra == 0
    assert not expirado.combatente(JOGADORES[0]).forma
    print("  o urso ataca ao entrar e ganha CA, THP e +4 de ameaca por 3 rodadas: ok")


async def caso_lobo_morde_duas_vezes():
    conn, canal, cog, incursao, run = await preparar(escolhas={"forma_t1": "lobo"})
    inter = FakeInteraction(canal, JOGADORES[0])
    await cog.usar_habilidade(inter, run["id"], "OBJ", "forma_lobo")
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    lobo = estado.combatente(JOGADORES[0])
    assert lobo.ataques == 2, lobo.ataques
    assert lobo.dano_arma == "1d10+4" and lobo.ca_extra == 0
    assert lobo.thp == 10, lobo.thp  # 2 por tier
    ataques = await db.ataques_da_rodada(conn, run["id"], cog._passo(run), 1)
    assert len(ataques) == 2, ataques
    print("  o lobo morde duas vezes, sem CA extra e com menos THP: ok")


async def caso_forma_lunar_dobra_o_thp():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"forma_t1": "urso", "natureza_t4": "forma_lunar"}
    )
    inter = FakeInteraction(canal, JOGADORES[0])
    await cog.usar_habilidade(inter, run["id"], "OBJ", "forma_urso")
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    assert estado.combatente(JOGADORES[0]).thp == 30, "15 dobra para 30"
    print("  Forma Lunar dobra o corpo que a forma empresta (15 -> 30): ok")


async def caso_aranha_envenena_quem_acerta():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"forma_t1": "aranha"}, monstros=1
    )
    inter = FakeInteraction(canal, JOGADORES[0])
    with patch.object(motor, "rolar_d20", return_value=10):
        await cog.usar_habilidade(inter, run["id"], "OBJ", "forma_aranha")
    run = await db.buscar_run(conn, run["id"])
    estado = await cog._estado_combate(run, incursao.objetivo)
    aranha = estado.combatente(JOGADORES[0])
    assert aranha.veneno_no_golpe == 2, aranha.veneno_no_golpe
    assert estado.inimigos[0].penalidade_ataque == 2, "a primeira mordida ja envenena"

    # A forma continua valendo para os ataques da rodada seguinte.
    await db.atualizar_rodada(conn, run["id"], cog._passo(run), estado.rodada + 1)
    run = await db.buscar_run(conn, run["id"])
    estado = await cog._estado_combate(run, incursao.objetivo)
    assert estado.combatente(JOGADORES[0]).veneno_no_golpe == 2, "a forma durou"

    # O saco de pancada tem CA 1, mas o 1 natural erra sempre: morde ate
    # acertar, uma vez por rodada, como os outros testes fazem.
    alvo = estado.inimigos[0].indice
    for _ in range(8):
        inter = FakeInteraction(canal, JOGADORES[0])
        await cog.atacar(inter, run["id"], "OBJ", alvo)
        run = await db.buscar_run(conn, run["id"])
        estado = await cog._estado_combate(run, incursao.objetivo)
        inimigo = estado.inimigo(alvo)
        if inimigo.penalidade_ataque == 2:
            break
        await db.atualizar_rodada(conn, run["id"], cog._passo(run),
                                  estado.rodada + 1)
        run = await db.buscar_run(conn, run["id"])
        estado = await cog._estado_combate(run, incursao.objetivo)
    assert inimigo.penalidade_ataque == 2, inimigo.penalidade_ataque
    # e a penalidade chega na rolagem de verdade
    golpe = motor.contra_atacar(
        inimigo, motor.Combatente(1, "X", 99, 0, "1d1", 50, 50)
    )
    assert golpe.bonus == inimigo.ataque - 2, golpe.bonus
    print("  a mordida da aranha tira 2 do ataque de quem ela acerta: ok")


# ----------------------------------------------------------- o bichinho


async def caso_bichinho_cura_o_grupo_uma_vez_ao_abrir():
    """O bicho lambe as feridas do GRUPO, uma vez, quando o combate abre.

    Duas coisas estavam erradas. A cura cuidava so de quem tinha a
    habilidade, e a intencao era o grupo. E ela morava em `_combatentes`, o
    remontador de estado, que roda a cada clique e a cada redesenho do painel
    — entao era reaplicada sem fim: nao acumulava no banco, mas era recolocada
    em cima do HP gravado toda vez, e o druida tinha +9 permanente que voltava
    depois de cada golpe recebido.

    Agora ela acontece em `_abrir_combate`, uma vez, e vai para o BANCO.
    """
    # O bichinho e de UM so. Com os tres tendo a habilidade, "cura so quem
    # tem" e "cura o grupo" dariam o mesmo resultado, e o caso nao provaria
    # qual das duas o codigo faz.
    conn, canal, cog, incursao, run = await preparar(quantos=3)
    dono = JOGADORES[0]
    ficha = await db.personagem_por_nome(conn, GUILD, dono, f"Heroi{dono}")
    await db.definir_escolha(conn, ficha["id"], "bichinho_t2", "bichinho_curandeiro")
    for user_id in JOGADORES[1:3]:
        outra = await db.personagem_por_nome(conn, GUILD, user_id, f"Heroi{user_id}")
        assert not ((outra.get("efeitos") or {}).get("bichinho_cura")), user_id

    # O combate que `preparar` abriu nao serve: o grupo estava inteiro, e
    # cura em quem esta cheio nao aparece. Fere todos e abre outro passo.
    for user_id in JOGADORES[:3]:
        await db.definir_hp(conn, run["id"], user_id, 20)
    await db.atualizar_run(conn, run["id"], linha_atual=incursao.passos + 2)
    run = await db.buscar_run(conn, run["id"])
    await cog._abrir_combate(run, incursao.objetivo)
    run = await db.buscar_run(conn, run["id"])

    # 3 por tier, no tier 5: 15 de cura, em TODO o grupo, e gravada.
    no_banco = await db.hp_dos_participantes(conn, run["id"])
    for user_id in JOGADORES[:3]:
        assert no_banco[user_id] == 35, (user_id, no_banco[user_id])

    # E nao volta: remontar o estado quantas vezes for nao cura de novo.
    for _ in range(4):
        estado = await cog._estado_combate(
            await db.buscar_run(conn, run["id"]), incursao.objetivo
        )
        for user_id in JOGADORES[:3]:
            assert estado.combatente(user_id).hp_atual == 35, (
                user_id, estado.combatente(user_id).hp_atual
            )
    depois = await db.hp_dos_participantes(conn, run["id"])
    assert depois == no_banco, (no_banco, depois)

    print("  o bichinho lambe 15 do grupo inteiro, uma vez e sem voltar: ok")


def caso_as_outras_duas_opcoes_do_bichinho():
    morde = cl.efeitos("druida", 9, {"bichinho_t2": "bichinho_mordedor"})
    assert morde["dano_extra"] == 2
    vigia = cl.efeitos("druida", 9, {"bichinho_t2": "bichinho_vigilante"})
    assert vigia["bonus_teste"] == 3
    print("  morde junto soma dano, avisa do perigo soma no teste: ok")


# --------------------------------------------------------------- as magias


async def caso_aura_of_vitality_regenera_o_grupo():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_druida_t3": "aura_of_vitality"}
    )
    for uid in JOGADORES[:3]:
        await db.definir_hp(conn, run["id"], uid, 30)
    inter = FakeInteraction(canal, JOGADORES[0])
    await cog.usar_habilidade(inter, run["id"], "OBJ", "aura_of_vitality")
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    for c in estado.vivos:
        assert c.cura_por_turno == 0.1, (c.nome, c.cura_por_turno)
    print("  Aura of Vitality liga 10% de regeneracao por rodada no grupo: ok")


async def caso_conjure_animals_traz_o_bando():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_druida_t3": "conjure_animals"}
    )
    inter = FakeInteraction(canal, JOGADORES[0])
    await cog.usar_habilidade(inter, run["id"], "OBJ", "conjure_animals")
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    bando = next((c for c in estado.combatentes if c.e_invocacao), None)
    assert bando is not None and bando.nome == "Bando selvagem"
    assert bando.hp_max == 35 and bando.dono == JOGADORES[0]
    print("  Conjure Animals usa o aliado conjurado que o bruxo trouxe: ok")


async def caso_antilife_shell_protege_dois_aliados():
    """A esfera escolhe dois: eles saem da mira enquanto houver mais alguém."""
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_druida_t5": "antilife_shell"}
    )
    inter = FakeInteraction(canal, JOGADORES[0])
    await cog.usar_habilidade(
        inter, run["id"], "OBJ", "antilife_shell", [JOGADORES[1], JOGADORES[2]]
    )
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    fora = [c for c in estado.vivos if c.ameaca_fator == 0.0]
    assert {c.user_id for c in fora} == {JOGADORES[1], JOGADORES[2]}, [
        c.nome for c in fora
    ]
    # Quem lancou NAO entra de graca: sao dois aliados, a escolha dele.
    assert estado.combatente(JOGADORES[0]).ameaca_fator == 1.0

    # Com alguem de fora da esfera, as criaturas batem nele — nos protegidos,
    # nunca.
    rng = random.Random(3)
    conta = collections.Counter(
        motor.sortear_alvo(estado, rng).nome for _ in range(5000)
    )
    for protegido in fora:
        assert conta[protegido.nome] == 0, conta
    assert sum(conta.values()) == 5000, "os outros continuam sendo alvo"
    print("  Antilife Shell tira dois da mira, e os outros absorvem: ok")


async def caso_escolha_parcial_completa_a_esfera():
    """O menu aceita submeter um alvo só; a esfera é de dois, e dois recebe."""
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"magia_druida_t5": "antilife_shell"}
    )
    inter = FakeInteraction(canal, JOGADORES[0])
    # Um alvo escolhido numa magia de dois: a vaga que sobra se completa pelo
    # mais exposto, em vez de ser perdida em silencio.
    await cog.usar_habilidade(
        inter, run["id"], "OBJ", "antilife_shell", [JOGADORES[1]]
    )
    estado = await cog._estado_combate(await db.buscar_run(conn, run["id"]),
                                       incursao.objetivo)
    fora = [c for c in estado.vivos if c.ameaca_fator == 0.0]
    assert len(fora) == 2, [c.nome for c in fora]
    # O escolhido entra de todo jeito; o segundo e o de maior ameaca que sobrou.
    assert JOGADORES[1] in {c.user_id for c in fora}, [c.nome for c in fora]
    restantes = [c for c in estado.vivos if c.user_id != JOGADORES[1]]
    maior = max(restantes, key=lambda c: c.ameaca_total)
    assert maior in fora, (maior.nome, [c.nome for c in fora])
    print("  escolhendo um, a esfera completa o segundo pelo mais exposto: ok")


def caso_a_esfera_nao_e_invulnerabilidade():
    """Se só sobrarem os protegidos, eles levam pancada — não há alvo melhor."""
    # Dois protegidos e um fora: a atencao inteira vai para quem esta fora.
    fatias = ameaca.fracoes([6, 3, 2], [0.0, 0.0, 1.0])
    assert fatias == [0.0, 0.0, 1.0], fatias
    # Sobrando so os dois: o peso zera para todos e o sorteio volta ao
    # uniforme. E o que o Antilife Shell promete — desviar a atencao, nao
    # apagar o alvo.
    fatias = ameaca.fracoes([6, 3], [0.0, 0.0])
    assert fatias == [0.5, 0.5], fatias
    print("  sobrando so os protegidos, a esfera deixa de valer: ok")


def caso_a_esfera_dura_duas_rodadas():
    habilidade = next(
        h for _t, h in cl.habilidades(
            "druida", 9, {"magia_druida_t5": "antilife_shell"}
        )
        if h.id == "antilife_shell"
    )
    assert habilidade.acao["turnos"] == 2, habilidade.acao
    assert habilidade.acao["alvos"] == 2, habilidade.acao
    assert "inclui_quem_usou" not in habilidade.acao
    print("  a esfera e de 2 rodadas e 2 alvos, nenhum de brinde: ok")


async def caso_ataque_da_forma_pode_encerrar_o_combate():
    conn, canal, cog, incursao, run = await preparar(
        escolhas={"forma_t1": "urso"}, monstros=1
    )
    await db.definir_hp_inimigos(conn, run["id"], cog._passo(run), {0: 1})
    with patch.object(motor, "rolar_d20", return_value=10):
        await cog.usar_habilidade(
            FakeInteraction(canal, JOGADORES[0]), run["id"], "OBJ", "forma_urso"
        )
    run = await db.buscar_run(conn, run["id"])
    assert run["status"] == "sucesso", run["status"]
    print("  o ataque ao transformar pode vencer sem travar a fila: ok")


async def caso_simulador_ataca_com_a_forma_nova():
    for forma in ("urso", "lobo", "aranha"):
        fichas = [Ficha("druida", 10, {"forma_t1": forma}) for _ in range(3)]
        async with Bancada(fichas, [Monstro("Alvo", 1, 1, "1d1", 500)]) as bancada:
            await bancada.iniciar()
            with patch.object(motor, "rolar_d20", return_value=10):
                await bancada.agir(1, f"forma_{forma}")
            estado = await bancada.cog._estado(bancada.run)
            druida = estado.combatente(1)
            assert estado.inimigos[0].hp_atual < 500, forma
            golpes = await db.ataques_da_rodada(bancada.conn, bancada.run_id, bancada.cog._passo(bancada.run), 1)
            assert len(golpes) == (2 if forma == "lobo" else 1), golpes
            usos = await db.usos_da_run(bancada.conn, bancada.run_id, 1)
            assert sum(usos.values()) == 1, usos
            if forma == "urso":
                assert druida.ameaca_extra == 4
                assert druida.thp == 30, "Forma Lunar tambem vale no simulador"
            elif forma == "aranha":
                assert estado.inimigos[0].penalidade_ataque == 2
    print("  simulador: Wild Shape usa os mesmos ataques, passivas e recursos do bot: ok")


async def main():
    try:
        caso_tabela_e_o_trade()
        caso_a_forma_dobra_o_dano_e_escala()
        caso_forma_das_classes()
        await caso_simulador_ataca_com_a_forma_nova()
        await caso_urso_troca_o_corpo()
        await caso_lobo_morde_duas_vezes()
        await caso_forma_lunar_dobra_o_thp()
        await caso_aranha_envenena_quem_acerta()
        await caso_ataque_da_forma_pode_encerrar_o_combate()
        await caso_bichinho_cura_o_grupo_uma_vez_ao_abrir()
        caso_as_outras_duas_opcoes_do_bichinho()
        await caso_aura_of_vitality_regenera_o_grupo()
        await caso_conjure_animals_traz_o_bando()
        await caso_antilife_shell_protege_dois_aliados()
        await caso_escolha_parcial_completa_a_esfera()
        caso_a_esfera_nao_e_invulnerabilidade()
        caso_a_esfera_dura_duas_rodadas()
    finally:
        for conn in _ABERTAS:
            try:
                await conn.close()
            except Exception:
                pass
        (Path(__file__).resolve().parent / "teste_druida.db").unlink(missing_ok=True)


asyncio.run(main())
print("TESTES DO DRUIDA PASSARAM")
