"""Escolhas de tier: Fighting Style, Expertise, Primal Knowledge e a do Xamã."""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from src import classes as cl, config, database as db  # noqa: E402
from src.cogs.ficha import (  # noqa: E402
    Ficha,
    SeletorOpcao,
    SeletorPericiasDaEscolha,
    embed_ficha,
)
from src.rules import mod_pericia  # noqa: E402
from fakes import (  # noqa: E402
    leu,
    menu_de,
    CANAL,
    GUILD,
    JOGADORES,
    FakeBot,
    FakeCanal,
    FakeInteraction,
)

_ABERTAS = []


async def preparar():
    while _ABERTAS:
        try:
            await _ABERTAS.pop().close()
        except Exception:
            pass
    config.DB_PATH = Path(__file__).resolve().parent / "teste_escolhas.db"
    config.DB_PATH.unlink(missing_ok=True)
    conn = await db.conectar()
    _ABERTAS.append(conn)
    await db.criar_schema(conn)
    canal = FakeCanal(CANAL)
    return conn, canal, Ficha(FakeBot(conn, canal))


async def escolher(cog, canal, dono, personagem_id, habilidade_id, valores):
    """Vai do menu de decisões até gravar, como o jogador faria."""
    abrindo = FakeInteraction(canal, dono)
    await cog.abrir_escolha(abrindo, personagem_id, habilidade_id)
    view = menu_de(abrindo)
    assert view is not None, abrindo.resposta
    view.menu._values = list(valores)
    gravando = FakeInteraction(canal, dono)
    await view._escolher(gravando)
    return gravando


def caso_catalogo_das_escolhas():
    """Toda ESCOLHA do documento sabe dizer o que o jogador decide.

    E toda opção faz alguma coisa: soma número (`efeito`), destrava uma ativa
    (alguém com `exige_escolha` apontando para ela) ou se declara pendente.
    Opção que não faz nada das três sumiria em silêncio na ficha.
    """
    decidiveis = []
    for classe in cl.CLASSES.values():
        # Da tabela crua, não da lista filtrada: aqui interessa toda opção que
        # alguma habilidade destrava, e não só a de uma escolha já feita.
        destravam = {
            h.exige_escolha
            for lista in classe.habilidades.values()
            for h in lista
            if h.exige_escolha
        }
        # Da tabela crua também, e não da lista filtrada: a escolha
        # encadeada (Saber do Taumaturgo) só existe depois de outra ser
        # feita, e precisa ser tão bem formada quanto as de entrada.
        for h in [h for lista in classe.habilidades.values() for h in lista]:
            if h.tipo != cl.ESCOLHA:
                continue
            assert h.decidivel, f"{classe.nome}/{h.nome} sem forma de escolha"
            forma = h.escolha
            assert forma["tipo"] in ("opcao", "pericias"), forma
            if forma["tipo"] == "opcao":
                assert len(forma["opcoes"]) >= 2
                for o in forma["opcoes"]:
                    assert o["id"] and o["nome"] and o["texto"]
                    faz = (
                        o.get("efeito")
                        or o.get("pendente")
                        or (h.id, o["id"]) in destravam
                        or o.get("destrava") in cl.POR_ID
                    )
                    assert faz, f"{classe.nome}/{h.nome}/{o['id']} nao faz nada"
            else:
                assert forma["quantidade"] >= 1
                assert forma["entre"] in ("proficientes", "todas")
                assert forma["aplica"] in ("expertise", "proficiencia")
            decidiveis.append(h.id)
    assert set(decidiveis) == {
        "fighting_style", "expertise_2",
        "primal_knowledge", "escolha_totemica",
        "magia_t1", "dominio_t2", "magia_t3", "dominio_t4", "magia_t5",
        "ferramenta_t1", "infusao", "engenho_t3",
        "magia_mago_t1", "magia_mago_t3", "tradicao_arcana",
        "magia_mago_t5",
        "pacto_t1", "invocacao_t2", "pacto_t3", "patrono_t4", "pacto_t5",
        "forma_t1", "bichinho_t2", "magia_druida_t3", "natureza_t4",
        "magia_druida_t5",
        "magia_feit_t1", "metamagia_t2", "magia_feit_t3", "metamagia_t4",
        "magia_feit_t5",
        "magia_bardo_t1", "inspiracao_t2", "magia_bardo_t3", "saber_t4",
        "magia_bardo_t5",
        "saber_taumaturgo",
        "dominio_t6", "obra_prima", "grimorio_t6", "mystic_arcanum",
        "sangue_antigo", "magia_indomada", "metamagia_t6", "grande_final",
    }, decidiveis
    print(f"  as {len(decidiveis)} escolhas do documento estao no catalogo: ok")


def caso_pendencias_por_nivel():
    # o Guerreiro decide no tier 2 (nivel 3)
    assert cl.escolhas_pendentes("guerreiro", 2, {}) == []
    assert [h.id for _t, h in cl.escolhas_pendentes("guerreiro", 3, {})] == [
        "fighting_style"
    ]
    # decidido, sai da lista
    assert cl.escolhas_pendentes("guerreiro", 3, {"fighting_style": "pesado"}) == []
    # Uma classe que decide em DOIS tiers diferentes: o bruxo escolhe o
    # pacto no 1 e a invocacao no 2. Era o ladino aqui, com a Expertise do
    # tier 2 e a do 4, mas o rework da ficha dele deixou so a do tier 4.
    pendentes = [h.id for _t, h in cl.escolhas_pendentes("bruxo", 4, {})]
    assert len(pendentes) == 2, pendentes
    # e decidir uma tira so aquela da lista
    uma = cl.escolhas_pendentes("bruxo", 4, {pendentes[0]: "qualquer"})
    assert [h.id for _t, h in uma] == pendentes[1:], uma
    print("  a pendencia aparece no tier certo e some quando decidida: ok")


async def caso_fighting_style_muda_os_numeros():
    conn, canal, cog = await preparar()
    dono = JOGADORES[0]
    pid = await db.criar_personagem(
        conn, GUILD, dono, "Grom", "guerreiro", ["Atletismo"], nivel=4
    )
    base = await db.buscar_personagem(conn, pid)
    assert [h.id for _t, h in base["pendencias"]] == ["fighting_style"]
    ca_base, acerto_base = base["ca"], base["bonus_ataque"]

    inter = await escolher(cog, canal, dono, pid, "fighting_style", ["defensivo"])
    assert "Defensivo" in inter.resposta

    depois = await db.buscar_personagem(conn, pid)
    assert depois["ca"] == ca_base + 1
    assert depois["bonus_ataque"] == acerto_base, "o defensivo nao mexe no acerto"
    assert depois["pendencias"] == []
    assert depois["escolhas"] == {"fighting_style": "defensivo"}

    # e a ficha mostra a decisao — na lista de habilidades, como qualquer
    # outra: o Fighting Style nao destrava nada, entao o que o
    # personagem TEM e a opcao escolhida.
    campos = {f.name: f.value for f in embed_ficha(depois, FakeInteraction(canal, dono).user).fields}
    lista = campos[next(n for n in campos if n.startswith("Habilidades"))]
    assert "Defensivo" in lista, lista
    assert "Escolhas" not in campos, campos.keys()
    assert f"CA **{ca_base + 1}**" in campos["Combate"], campos["Combate"]
    print("  Fighting Style muda CA ou acerto de verdade: ok")


async def caso_expertise_dobra_a_proficiencia():
    conn, canal, cog = await preparar()
    dono = JOGADORES[0]
    pid = await db.criar_personagem(
        conn, GUILD, dono, "Sombra", "ladino",
        ["Furtividade", "Acrobacia", "Percepção"], nivel=7,
    )
    antes = await db.buscar_personagem(conn, pid)
    sem = mod_pericia("Furtividade", antes["numeros"], antes["pericias"], None, antes["efeitos"])

    inter = await escolher(
        cog, canal, dono, pid, "expertise_2", ["Furtividade", "Acrobacia"]
    )
    assert "Furtividade" in inter.resposta

    depois = await db.buscar_personagem(conn, pid)
    com = mod_pericia(
        "Furtividade", depois["numeros"], depois["pericias"], None, depois["efeitos"]
    )
    assert com == sem + depois["numeros"].bonus_proficiencia, (sem, com)
    # quem ficou de fora nao muda
    fora = mod_pericia(
        "Percepção", depois["numeros"], depois["pericias"], None, depois["efeitos"]
    )
    assert fora == sem
    print("  Expertise dobra a proficiencia das pericias escolhidas: ok")


async def caso_expertise_so_oferece_o_que_tem_proficiencia():
    conn, canal, cog = await preparar()
    dono = JOGADORES[0]
    pid = await db.criar_personagem(
        conn, GUILD, dono, "Sombra", "ladino", ["Furtividade", "Acrobacia"], nivel=7
    )
    abrindo = FakeInteraction(canal, dono)
    await cog.abrir_escolha(abrindo, pid, "expertise_2")
    view = menu_de(abrindo)
    assert isinstance(view, SeletorPericiasDaEscolha)
    assert {o.label for o in view.menu.options} == {"Furtividade", "Acrobacia"}

    # Sem nenhuma proficiencia nao ha o que dobrar, e o bot explica onde elas
    # sao escolhidas — `/ficha pericias` saiu, entao nao da para mandar rodar.
    vazio = await db.criar_personagem(conn, GUILD, dono, "Cru", "ladino", [], nivel=7)
    inter = FakeInteraction(canal, dono)
    await cog.abrir_escolha(inter, vazio, "expertise_2")
    assert "nenhuma para dobrar" in inter.resposta, inter.resposta
    assert "/ficha" not in inter.resposta, "nao pode citar comando que saiu"
    print("  Expertise so oferece pericia com proficiencia: ok")


async def caso_primal_knowledge_da_proficiencia_extra():
    conn, canal, cog = await preparar()
    dono = JOGADORES[0]
    pid = await db.criar_personagem(
        conn, GUILD, dono, "Grog", "barbaro", ["Atletismo", "Intimidação", "Percepção"],
        nivel=4,
    )
    antes = await db.buscar_personagem(conn, pid)
    assert len(antes["pericias"]) == 3

    abrindo = FakeInteraction(canal, dono)
    await cog.abrir_escolha(abrindo, pid, "primal_knowledge")
    oferecidas = {o.label for o in menu_de(abrindo).menu.options}
    assert "Atletismo" not in oferecidas, "nao oferece o que ele ja tem"
    assert "Natureza" in oferecidas

    await escolher(cog, canal, dono, pid, "primal_knowledge", ["Natureza", "Sobrevivência"])
    depois = await db.buscar_personagem(conn, pid)
    assert set(depois["pericias"]) == {
        "Atletismo", "Intimidação", "Percepção", "Natureza", "Sobrevivência"
    }
    assert depois["pericias_extras"] == ["Natureza", "Sobrevivência"]
    # as extras nao consomem a cota da classe (Barbaro tem 3)
    assert depois["numeros"].pericias == 3
    print("  Primal Knowledge da proficiencia fora da cota: ok")


async def caso_escolha_do_xama_liga_o_multiataque():
    conn, canal, cog = await preparar()
    dono = JOGADORES[0]
    pid = await db.criar_personagem(
        conn, GUILD, dono, "Vuk", "xama", ["Natureza"], nivel=6
    )
    antes = await db.buscar_personagem(conn, pid)
    assert antes["efeitos"]["ataques"] == 1

    await escolher(cog, canal, dono, pid, "escolha_totemica", ["multiataque"])
    depois = await db.buscar_personagem(conn, pid)
    assert depois["efeitos"]["ataques"] == 2

    # o outro caminho da THP na cura, em vez do ataque extra
    outro = await db.criar_personagem(
        conn, GUILD, dono, "Vuk2", "xama", ["Natureza"], nivel=6
    )
    await escolher(cog, canal, dono, outro, "escolha_totemica", ["cantico"])
    cantor = await db.buscar_personagem(conn, outro)
    assert cantor["efeitos"]["ataques"] == 1
    assert cantor["efeitos"]["thp_na_cura"] == 4
    print("  a escolha do Xama liga multiataque ou cantico: ok")


async def caso_upar_conduz_a_escolha():
    """O upar nao avisa e espera: ele ja abre a decisao do tier novo."""
    conn, canal, cog = await preparar()
    dono = JOGADORES[0]
    pid = await db.criar_personagem(
        conn, GUILD, dono, "Grom", "guerreiro", ["Atletismo"], nivel=1
    )
    inter = FakeInteraction(canal, dono)
    await cog.upar.callback(cog, inter)
    assert "Decida agora" in leu(inter) and "Fighting Style" in leu(inter)
    assert isinstance(menu_de(inter), SeletorOpcao)

    # decidindo ali mesmo, a ficha ja sai com o efeito valendo
    menu_de(inter).menu._values = ["defensivo"]
    gravando = FakeInteraction(canal, dono)
    await menu_de(inter)._escolher(gravando)
    decidido = await db.buscar_personagem(conn, pid)
    assert decidido["escolhas"] == {"fighting_style": "defensivo"}
    assert decidido["pendencias"] == []
    print("  o upar abre a decisao do tier na hora: ok")


async def caso_decisoes_em_fila():
    """Com mais de uma pendencia, uma puxa a outra sem comando no meio.

    O bruxo, que deve o pacto do tier 1 e a invocacao do tier 2. Era o
    ladino aqui, com as duas Expertises — mas o rework da ficha dele deixou
    uma so, e hoje NENHUMA classe tem duas escolhas de pericia. O caso e
    sobre a FILA, e nao sobre pericia: por isso ele passou a ler as opcoes
    do proprio menu em vez de citar pericias pelo nome.
    """
    conn, canal, cog = await preparar()
    dono = JOGADORES[0]
    pid = await db.criar_personagem(
        conn, GUILD, dono, "Sombra", "bruxo",
        ['Acrobacia', 'Adestrar Animais', 'Arcanismo', 'Atletismo'], nivel=1,
    )
    inter = FakeInteraction(canal, dono)
    await cog.upar.callback(cog, inter)
    assert "Decida agora" in leu(inter), leu(inter)
    assert "ainda faltam 1" in leu(inter), leu(inter)

    # gravando a primeira, a segunda abre sozinha
    primeiro = menu_de(inter)
    primeiro.menu._values = [primeiro.menu.options[0].value]
    segunda = FakeInteraction(canal, dono)
    await primeiro._escolher(segunda)
    assert "Decida agora" in leu(segunda), leu(segunda)
    assert menu_de(segunda) is not None, "a segunda decisao nao abriu"

    segundo = menu_de(segunda)
    segundo.menu._values = [segundo.menu.options[0].value]
    fim = FakeInteraction(canal, dono)
    await segundo._escolher(fim)
    pronto = await db.buscar_personagem(conn, pid)
    assert pronto["pendencias"] == [], pronto["pendencias"]
    assert len(pronto["escolhas"]) == 2, pronto["escolhas"]
    print("  uma decisao puxa a proxima ate acabarem: ok")


async def caso_voltar_esquece_a_escolha_do_tier():
    conn, canal, cog = await preparar()
    dono = JOGADORES[0]
    pid = await db.criar_personagem(
        conn, GUILD, dono, "Grom", "guerreiro", ["Atletismo"], nivel=3
    )
    await escolher(cog, canal, dono, pid, "fighting_style", ["defensivo"])
    assert (await db.buscar_personagem(conn, pid))["escolhas"]

    # voltando para o tier 1, a decisao do tier 2 e esquecida
    volta = FakeInteraction(canal, dono)
    await cog.voltar.callback(cog, volta)
    depois = await db.buscar_personagem(conn, pid)
    assert depois["escolhas"] == {}, depois["escolhas"]
    assert "Fighting Style" in volta.resposta, volta.resposta

    # e subindo de novo ele escolhe outra coisa
    de_novo = FakeInteraction(canal, dono)
    await cog.upar.callback(cog, de_novo)
    assert isinstance(menu_de(de_novo), SeletorOpcao)
    menu_de(de_novo).menu._values = ["ofensivo"]
    await menu_de(de_novo)._escolher(FakeInteraction(canal, dono))
    assert (await db.buscar_personagem(conn, pid))["escolhas"] == {
        "fighting_style": "ofensivo"
    }
    print("  voltar de tier esquece a decisao daquele tier: ok")


async def caso_escolha_de_outro_e_recusada():
    conn, canal, cog = await preparar()
    dono, intruso = JOGADORES[0], JOGADORES[1]
    pid = await db.criar_personagem(
        conn, GUILD, dono, "Grom", "guerreiro", ["Atletismo"], nivel=4
    )
    inter = FakeInteraction(canal, intruso)
    await cog.abrir_escolha(inter, pid, "fighting_style")
    assert "nao e seu" in inter.resposta
    assert (await db.buscar_personagem(conn, pid))["escolhas"] == {}
    print("  ninguem decide a ficha dos outros: ok")


async def main():
    try:
        caso_catalogo_das_escolhas()
        caso_pendencias_por_nivel()
        await caso_fighting_style_muda_os_numeros()
        await caso_expertise_dobra_a_proficiencia()
        await caso_expertise_so_oferece_o_que_tem_proficiencia()
        await caso_primal_knowledge_da_proficiencia_extra()
        await caso_escolha_do_xama_liga_o_multiataque()
        await caso_upar_conduz_a_escolha()
        await caso_decisoes_em_fila()
        await caso_voltar_esquece_a_escolha_do_tier()
        await caso_escolha_de_outro_e_recusada()
    finally:
        for conn in _ABERTAS:
            try:
                await conn.close()
            except Exception:
                pass
        (Path(__file__).resolve().parent / "teste_escolhas.db").unlink(missing_ok=True)


asyncio.run(main())
print("TESTES DE ESCOLHAS PASSARAM")
