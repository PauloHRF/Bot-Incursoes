"""A masmorra simulada segue as regras de travessia do bot, e a conta é honesta."""
from __future__ import annotations

from pathlib import Path
import random
import sys
import unittest
from unittest import mock

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "tools")]

import medir_classes as K
from src import aleatorio, classes, consequencias, database as db, incursoes as I
from src.incursoes import Monstro, Sala
from tools.simulacao import masmorra as M
from tools.simulacao.execucao import Ficha

BONECO = [Monstro("Alvo", 1, -20, "1d1", 1)]
PAREDE = [Monstro("Parede", 30, 30, "20d10+100", 10_000, ataques=6)]


def combate(monstros=BONECO, sid="C"):
    return Sala(sid, "Luta", "Combate", "", monstros=list(monstros))


def teste(tipo, cd, **kw):
    return Sala(f"T-{tipo}", tipo, tipo, "", cd=cd, alvo_progresso=1,
                pericias=["Atletismo"], **kw)


class Espia(M.Masmorra):
    """Anota HP, condições e habilidades prontas ao entrar em cada parada."""
    async def _anotar(self):
        run = await db.buscar_run(self.conn, self.run_id)
        gente = await db.personagens_da_run(self.conn, self.run_id)
        prontas = {h.id for h, _ in await self.cog._habilidades_disponiveis(
            run, gente[0], self.cog._passo(run))} if gente else set()
        self.visto.append({
            "hp": [p["hp_atual"] for p in gente], "max": [p["hp_max"] for p in gente],
            "prontas": prontas, "condicoes": await db.condicoes_da_run(self.conn, self.run_id)})

    async def _parada(self, sala):
        await self._anotar()
        passo = len(self.visto)
        run = await db.buscar_run(self.conn, self.run_id)
        for uid, chave in self.gastar.get(passo, []):
            h = classes.POR_ID[chave]
            await db.gastar_uso(self.conn, self.run_id, uid, h.chave_de_uso,
                                self.cog._chave_de_recarga(h, run, self.cog.passo_atual), h.vezes)
        if passo in self.ferir:
            await self.conn.execute("UPDATE run_participantes SET hp_atual = ? WHERE run_id = ?",
                                    (self.ferir[passo], self.run_id))
        return await super()._parada(sala)

    async def _objetivo(self):
        await self._anotar()
        return await super()._objetivo()

    async def _lutar(self, monstros):
        self.lutas.append([m.nome for m in monstros])
        return await super()._lutar(monstros)

    async def escolher(self, *_a):
        return None, []


async def espiar(fichas, tier, caminho, gastar=None, ferir=None, final=BONECO):
    async with Espia(fichas, caminho, list(final), tier=tier) as m:
        m.visto, m.lutas, m.gastar, m.ferir = [], [], gastar or {}, ferir or {}
        feito = await m.atravessar(random.Random(1))
        return feito, m


CINCO = [combate(sid=f"C{i}") for i in range(5)]


class Travessia(unittest.IsolatedAsyncioTestCase):
    async def test_cada_escopo_volta_na_hora_dele(self):
        """Combate: a cada sala. Descanso: só depois da 4ª parada. Incursão: nunca."""
        gasto = [(1, "golpe_divino"), (1, "cura_pelas_maos"), (1, "avatar_da_luz")]
        feito, m = await espiar([Ficha("paladino", 10)], 5, CINCO, gastar={1: gasto})
        self.assertEqual(feito, 1.0)
        self.assertEqual(len(m.visto), 6)
        prontas = [v["prontas"] for v in m.visto]
        self.assertTrue({"golpe_divino", "cura_pelas_maos", "avatar_da_luz"} <= prontas[0])
        self.assertIn("golpe_divino", prontas[1])
        self.assertNotIn("cura_pelas_maos", prontas[2])
        self.assertIn("cura_pelas_maos", prontas[3], "o descanso vem depois da terceira sala")
        self.assertNotIn("avatar_da_luz", prontas[5])

    async def test_o_hp_atravessa_a_porta_e_o_descanso_cura_metade(self):
        _f, m = await espiar([Ficha("guerreiro", 5)], 3, CINCO, ferir={2: 10})
        cheio = m.visto[0]["max"][0]
        self.assertEqual(m.visto[2]["hp"], [10])
        self.assertEqual(m.visto[3]["hp"], [10 + cheio // 2])

    async def test_a_longa_tem_o_descanso_duro_do_bot(self):
        """Depois da sexta sala: devolve o que é por descanso, e cobra a troca."""
        sete = [combate(sid=f"C{i}") for i in range(7)]
        so = lambda chave: lambda **_k: [consequencias.TROCA_POR_ID[chave]]
        cura = [(1, "cura_pelas_maos")]
        for chave, exaustao, ganho in (("marcha", 1, 40), ("folego", 0, 30)):
            with mock.patch.object(consequencias, "trocas_oferecidas", so(chave)):
                _f, m = await espiar([Ficha("paladino", 10)], 5, sete, gastar={5: cura}, ferir={6: 5})
            cheio = m.visto[0]["max"][0]
            self.assertNotIn("cura_pelas_maos", m.visto[5]["prontas"])
            self.assertIn("cura_pelas_maos", m.visto[6]["prontas"])
            self.assertEqual(m.visto[6]["hp"], [5 + cheio * ganho // 100])
            self.assertEqual(sum(m.visto[6]["condicoes"].get(1, {}).values()), exaustao)

    async def test_perder_conta_so_o_que_venceu(self):
        feito, m = await espiar([Ficha("mago", 1)], 1, [combate(), combate(PAREDE, "P"), *CINCO[2:]])
        self.assertEqual(len(m.visto), 2)
        self.assertAlmostEqual(feito, 1 / 6, delta=0.01)

    async def test_a_habilidade_tirada_nao_aparece(self):
        async with M.Masmorra([Ficha("guerreiro", 5)], CINCO, BONECO, tier=3,
                              proibidas={1: "action_surge"}) as m:
            await m.atravessar(random.Random(1))
            run = {"id": m.run_id, "descansos": 0}
            personagem = {"user_id": 1, "habilidades": classes.habilidades("guerreiro", 5)}
            ids = {h.id for h, _ in await m.cog._habilidades_disponiveis(run, personagem, 9)}
        self.assertIn("second_wind", ids)
        self.assertNotIn("action_surge", ids)


class SalasDeTeste(unittest.IsolatedAsyncioTestCase):
    """Perder cobra o que o bot cobra; vencer não cobra nada."""
    DUPLA = [Ficha("guerreiro", 5), Ficha("clerigo", 5)]

    async def test_armadilha_perdida_tira_35_por_cento_e_deixa_debuff_em_todos(self):
        _f, m = await espiar(self.DUPLA, 3, [teste("Armadilha", 60), *CINCO[1:]])
        self.assertEqual(m.testes, [False])
        antes, depois = m.visto[0], m.visto[1]
        self.assertEqual(depois["hp"], [h - h * 35 // 100 for h in antes["hp"]])
        self.assertEqual(len(depois["condicoes"]), 2)

    async def test_armadilha_vencida_nao_custa_nada(self):
        _f, m = await espiar(self.DUPLA, 3, [teste("Armadilha", -30), *CINCO[1:]])
        self.assertEqual(m.testes, [True])
        self.assertEqual(m.visto[1]["hp"], m.visto[0]["hp"])
        self.assertFalse(any(m.visto[1]["condicoes"].values()))

    async def test_tesouro_perdido_acorda_os_mimicos_e_vencido_nao(self):
        for cd, lutas in ((60, 6), (-30, 5)):
            _f, m = await espiar(self.DUPLA, 3, [teste("Tesouro", cd), *CINCO[1:]])
            self.assertEqual(any("Mímico" in n for n in m.lutas[0]), cd == 60)
            if cd < 0:
                self.assertEqual(len(m.lutas), lutas)

    async def test_evento_deixa_condicao_ganhando_ou_perdendo(self):
        for cd in (60, -30):
            _f, m = await espiar(self.DUPLA, 3, [teste("Evento", cd), *CINCO[1:]])
            self.assertEqual(m.testes, [cd < 0])
            self.assertEqual(len(m.visto[1]["condicoes"]), 2)

    async def test_a_armadilha_que_derruba_todos_encerra(self):
        feito, m = await espiar(self.DUPLA, 3, [combate(), teste("Armadilha", 60), *CINCO[2:]],
                                ferir={2: 1})
        self.assertAlmostEqual(feito, 2 / 6)

    async def test_a_inspiracao_socorre_o_teste_e_gasta(self):
        """O que o Bardo faz fora da luta precisa contar."""
        bardo = Ficha("bardo", 3, {"inspiracao_t2": "inspira_pericia"})
        gastou = 0
        for cd in range(8, 22):
            async with M.Masmorra([bardo, Ficha("mago", 3)], [teste("Evento", cd), *CINCO[1:]],
                                  BONECO, tier=2) as m:
                await m.iniciar(abrir=False)
                m.run = await db.buscar_run(m.conn, m.run_id)
                with aleatorio.usar(random.Random(cd)):
                    await m._encarar(m.caminho[0])
                gastou += sum((await db.usos_da_run(m.conn, m.run_id, 1)).values())
        self.assertGreater(gastou, 0)


class Sorteio(unittest.TestCase):
    def test_toda_opcao_sorteada_existe_na_ficha(self):
        """Nenhuma magia que o jogador não escolheu, e a escolha fixa vale."""
        rng = random.Random(3)
        for classe in classes.CLASSES:
            for tier in range(1, 7):
                for _ in range(10):
                    f = M.sortear_ficha(classe, tier, rng)
                    for _t, h in classes.habilidades(classe, f.nivel, f.escolhas):
                        if h.exige_escolha:
                            self.assertIn(h.exige_escolha[1], [
                                *(e for e in f.escolhas.values() if isinstance(e, str)),
                                *(e.removeprefix("arcanum_") for e in f.escolhas.values() if isinstance(e, str))])
                    cota = classes.numeros(classe, f.nivel).pericias
                    self.assertEqual(len(set(f.pericias)), cota)
                    if classe == "ladino" and tier >= 4:
                        self.assertLessEqual(set(f.escolhas["expertise_2"]), set(f.pericias))
                    if classe == "bruxo" and tier == 6:
                        extra = f.escolhas["mystic_arcanum"].removeprefix("arcanum_")
                        self.assertNotIn(extra, f.escolhas.values(), "o Arcanum repetiu uma magia")
        fixa = M.sortear_ficha("mago", 3, rng, {"magia_mago_t3": "fly"})
        self.assertEqual(fixa.escolhas["magia_mago_t3"], "fly")

    def test_o_caminho_nao_repete_sala_nem_traz_descanso(self):
        rng = random.Random(5)
        bancos = I.carregar_bancos(RAIZ / "data" / "bancos")
        for tier, incursoes in K.incursoes_do_tier().items():
            for i in incursoes:
                grupo = [M.sortear_ficha(c, tier, rng) for c in ("mago", "ladino")]
                caminho = M.tracar_caminho(i, bancos[i.organizacao], grupo, rng)
                self.assertEqual(len({s.id for s in caminho}), i.passos)
                self.assertNotIn("Descanso", [s.tipo for s in caminho])

    def test_o_grupo_foge_do_combate_e_vai_na_pericia_dele(self):
        def sala(sid, pericia):
            return Sala(sid, sid, "Evento", "", cd=12, alvo_progresso=5, pericias=[pericia])
        forte = [Ficha("guerreiro", 3, pericias=("Atletismo",))]
        boa, ruim = sala("boa", "Atletismo"), sala("ruim", "Arcanismo")
        self.assertEqual(M.escolher_porta([combate(), ruim, boa], forte, 2).id, "boa")
        self.assertEqual(M.escolher_porta([combate(), combate(), ruim], forte, 2).id, "ruim")
        self.assertTrue(M.escolher_porta([combate()] * 3, forte, 2).e_combate)

    def test_a_mesma_semente_da_o_mesmo_resultado(self):
        pedido = (2, "igual", 2, None, True, True)
        self.assertEqual(K._lote(pedido), K._lote(pedido))


class Jogada(unittest.IsolatedAsyncioTestCase):
    async def _mesa(self, fichas, monstros, tier, fazer):
        async with M.Masmorra(fichas, CINCO, list(monstros), tier=tier) as m:
            m.no_final = True
            with aleatorio.usar(random.Random(4)):
                await m.iniciar()
                run = await db.buscar_run(m.conn, m.run_id)
                estado = await m.cog._estado_combate(run, m.sala)
                return await fazer(m, run, estado)

    async def test_controle_mira_quem_bate_mais(self):
        """Ter agido ou não dá no mesmo: o controle tira a próxima vez dela."""
        dupla = [Monstro("A", 15, 5, "4d10", 80), Monstro("B", 15, 5, "8d10", 80)]

        async def fazer(m, run, estado):
            ficha = await m.cog._personagem_na_run(run, 1)
            h = classes.POR_ID["hold_monster"]
            nota = lambda ja: M.valor(h, estado.combatente(1), estado, 5, ficha, ja)
            self.assertEqual(nota(frozenset())[1], [1])
            self.assertEqual(nota(frozenset()), nota({("inimigo", 1)}))
        await self._mesa([Ficha("mago", 10)], dupla, 5, fazer)

    async def test_haste_vai_em_quem_ataca_uma_vez(self):
        async def fazer(m, run, estado):
            ficha = await m.cog._personagem_na_run(run, 1)
            _v, alvos = M.valor(classes.POR_ID["haste"], estado.combatente(1), estado, 3, ficha)
            self.assertNotEqual(alvos, [2], "o guerreiro já ataca duas vezes")
        await self._mesa([Ficha("feiticeiro", 5), Ficha("guerreiro", 5)], PAREDE, 3, fazer)

    async def test_o_levantado_depois_da_vez_ainda_age(self):
        async def fazer(m, run, estado):
            m.run = run
            ordem = await m.cog._garantir_iniciativa(run, estado)
            await m.conn.execute("UPDATE run_combate SET vez = ? WHERE run_id = ?", (len(ordem), m.run_id))
            tentou: set = set()
            self.assertEqual({await m._quem_age(estado, tentou) for _ in range(2)}, {1, 2})
            self.assertIsNone(await m._quem_age(estado, tentou), "cada um é chamado uma vez só")
        await self._mesa([Ficha("mago", 5), Ficha("clerigo", 5)], BONECO, 3, fazer)


class Contas(unittest.TestCase):
    def test_a_classe_e_comparada_com_os_grupos_sem_ela(self):
        com, sem = [("mago", {}, None)], [("bardo", {}, None)]
        jogos = [(com, 1.0, [], "i", 90)] * 3 + [(com, 0.0, [], "i", 0), (sem, 1.0, [], "i", 90),
                                                (sem, 0.0, [], "i", 0)]
        self.assertAlmostEqual(K.por_classe(jogos)["mago"][0], 25)

    def test_a_curva_pede_tamanho_e_certeza(self):
        self.assertTrue(K.fora_da_curva(12, 3))
        self.assertTrue(K.fora_da_curva(-12, 3))
        self.assertFalse(K.fora_da_curva(12, 5), "grande, mas pode ser sorte")
        self.assertFalse(K.fora_da_curva(5, 0.5), "certo, mas pequeno")

    def test_a_melhor_opcao_e_a_perda_sem_a_habilidade(self):
        jogos = [([("mago", {"d": "a"}, None)], 1.0, [], "i", 90), ([("mago", {"d": "b"}, "x")], 0.2, [], "i", 10),
                 ([("mago", {"d": "a"}, None)], 1.0, [], "i", 90)]
        self.assertEqual(K.melhores_de(K.por_opcao(jogos)), {"mago": {"d": "a"}})
        com, sem = K.por_habilidade(jogos)["mago", "x"]
        self.assertEqual((com, sem), ([1.0, 1.0], [0.2]))


if __name__ == "__main__":
    unittest.main()
