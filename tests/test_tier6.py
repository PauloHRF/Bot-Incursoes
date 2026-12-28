"""Tier 6: o que cada habilidade nova faz, no motor de verdade.

Roda na bancada da simulação, que é o mesmo combate do bot com o banco em
memória: as ações passam por `usar_habilidade` e `atacar`, como os botões.
"""
from __future__ import annotations

import asyncio
import random
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from src import classes as cl, database as db, incursoes as I, motor  # noqa: E402
from tools.simulacao.execucao import Bancada, Ficha  # noqa: E402

SACO = [I.Monstro("Saco", 1, -20, "1d1", 4000)]
MARRETA = [I.Monstro("Marreta", 1, 60, "1d1+39", 4000)]


class NoCombate:
    """Um combate aberto, com o grupo agindo antes da criatura."""

    def __init__(self, *fichas, monstros=SACO, semente=7):
        self.bancada = Bancada(
            [Ficha(c, 12, e) for c, e in fichas], monstros, tier=6
        )
        self.semente = semente

    async def __aenter__(self):
        random.seed(self.semente)
        await self.bancada.__aenter__()
        # O grupo na frente: a criatura com -100 rola por último.
        real = motor.rolar_iniciativa
        with patch.object(
            motor, "rolar_iniciativa",
            lambda tipo, i, nome, mod, rng=None: real(
                tipo, i, nome, mod + (100 if tipo == motor.PERSONAGEM else 0), rng
            ),
        ):
            await self.bancada.iniciar()
        self.cog = self.bancada.cog
        self.log = []
        self.cog._registrar = lambda run, rodada, linhas: self.log.extend(linhas)

        async def anuncia(run, texto, *a, **k):
            self.log.append(texto)

        self.cog._anunciar_habilidade = anuncia
        return self

    async def __aexit__(self, *exc):
        await self.bancada.__aexit__(*exc)

    async def estado(self):
        self.run = await db.buscar_run(self.bancada.conn, self.bancada.run_id)
        return await self.cog._estado_combate(self.run, self.bancada.sala)

    async def agir(self, uid=1, habilidade=None, alvos=None):
        await self.bancada.agir(uid, habilidade, alvos)
        return await self.estado()

    def disse(self, texto):
        return [linha for linha in self.log if texto in linha]


class Catalogo(unittest.TestCase):
    def test_quem_chega_ao_nivel_11_ganha_o_tier_6(self):
        for classe in cl.CLASSES.values():
            novas = {h.id for t, h in classe.habilidades_ate(11, {}) if t == 6}
            self.assertTrue(novas, classe.nome)
            self.assertFalse(novas & {h.id for _t, h in classe.habilidades_ate(10, {})})

    def test_segunda_leitura_da_mais_um_uso_por_descanso(self):
        def vezes(escolha):
            return {h.id: h.vezes for _t, h in cl.habilidades(
                "mago", 12, {"magia_mago_t3": "fireball", "grimorio_t6": escolha}
            ) if h.escopo == "descanso"}
        antes, depois = vezes("sobrecarga_arcana"), vezes("segunda_leitura")
        self.assertTrue(antes)
        self.assertEqual(depois, {k: v + 1 for k, v in antes.items()})

    def test_mystic_arcanum_so_oferece_e_libera_a_que_ele_nao_tem(self):
        feitas = {"pacto_t1": "hex", "pacto_t3": "healing_light", "pacto_t5": "synaptic_static"}
        arcanum = cl.POR_ID["mystic_arcanum"]
        opcoes = {o["id"] for o in cl.opcoes_disponiveis(arcanum, feitas)}
        self.assertEqual(opcoes, {
            "arcanum_arms_of_hadar", "arcanum_charm_person", "arcanum_hunger_of_hadar",
            "arcanum_hypnotic_pattern_bruxo", "arcanum_hold_monster_bruxo",
            "arcanum_summon_greater_demon",
        })
        ids = lambda f: {h.id for _t, h in cl.habilidades("bruxo", 12, f) if h.tipo == cl.ATIVA}  # noqa: E731
        for opcao in arcanum.escolha["opcoes"]:
            self.assertIn(opcao["destrava"], ids({"mystic_arcanum": opcao["id"]}))
        self.assertNotIn("hunger_of_hadar", ids(feitas))

    def test_a_terceira_metamagia_e_diferente_e_vale(self):
        feitas = {"metamagia_t2": "empowered", "metamagia_t4": "twinned_2"}
        terceira = cl.POR_ID["metamagia_t6"]
        self.assertEqual(
            {o["id"] for o in cl.opcoes_disponiveis(terceira, feitas)},
            {"quickened_3", "heightened_3"},
        )
        feitas["metamagia_t6"] = "quickened_3"
        self.assertFalse(cl.efeitos("feiticeiro", 12, feitas)["magia_rapida"])
        feitas["magia_indomada"] = "metamagia_proibida"
        self.assertTrue(cl.efeitos("feiticeiro", 12, feitas)["magia_rapida"])


class NoMotor(unittest.IsolatedAsyncioTestCase):
    async def test_golpe_divino_nao_custa_o_segundo_ataque(self):
        async with NoCombate(("paladino", {})) as c:
            with patch.object(motor, "rolar_d20", return_value=10):
                antes = (await c.estado()).inimigos[0].hp_atual
                hp = (await c.agir(1, "golpe_divino", [0])).inimigos[0].hp_atual
            # dois golpes de 1d8+8+6, e 3d8 uma vez so
            self.assertTrue(2 * 15 + 3 <= antes - hp <= 2 * 22 + 24, antes - hp)

    async def test_cunning_strike_envenena_e_o_save_no_fim_da_vez_limpa(self):
        async with NoCombate(("ladino", {})) as c:
            rolagens = []
            real = motor.rolar_d20

            def d20(rng=None, vantagem=False, desvantagem=False):
                rolagens.append(desvantagem)
                return 10 if not desvantagem else real(rng, vantagem, desvantagem)

            with patch.object(motor, "rolar_d20", d20), patch.object(
                motor.Inimigo, "save", lambda self, a: -30
            ):
                estado = await c.agir()
            self.assertTrue(estado.inimigos[0].envenenado)
            self.assertIn(True, rolagens, "a criatura envenenada rola com desvantagem")
            with patch.object(motor.Inimigo, "save", lambda self, a: 60):
                # O acerto novo nao rola outro save em quem ja esta envenenado;
                # quem limpa e o save do fim da vez da criatura.
                estado = await c.agir()
            self.assertFalse(estado.inimigos[0].envenenado)
            self.assertEqual(len(c.disse("expele o veneno")), 1)

    async def test_deflect_energy_so_uma_vez_ate_a_vez_do_monge(self):
        dois = [I.Monstro("Marreta A", 1, 60, "1d1+39", 4000),
                I.Monstro("Marreta B", 1, 60, "1d1+39", 4000)]
        async with NoCombate(("monge", {}), monstros=dois) as c:
            with patch.object(motor, "rolar_d20", return_value=10):
                cheio = (await c.estado()).combatente(1)
                depois = (await c.agir()).combatente(1)
            self.assertEqual(len(c.disse("Deflect Energy")), 1, c.log)
            perdeu = cheio.hp_atual + cheio.thp - depois.hp_atual - depois.thp
            # 80 de dano menos 1d10 + 5 + 12
            self.assertTrue(80 - 27 <= perdeu <= 80 - 18, perdeu)

    async def test_deflect_volta_na_vez_seguinte(self):
        fraca = [I.Monstro("Marreta", 1, 60, "1d1+19", 4000)]
        async with NoCombate(("monge", {}), monstros=fraca) as c:
            with patch.object(motor, "rolar_d20", return_value=10):
                await c.agir()
                await c.agir()
            self.assertEqual(len(c.disse("Deflect Energy")), 2, c.log)
            # E a rodada 1 da sala seguinte não é a rodada 1 desta.
            chaves = {c.cog._chave_de_recarga(cl.POR_ID["deflect_energy"], c.run, p)
                      for p in (1, 2)}
            self.assertEqual(len(chaves), 2)

    async def test_contingencia_segura_a_primeira_queda_do_grupo(self):
        forte = [I.Monstro("Fim", 1, 60, "1d1+899", 4000)]
        async with NoCombate(
            ("mago", {"grimorio_t6": "contingencia"}), ("clerigo", {}), monstros=forte
        ) as c:
            with patch.object(motor, "rolar_d20", return_value=10):
                await c.agir(1)
                estado = await c.agir(2)
                de_pe = [x for x in estado.combatentes if x.hp_atual == 1 and x.thp == 24]
                self.assertEqual(len(de_pe), 1, [(x.nome, x.hp_atual, x.thp) for x in estado.combatentes])
            self.assertEqual(len(c.disse("Contingencia")), 1)

    async def test_sobrecarga_e_o_dano_maximo_uma_vez(self):
        feitas = {"grimorio_t6": "sobrecarga_arcana", "magia_mago_t5": "cone_of_cold"}
        async with NoCombate(("mago", feitas)) as c:
            maximo = motor.maior_do_dado(cl.POR_ID["cone_of_cold"].acao["dano"])
            with patch.object(motor.Inimigo, "save", lambda self, a: -30):
                antes = (await c.estado()).inimigos[0].hp_atual
                hp = (await c.agir(1, "cone_of_cold", [0])).inimigos[0].hp_atual
            self.assertEqual(antes - hp, maximo)

    async def test_fera_soberana_nao_acaba(self):
        for escolha, vale in (("fera_soberana", True), ("ciclo_da_vida", False)):
            feitas = {"forma_t1": "urso", "sangue_antigo": escolha}
            async with NoCombate(("druida", feitas)) as c:
                await c.agir(1, "forma_urso")
                for _ in range(5):
                    estado = await c.agir()
                na_forma = estado.combatente(1).dano_arma != cl.numeros("druida", 12).dano
                self.assertEqual(na_forma, vale, escolha)
                self.assertEqual(len(c.disse("Ciclo da Vida")), 0 if vale else 1, c.log)

    async def test_alfa_entra_na_ordem_e_convive_com_a_invocacao(self):
        async with NoCombate(("druida", {"sangue_antigo": "chamado_do_alfa",
                                         "magia_druida_t5": "conjure_elemental"})) as c:
            estado = await c.estado()
            self.assertEqual([x.nome for x in estado.combatentes if x.e_invocacao],
                             ["Companheiro alfa"])
            ordem = await db.iniciativa(c.bancada.conn, c.run["id"], c.cog._passo(c.run))
            self.assertEqual(len(ordem), 3, "druida, companheiro e criatura")
            estado = await c.agir(1, "conjure_elemental")
            self.assertTrue(c.disse("Companheiro alfa"), c.log)
            self.assertEqual(sum(x.e_invocacao for x in estado.combatentes), 2)

    async def test_eco_arcano_volta_pela_metade_uma_vez(self):
        feitas = {"magia_indomada": "eco_arcano", "magia_feit_t5": "cone_of_cold_feit",
                  "metamagia_t2": "heightened", "metamagia_t4": "empowered_2"}
        async with NoCombate(("feiticeiro", feitas)) as c:
            with patch.object(motor.Inimigo, "save", lambda self, a: -30):
                antes = (await c.estado()).inimigos[0].hp_atual
                hp = (await c.agir(1, "cone_of_cold_feit", [0])).inimigos[0].hp_atual
            ecos = c.disse("Eco Arcano")
            self.assertEqual(len(ecos), 1, c.log)
            eco = int(ecos[0].split("**: **")[1].split("**")[0])
            self.assertEqual(eco, (antes - hp - eco) // 2)
            await c.agir()
            await c.agir()
            self.assertEqual(len(c.disse("Eco Arcano")), 1)

    async def test_surto_selvagem_tem_as_quatro_faces(self):
        real = motor.rolar_dano
        for dado, efeito in ((1, "explosão"), (2, "chama"), (4, "cura"), (6, "de volta")):
            feitas = {"magia_indomada": "surto_selvagem", "magia_feit_t1": "burning_hands",
                      "metamagia_t2": "heightened", "metamagia_t4": "empowered_2"}
            async with NoCombate(("feiticeiro", feitas)) as c:
                with patch.object(
                    motor, "rolar_dano",
                    lambda e, rng=None, **k: dado if e == "1d6" else real(e, rng, **k),
                ):
                    await c.agir(1, "burning_hands", [0])
                self.assertTrue(c.disse(f"Surto Selvagem ({dado}): {efeito}"), (dado, c.log))
                usos = await db.usos_da_run(c.bancada.conn, c.bancada.run_id, 1)
                gastos = sum(v for k, v in usos.items() if k[0] == "burning_hands")
                self.assertEqual(gastos, 0 if dado == 6 else 1)

    async def test_leading_evasion_e_so_do_bardo(self):
        async with NoCombate(
            ("bardo", {"grande_final": "leading_evasion"}), ("clerigo", {})
        ) as c:
            estado = await c.estado()
            self.assertTrue(estado.combatente(1).save_anula)
            self.assertFalse(estado.combatente(2).save_anula)

    async def test_peerless_skill_so_gasta_quando_vira_a_falha(self):
        alvo = [I.Monstro("Saco", 25, -20, "1d1", 4000)]  # +12: falta 3 no d20 de 10
        real = motor.rolar_dano
        for dado, acerta in ((9, True), (1, False)):
            async with NoCombate(
                ("bardo", {"grande_final": "peerless_skill", "inspiracao_t2": "inspira_save"}),
                monstros=alvo,
            ) as c:
                with patch.object(motor, "rolar_d20", return_value=10), patch.object(
                    motor, "rolar_dano",
                    lambda e, rng=None, **k: dado if e == "1d10" else real(e, rng, **k),
                ):
                    estado = await c.agir()
                usos = await db.usos_da_run(c.bancada.conn, c.bancada.run_id, 1)
                self.assertEqual(sum(usos.values()), int(acerta), usos)
                self.assertEqual(estado.inimigos[0].hp_atual < 4000, acerta)

    async def test_peerless_skill_vale_na_pericia(self):
        real = motor.rolar_dano
        for dado, passa in ((9, True), (1, False)):
            async with NoCombate(("bardo", {"grande_final": "peerless_skill"})) as c:
                await c.estado()
                teste = motor.ResultadoTeste(
                    user_id=1, personagem="P1", pericia="Atletismo", d20=5,
                    modificador=5, cd=13,
                )
                with patch.object(
                    motor, "rolar_dano",
                    lambda e, rng=None, **k: dado if e == "1d10" else real(e, rng, **k),
                ):
                    await c.cog._socorrer_o_teste(c.run, teste)
                self.assertEqual(teste.passou, passa)
                usos = await db.usos_da_run(c.bancada.conn, c.bancada.run_id, 1)
                self.assertEqual(sum(usos.values()), int(passa))

    async def test_battle_magic_lanca_e_ataca(self):
        async with NoCombate(("bardo", {"grande_final": "battle_magic",
                                        "magia_bardo_t1": "healing_word"})) as c:
            with patch.object(motor, "rolar_d20", return_value=10):
                await db.definir_hp(c.bancada.conn, c.bancada.run_id, 1, 10)
                estado = await c.agir(1, "healing_word", [1])
            self.assertGreater(estado.combatente(1).hp_atual, 10)
            self.assertLess(estado.inimigos[0].hp_atual, 4000)
            self.assertEqual(estado.rodada, 2)


if __name__ == "__main__":
    unittest.main()
