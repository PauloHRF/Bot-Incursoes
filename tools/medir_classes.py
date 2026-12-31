"""Qual classe, escolha ou habilidade está forte demais — na incursão inteira.

    python tools/medir_classes.py --tier 3
    python tools/medir_classes.py --masmorras 6000 --saida docs/FORCA_DAS_CLASSES.md

Joga as incursões que existem em `data/incursoes`, com as criaturas como estão no
jogo e o grupo fugindo do combate sempre que pode. Tier sem incursão escrita não
é medido.

Sorteia grupos de cinco classes DIFERENTES e compara as vitórias dos grupos COM
aquela classe e dos grupos SEM ela. (Contra a média geral a diferença sairia
encolhida em um terço: a média inclui a própria classe.) Cada masmorra informa sobre cinco classes de uma
vez, e nenhuma depende de um grupo-base escolhido a dedo.

Três passos por tier: compara as opções de cada escolha; compara as classes,
cada uma com as melhores opções dela; e tira uma habilidade de cada vez, para
ver quanto ela vale.
"""
from __future__ import annotations

import argparse
import asyncio
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import math
import os
from pathlib import Path
import random
import statistics
import sys

RAIZ = Path(__file__).resolve().parents[1]
for pasta in (str(RAIZ), str(RAIZ / "tools")):
    if pasta not in sys.path:
        sys.path.insert(0, pasta)

from src import classes as cl, incursoes as I  # noqa: E402
from tools.simulacao import masmorra as M, medidor  # noqa: E402

GRUPO = 5
LOTE = 25
# Diferença, em pontos de vitória, que vale a pena olhar. Abaixo disso um grupo
# não percebe jogando.
FORA_DA_CURVA = 10


# ------------------------------------------------------------- as masmorras
def incursoes_do_tier() -> dict[int, list]:
    saida = defaultdict(list)
    for i in I.carregar_todas(RAIZ / "data" / "incursoes").values():
        saida[i.tier].append(i)
    return dict(sorted(saida.items()))


def _lote(pedido) -> list:
    return asyncio.run(_jogar(*pedido))


async def _jogar(tier, semente, quantas, melhores, tirar, prudente):
    rng = random.Random(semente)
    incursoes = incursoes_do_tier()[tier]
    bancos = I.carregar_bancos(RAIZ / "data" / "bancos")
    saida = []
    for _ in range(quantas):
        fichas = [M.sortear_ficha(c, tier, rng, (melhores or {}).get(c))
                  for c in rng.sample(sorted(cl.CLASSES), GRUPO)]
        fora = {}
        if tirar:
            for uid, f in enumerate(fichas, 1):
                ativas = [h.id for _t, h in cl.habilidades(f.classe, f.nivel, f.escolhas)
                          if h.acionavel and (h.acao or {}).get("tipo") != "reacao"]
                if ativas and rng.random() < 0.5:
                    fora[uid] = rng.choice(ativas)
        incursao = rng.choice(incursoes)
        caminho = M.tracar_caminho(incursao, bancos[incursao.organizacao], fichas, rng)
        async with M.Masmorra(fichas, caminho, incursao.objetivo.monstros_do_tier(tier),
                              tier=tier, prudente=prudente, proibidas=fora) as m:
            feito = await m.atravessar(random.Random(rng.getrandbits(64)))
        saida.append(([(f.classe, f.escolhas, fora.get(u)) for u, f in enumerate(fichas, 1)],
                      feito, m.testes, incursao.nome, 50 * feito + 50 * m.hp_final))
    return saida


def jogar(piscina, tier, semente, masmorras, melhores=None, tirar=False, prudente=True):
    lotes = [(tier, f"{semente}:{tier}:{i}", LOTE, melhores, tirar, prudente)
             for i in range(math.ceil(masmorras / LOTE))]
    return [r for lote in piscina.map(_lote, lotes) for r in lote]


# --------------------------------------------------------------- as contas
def taxa(feitos) -> tuple[float, float]:
    """Vitórias em % e o erro padrão, em pontos."""
    n = len(feitos)
    p = sum(f >= 1 for f in feitos) / n
    return 100 * p, 100 * math.sqrt(max(p * (1 - p), 1 / n) / n)


def por_opcao(jogos) -> dict:
    """{(classe, decisão): {opção: [(progresso, folga)]}}"""
    saida: dict = defaultdict(lambda: defaultdict(list))
    for grupo, feito, _t, _i, folga in jogos:
        for classe, escolhas, _fora in grupo:
            for decisao, opcao in escolhas.items():
                if isinstance(opcao, list):
                    continue   # as perícias: não são uma opção contra a outra
                saida[classe, decisao][opcao].append((feito, folga))
    return saida


def melhores_de(opcoes) -> dict:
    """A opção de mais folga em cada decisão, por classe.

    Folga é metade o progresso e metade o HP de quem venceu: separa opções
    parecidas com bem menos incursões que a vitória.
    """
    saida: dict = defaultdict(dict)
    for (classe, decisao), itens in opcoes.items():
        saida[classe][decisao] = max(itens, key=lambda o: statistics.fmean(folga for _f, folga in itens[o]))
    return dict(saida)


def contra(com, sem) -> tuple[float, float]:
    """A diferença de vitória entre dois conjuntos, em pontos, e o erro padrão."""
    (a, ea), (b, eb) = taxa(com), taxa(sem)
    return a - b, math.hypot(ea, eb)


def por_classe(jogos) -> dict:
    """{classe: (diferença, erro)} dos grupos com ela contra os grupos sem ela."""
    saida = {}
    for c in cl.CLASSES:
        com, sem = [], []
        for grupo, feito, *_ in jogos:
            (com if any(quem == c for quem, *_ in grupo) else sem).append(feito)
        if com and sem:
            saida[c] = contra(com, sem)
    return saida


def salas_de_teste(jogos) -> dict:
    """{classe: [venceu ou não]} em cada sala de teste que o grupo dela encarou."""
    saida = defaultdict(list)
    for grupo, _feito, testes, *_ in jogos:
        for classe, *_ in grupo:
            saida[classe] += testes
    return saida


def por_habilidade(jogos) -> dict:
    """{(classe, habilidade): (com, sem)}: o quanto o grupo perde sem ela."""
    com, sem = defaultdict(list), defaultdict(list)
    for grupo, feito, *_ in jogos:
        for classe, _escolhas, fora in grupo:
            (sem[classe, fora] if fora else com[classe]).append(feito)
    return {par: (com[par[0]], feitos) for par, feitos in sem.items()}


def fora_da_curva(diferenca: float, erro: float) -> bool:
    """Grande o bastante para importar E para não ser sorte.

    3 erros, e não 2: são mais de cem comparações por rodada, e com 2 umas
    cinco apareceriam fora da curva só pelo sorteio.
    """
    return abs(diferenca) >= FORA_DA_CURVA and abs(diferenca) >= 3 * erro


# --------------------------------------------------------------- o relatório
def medir_tier(piscina, tier, masmorras, semente, prudente=True) -> dict:
    livres = jogar(piscina, tier, f"{semente}:opcoes", masmorras, prudente=prudente)
    opcoes = por_opcao(livres)
    melhores = melhores_de(opcoes)
    classes_ = jogar(piscina, tier, f"{semente}:classes", masmorras, melhores, prudente=prudente)
    ativas = jogar(piscina, tier, f"{semente}:ativas", masmorras, melhores, True, prudente)
    return {"tier": tier, "opcoes": opcoes, "melhores": melhores,
            "classes": classes_, "ativas": por_habilidade(ativas)}


def tabela(cabeca, linhas) -> list[str]:
    return ["| " + " | ".join(cabeca) + " |", "|" + "---|" * len(cabeca),
            *("| " + " | ".join(map(str, linha)) + " |" for linha in linhas), ""]


def _marca(d, e) -> str:
    return ("⬆️" if d > 0 else "⬇️") if fora_da_curva(d, e) else ""


def nome_da_opcao(decisao, opcao) -> str:
    h = cl.POR_ID[decisao]
    return next((o["nome"] for o in h.escolha["opcoes"] if o["id"] == opcao), opcao)


def relatorio(medidas) -> str:
    L = ["# Força das classes na incursão", "",
         "Gerado por `tools/medir_classes.py`; não edite à mão.", "",
         "Grupos de cinco classes sorteadas, sem repetir, jogando as incursões do bot",
         "com as criaturas como estão no jogo. O grupo foge do combate: entre as três",
         "portas, abre a sala de teste em que é melhor.",
         "Os números são **pontos de vitória** a mais com a classe do que sem ela; ⬆️ e",
         f"⬇️ marcam o que passa de {FORA_DA_CURVA} pontos e de três erros padrão.", "",
         "Fora da conta: itens, poções, o jogador que combina com o grupo e os tiers",
         "que ainda não têm incursão.", "",
         f"Código medido: `{medidor.hash_do_modelo()[:12]}`.", ""]
    nome = {c: v.nome for c, v in cl.CLASSES.items()}
    forca: dict = defaultdict(dict)
    testes: dict = defaultdict(list)
    for m in medidas:
        for c, medida in por_classe(m["classes"]).items():
            forca[c][m["tier"]] = medida
        todas = salas_de_teste(m["classes"])
        geral = statistics.fmean(v for vs in todas.values() for v in vs)
        for c, vs in todas.items():
            testes[c].append(100 * (statistics.fmean(vs) - geral))
    tiers = [m["tier"] for m in medidas]
    ordem = sorted(forca, key=lambda c: -statistics.fmean(d for d, _ in forca[c].values()))
    L += ["## Classes, cada uma com as melhores escolhas dela", ""]
    L += tabela(["Classe", *(f"T{t}" for t in tiers), "Média", "Salas de teste"],
                [[nome[c], *(f"{forca[c][t][0]:+.0f} {_marca(*forca[c][t])}".strip() for t in tiers),
                  f"{statistics.fmean(d for d, _ in forca[c].values()):+.0f}",
                  f"{statistics.fmean(testes[c]):+.0f}"] for c in ordem])
    L += ["**Salas de teste** é quanto o grupo vence a mais, em pontos, armadilhas,",
          "eventos e tesouros. Já está dentro da vitória: a coluna só mostra de onde vem.", ""]
    L += [f"Erro padrão: até {max(e for v in forca.values() for _d, e in v.values()):.1f} pontos.", ""]
    L += ["## Incursões", "", "Quanto o grupo sorteado vence cada uma.", ""]
    linhas = []
    for m in medidas:
        feitos = defaultdict(list)
        for _g, feito, _t, incursao, _f in m["classes"]:
            feitos[incursao].append(feito)
        linhas += [[f"T{m['tier']}", i, "%.0f%% ± %.0f" % taxa(v)]
                   for i, v in sorted(feitos.items(), key=lambda x: -taxa(x[1])[0])]
    L += tabela(["Tier", "Incursão", "Vitória"], linhas)
    L += ["### Cada classe em cada incursão", "",
          "O erro aqui é maior: repita com outro `--seed` antes de agir.", ""]
    for m in medidas:
        onde = defaultdict(list)
        for jogo in m["classes"]:
            onde[jogo[3]].append(jogo)
        colunas = {i: por_classe(jogos) for i, jogos in sorted(onde.items())}
        L += tabela([f"T{m['tier']}", *colunas],
                    [[nome[c], *(f"{medida[c][0]:+.0f} ± {medida[c][1]:.0f}" if c in medida else "-"
                                 for medida in colunas.values())] for c in ordem])
    for m in medidas:
        L += [f"## Tier {m['tier']}", "", "### Escolhas", "",
              "Cada opção contra as outras da mesma decisão.", ""]
        linhas = []
        for (c, decisao), itens in sorted(m["opcoes"].items()):
            if len(itens) < 2:
                continue
            feitos = {o: [f for f, _folga in v] for o, v in itens.items()}
            medidas_ = {o: contra(v, [f for outra, w in feitos.items() if outra != o for f in w])
                        for o, v in feitos.items()}
            for o, (d, e) in sorted(medidas_.items(), key=lambda x: -x[1][0]):
                linhas.append([nome[c], cl.POR_ID[decisao].nome, nome_da_opcao(decisao, o),
                               f"{d:+.0f} ± {e:.0f}", _marca(d, e)])
        L += tabela(["Classe", "Decisão", "Opção", "Pontos", ""], linhas)
        L += ["### Habilidades ativas", "",
              "Quanto o grupo perde de vitória quando a classe joga sem ela.", ""]
        linhas = []
        for (c, h), (com, sem) in m["ativas"].items():
            d, e = contra(com, sem)
            linhas.append((d, [nome[c], cl.POR_ID[h].nome, f"{d:+.0f} ± {e:.0f}", _marca(d, e)]))
        L += tabela(["Classe", "Habilidade", "Pontos", ""],
                    [linha for _d, linha in sorted(linhas, key=lambda x: -x[0])])
    return "\n".join(L).rstrip() + "\n"


def main() -> int:
    tiers = incursoes_do_tier()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tier", type=int, nargs="+", choices=tuple(tiers),
                   help="So os tiers que tem incursao (padrao: todos)")
    p.add_argument("--masmorras", type=int, default=3000, help="Por passo e por tier (padrao: 3000)")
    p.add_argument("--seed", default="20261228")
    p.add_argument("--politica", choices=("prudente", "simples"), default="prudente",
                   help="Quem joga; repita com a outra antes de confiar num achado")
    p.add_argument("--saida", type=Path, help="Grava o relatorio em Markdown")
    p.add_argument("--processos", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    args = p.parse_args()
    if args.masmorras < 200:
        p.error("Use pelo menos 200 masmorras: com menos, e so sorteio.")
    medidas = []
    with ProcessPoolExecutor(args.processos) as piscina:
        for tier in args.tier or tiers:
            medidas.append(medir_tier(piscina, tier, args.masmorras, args.seed, args.politica == "prudente"))
            print(f"T{tier} medido", file=sys.stderr, flush=True)
    texto = relatorio(medidas)
    if args.saida:
        args.saida.write_text(texto, encoding="utf-8")
        print(args.saida)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(texto)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
