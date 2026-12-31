# Rodada de balanceamento

**Este arquivo é gerado.** Ele sai de `tools/balanco.py`, que mede o jogo
rodando o motor de verdade. Para refazer depois de mexer num número:

```
.venv/Scripts/python.exe tools/balanco.py
```

## Como ler

O **dano por rodada** sai de `motor.atacar_inimigo`, 20 mil rolagens por
célula, contra a CA da criatura típica do tier. Não é fórmula: é o que
acontece na mesa, com 1 natural errando e crítico dobrando dados.

A criatura típica sai do bestiário de 799 (Monster Manual
e livros de `data/criaturas/`) — a mediana da faixa de CR que cada tier
encontra, não um número escolhido a dedo:

| Tier | CA | Ataque | Dano/rodada |
|---|---|---|---|
| T1 | 12 | +4 | 6 |
| T2 | 14 | +5 | 11 |
| T3 | 16 | +7 | 16 |
| T4 | 17 | +9 | 22 |
| T5 | 18 | +12 | 24 |
| T6 | 20 | +14 | 28 |

Cada classe é medida no seu **teto**: as escolhas de tier são resolvidas
para maximizar o que está sendo medido, porque é o teto que diz se uma
classe está absurda.

O que esta conta **não** sabe medir: reação que socorre um teste falhado,
vantagem, e efeito que não vira HP. Essas aparecem com valor zero e uma
nota — nunca como "fraca".

## Dano por rodada

| Classe | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| Guerreiro | 6.6 | 9.7 | 18.2 | 21.1 | 25.6 | 35.7 |
| Paladino | 6.6 | 9.0 | 16.7 | 16.8 | 19.3 | 24.6 |
| Bárbaro | 4.9 | 7.1 | 14.4 | 14.3 | 18.1 | 22.8 |
| Feiticeiro | 4.1 | 5.5 | 9.0 | 9.0 | 16.5 | 19.3 |
| Ladino | 7.3 | 9.9 | 11.5 | 14.3 | 18.1 | 19.1 |
| Clérigo | 3.4 | 5.5 | 8.3 | 12.0 | 16.2 | 18.9 |
| Artífice | 4.1 | 4.1 | 12.2 | 12.1 | 17.2 | 18.6 |
| Mago | 4.2 | 5.6 | 9.1 | 14.8 | 15.7 | 18.4 |
| Bruxo | 4.1 | 7.6 | 9.7 | 12.8 | 17.8 | 16.8 |
| Monge | 4.7 | 5.5 | 12.8 | 14.0 | 16.7 | 16.8 |
| Patrulheiro | 5.9 | 6.1 | 14.1 | 14.0 | 15.4 | 16.0 |
| Xamã | 4.7 | 4.7 | 10.1 | 12.8 | 15.3 | 15.6 |
| Druida | 3.4 | 4.8 | 7.6 | 10.7 | 11.4 | 13.8 |
| Bardo | 2.6 | 4.0 | 4.9 | 4.9 | 7.8 | 7.3 |

Espalhamento por tier:

| Tier | Piso | Teto | Razão |
|---|---|---|---|
| T1 | 2.6 (Bardo) | 7.3 (Ladino) | 2.8x |
| T2 | 4.0 (Bardo) | 9.9 (Ladino) | 2.5x |
| T3 | 4.9 (Bardo) | 18.2 (Guerreiro) | 3.7x |
| T4 | 4.9 (Bardo) | 21.1 (Guerreiro) | 4.3x |
| T5 | 7.8 (Bardo) | 25.6 (Guerreiro) | 3.3x |
| T6 | 7.3 (Bardo) | 35.7 (Guerreiro) | 4.9x |

## Durabilidade: rodadas de pé sob a criatura de referência

| Classe | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| Guerreiro | 8.7 | 10.1 | 8.9 | 7.6 | 7.0 | 6.6 |
| Paladino | 8.7 | 8.9 | 7.9 | 6.8 | 6.5 | 6.1 |
| Bárbaro | 7.7 | 7.8 | 7.2 | 6.3 | 6.1 | 5.9 |
| Clérigo | 6.3 | 7.0 | 6.2 | 5.4 | 5.1 | 4.8 |
| Monge | 6.3 | 6.3 | 5.6 | 4.9 | 4.7 | 4.4 |
| Xamã | 6.3 | 6.3 | 5.6 | 4.9 | 4.7 | 4.4 |
| Artífice | 7.0 | 6.3 | 5.6 | 4.9 | 4.7 | 4.4 |
| Patrulheiro | 6.3 | 5.8 | 5.3 | 4.4 | 4.3 | 4.2 |
| Druida | 6.3 | 5.6 | 5.1 | 4.5 | 4.3 | 4.1 |
| Ladino | 5.7 | 5.6 | 4.7 | 4.1 | 4.1 | 3.9 |
| Bruxo | 5.8 | 5.1 | 4.7 | 4.1 | 4.1 | 3.9 |
| Bardo | 5.8 | 4.8 | 4.3 | 3.5 | 3.5 | 3.3 |
| Mago | 4.2 | 4.1 | 3.8 | 3.3 | 3.3 | 3.2 |
| Feiticeiro | 4.2 | 4.1 | 3.8 | 3.3 | 3.3 | 3.2 |

## Cura devolvida ao grupo, por masmorra Média (HP)

**Tier 3:**

| Classe | HP por masmorra |
|---|---|
| Bruxo | 166 |
| Clérigo | 134 |
| Bardo | 58 |
| Xamã | 51 |
| Guerreiro | 42 |
| Paladino | 19 |
| Artífice | 19 |
| Druida | 19 |

**Tier 5:**

| Classe | HP por masmorra |
|---|---|
| Bardo | 275 |
| Bruxo | 270 |
| Clérigo | 244 |
| Druida | 213 |
| Xamã | 119 |
| Guerreiro | 67 |
| Artífice | 65 |
| Paladino | 42 |

**Tier 6:**

| Classe | HP por masmorra |
|---|---|
| Bardo | 327 |
| Bruxo | 322 |
| Clérigo | 290 |
| Druida | 253 |
| Xamã | 142 |
| Guerreiro | 80 |
| Artífice | 77 |
| Paladino | 50 |

## Ameaça: fatia da atenção das criaturas

Num grupo de cinco onde os outros quatro estão no piso.

| Classe | Ameaça | Abertura | +5 (rodada média) | +10 (rodada boa) |
|---|---|---|---|---|
| Bárbaro | 12 | 38.0% | 42.2% | 45.3% |
| Guerreiro | 12 | 38.0% | 42.2% | 45.3% |
| Paladino | 10 | 35.9% | 40.6% | 44.2% |
| Patrulheiro | 8 | 33.3% | 38.9% | 42.9% |
| Xamã | 8 | 33.3% | 38.9% | 42.9% |
| Druida | 8 | 33.3% | 38.9% | 42.9% |
| Monge | 6 | 30.2% | 37.0% | 41.4% |
| Clérigo | 6 | 30.2% | 37.0% | 41.4% |
| Bruxo | 6 | 30.2% | 37.0% | 41.4% |
| Artífice | 4 | 26.1% | 34.7% | 39.8% |
| Mago | 4 | 26.1% | 34.7% | 39.8% |
| Feiticeiro | 4 | 26.1% | 34.7% | 39.8% |
| Bardo | 4 | 26.1% | 34.7% | 39.8% |
| Ladino | 2 | 20.0% | 31.9% | 38.0% |

O uniforme seria 20%. A abertura é só a classe; as outras duas
colunas são a mesma classe depois de uma rodada em que ela moveu HP.
A ameaça do HP movido vale **uma rodada** e esfria, então a tabela não
acumula: ela mostra o teto de uma rodada, não o fim do combate.

Os `+5` e `+10` saem da medição de 2026-12-19
(33559 ações): a ação média move 8.8%
da poça do lado afetado e a de p90 move 17.8%, que a
escala (55) converte nesses pontos.

> A medição é de um código anterior a este. Rode
> `tools/medir_ameaca.py` para saber se ela continua valendo.

## Perícia: melhor modificador por tier

| Classe | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| Ladino | +10 | +12 | +13 | +15 | +16 | +18 |
| Druida | +5 | +10 | +11 | +13 | +14 | +16 |
| Monge | +5 | +7 | +8 | +12 | +13 | +15 |
| Bárbaro | +5 | +7 | +8 | +10 | +11 | +13 |
| Guerreiro | +5 | +7 | +8 | +10 | +11 | +13 |
| Patrulheiro | +5 | +7 | +8 | +10 | +11 | +13 |
| Paladino | +5 | +7 | +8 | +10 | +11 | +13 |
| Xamã | +5 | +7 | +8 | +10 | +11 | +13 |
| Clérigo | +5 | +7 | +8 | +10 | +11 | +13 |
| Artífice | +5 | +7 | +8 | +10 | +11 | +13 |
| Mago | +5 | +7 | +8 | +10 | +11 | +13 |
| Bruxo | +5 | +7 | +8 | +10 | +11 | +13 |
| Feiticeiro | +5 | +7 | +8 | +10 | +11 | +13 |
| Bardo | +5 | +7 | +8 | +10 | +11 | +13 |

## Habilidades: valor em HP-equivalente por masmorra

Uso × frequência de recarga. `>>` marca o que está acima de 2,5× a
mediana do tier, e `<<` o que está abaixo de 2,5× para baixo.

### Tier 1 — mediana 17 HP-eq, 28 ativas

|  | Classe | Habilidade | Por masmorra | Conta | De onde vem |
|---|---|---|---|---|---|
| >> | Feiticeiro | Chromatic Orb | 51 | 18 × 2.84 | 18 de dano |
| >> | Feiticeiro | Burning Hands | 46 | 16 × 2.84 | 16 de dano |
| >> | Bárbaro | Rage | 46 | 15 × 3.08 | 9 de dano cortado; dano extra enquanto dura |
|  | Clérigo | Guiding Bolt | 40 | 14 × 2.84 | 14 de dano |
|  | Mago | Thunderwave | 40 | 14 × 2.84 | 14 de dano |
|  | Bruxo | Arms of Hadar | 33 | 11 × 3.08 | 11 de dano |
|  | Patrulheiro | Marca do Cacador | 32 | 10 × 3.08 | 10 de dado extra enquanto dura |
|  | Mago | Magic Missile | 30 | 10 × 2.84 | 10 de dano |
|  | Druida | Wild Shape — Lobo | 22 | 16 × 1.42 | 16 da forma em 3 rodadas; inclui ataque ao transformar |
|  | Artífice | Thunderwave | 20 | 14 × 1.42 | 14 de dano |
|  | Bruxo | Charm Person | 18 | 6 × 3.08 | 6 de dano negado (1 turno(s) de criatura) |
|  | Guerreiro | Second Wind | 18 | 6 × 3.08 | 6 de cura |
|  | Xamã | Tradicao xamanica — espiritual | 17 | 12 × 1.42 | 6 de cura; 6 de THP |
|  | Mago | Sleep | 17 | 12 × 1.42 | 12 de dano negado (2 turno(s) de criatura) |
|  | Bardo | Charm Person | 17 | 12 × 1.42 | 12 de dano negado (2 turno(s) de criatura) |
|  | Feiticeiro | Dissonant Whispers | 17 | 12 × 1.42 | 6 de dano; 6 de dano negado (1 turno(s) de criatura) |
|  | Bardo | Dissonant Whispers | 17 | 12 × 1.42 | 6 de dano; 6 de dano negado (1 turno(s) de criatura) |
|  | Clérigo | Cure Wounds | 16 | 6 × 2.84 | 6 de cura |
|  | Druida | Wild Shape — Urso | 15 | 10 × 1.42 | 10 da forma em 3 rodadas; inclui ataque ao transformar |
|  | Druida | Wild Shape — Aranha | 13 | 10 × 1.42 | 10 da forma em 3 rodadas; inclui ataque ao transformar |
|  | Bardo | Healing Word | 11 | 4 × 2.84 | 4 de cura |
|  | Bruxo | Hex | 11 | 4 × 3.08 | 4 de dado extra enquanto dura |
|  | Xamã | Tradicao xamanica — marcial | 10 | 7 × 1.42 | 4 de golpe a mais; 4 de THP |
|  | Clérigo | Command | 9 | 6 × 1.42 | 6 de dano negado (1 turno(s) de criatura) |
|  | Paladino | Cura pelas Maos | 8 | 6 × 1.42 | 6 de cura |
|  | Artífice | Cure Wounds | 8 | 6 × 1.42 | 6 de cura |
| << | Monge | Flurry of Blows | 0 | 0 × 1.42 | efeito que esta conta não cobre (reação, vantagem) |
| << | Artífice | Faerie Fire | 0 | 0 × 1.42 | efeito que esta conta não cobre (reação, vantagem) |

### Tier 2 — mediana 0 HP-eq, 4 ativas

|  | Classe | Habilidade | Por masmorra | Conta | De onde vem |
|---|---|---|---|---|---|
| >> | Ladino | Marca Fatal | 19 | 6 × 3.08 | 6 de marca em 3 rodadas |
|  | Bardo | Inspiracao — no ataque | 0 | 0 × 4.26 | efeito que esta conta não cobre (reação, vantagem) |
|  | Bardo | Inspiracao — na resistencia | 0 | 0 × 4.26 | efeito que esta conta não cobre (reação, vantagem) |
|  | Bardo | Inspiracao — na pericia | 0 | 0 × 4.26 | efeito que esta conta não cobre (reação, vantagem) |

### Tier 3 — mediana 48 HP-eq, 25 ativas

|  | Classe | Habilidade | Por masmorra | Conta | De onde vem |
|---|---|---|---|---|---|
| >> | Bruxo | Hypnotic Pattern | 296 | 96 × 3.08 | 96 de dano negado (6 turno(s) de criatura) |
| >> | Bruxo | Hunger of Hadar | 201 | 65 × 3.08 | 17 de dano; 48 de dano negado (3 turno(s) de criatura) |
| >> | Mago | Fireball | 185 | 65 × 2.84 | 65 de dano |
| >> | Bruxo | Healing Light | 166 | 27 × 6.16 | 27 de cura |
|  | Druida | Call Lightning | 109 | 77 × 1.42 | 77 de dano |
|  | Bardo | Hypnotic Pattern | 96 | 96 × 1.00 | 96 de dano negado (6 turno(s) de criatura) |
|  | Bardo | Aid | 96 | 68 × 1.42 | 22 de cura no grupo; 45 de THP |
|  | Clérigo | Mass Healing Word | 96 | 34 × 2.84 | 34 de cura no grupo |
|  | Feiticeiro | Lightning Bolt | 92 | 65 × 1.42 | 65 de dano |
|  | Xamã | Danca totemica | 82 | 58 × 1.42 | 22 de cura no grupo; 35 de THP |
|  | Mago | Fly | 68 | 24 × 2.84 | 24 de dano cortado |
|  | Mago | Hypnotic Pattern | 48 | 48 × 1.00 | 48 de dano negado (3 turno(s) de criatura) |
|  | Clérigo | Hypnotic Pattern | 48 | 48 × 1.00 | 48 de dano negado (3 turno(s) de criatura) |
|  | Clérigo | Spirit Guardians | 45 | 22 × 2.00 | 22 de dano |
|  | Guerreiro | Action Surge | 43 | 14 × 3.08 | 14 de golpe a mais |
|  | Paladino | Golpe Divino | 42 | 14 × 3.08 | 14 de golpe a mais |
|  | Druida | Conjure Animals | 40 | 28 × 1.42 | 28 de aliado conjurado |
|  | Feiticeiro | Grilhoes Planares | 39 | 27 × 1.42 | 14 de dano; 14 sangrando |
|  | Bardo | Invisibility | 34 | 24 × 1.42 | 24 de dano cortado |
|  | Feiticeiro | Haste | 33 | 23 × 1.42 | um ataque a mais enquanto dura |
|  | Monge | Stunning Strike | 23 | 16 × 1.42 | 16 de dano negado (1 turno(s) de criatura) |
| << | Druida | Aura of Vitality | 19 | 14 × 1.42 | 14 de regeneração |
| << | Patrulheiro | Rajada do Cacador | 9 | 6 × 1.42 | 6 de golpe a mais |
| << | Ladino | Furtividade | 0 | 0 × 3.08 | efeito que esta conta não cobre (reação, vantagem) |
| << | Bárbaro | Reckless Attack | 0 | 0 × 3.08 | efeito que esta conta não cobre (reação, vantagem) |

### Tier 4 — mediana 0 HP-eq, 6 ativas

|  | Classe | Habilidade | Por masmorra | Conta | De onde vem |
|---|---|---|---|---|---|
| >> | Bárbaro | Relentless | 42 | 14 × 3.08 | 14 de THP |
|  | Bruxo | Dark One's Own Luck | 0 | 0 × 3.08 | efeito que esta conta não cobre (reação, vantagem) |
|  | Druida | Pressagio | 0 | 0 × 1.42 | efeito que esta conta não cobre (reação, vantagem) |
|  | Artífice | Flash of Genius | 0 | 0 × 1.42 | efeito que esta conta não cobre (reação, vantagem) |
|  | Patrulheiro | Sobrevivente — socorro | 0 | 0 × 1.00 | efeito que esta conta não cobre (reação, vantagem) |
|  | Paladino | Lider Sagrado — socorro | 0 | 0 × 1.00 | efeito que esta conta não cobre (reação, vantagem) |

### Tier 5 — mediana 68 HP-eq, 26 ativas

|  | Classe | Habilidade | Por masmorra | Conta | De onde vem |
|---|---|---|---|---|---|
| >> | Bruxo | Hold Monster | 222 | 72 × 3.08 | 72 de dano negado (3 turno(s) de criatura) |
| >> | Druida | Mass Cure Wounds | 181 | 128 × 1.42 | 128 de cura no grupo |
| >> | Clérigo | Mass Cure Wounds | 181 | 128 × 1.42 | 128 de cura no grupo |
| >> | Bardo | Mass Cure Wounds | 181 | 128 × 1.42 | 128 de cura no grupo |
|  | Mago | Cone of Cold | 158 | 112 × 1.42 | 112 de dano |
|  | Feiticeiro | Cone of Cold | 158 | 112 × 1.42 | 112 de dano |
|  | Bruxo | Synaptic Static | 134 | 43 × 3.08 | 43 de dano |
|  | Clérigo | Flame Strike | 108 | 108 × 1.00 | 108 de dano |
|  | Bruxo | Summon Greater Demon | 103 | 33 × 3.08 | 33 de aliado conjurado |
|  | Mago | Hold Monster | 102 | 72 × 1.42 | 72 de dano negado (3 turno(s) de criatura) |
|  | Bardo | Otto's Irresistible Dance | 102 | 72 × 1.42 | 72 de dano negado (3 turno(s) de criatura) |
|  | Patrulheiro | Cacador Supremo | 77 | 54 × 1.42 | 54 de dado extra enquanto dura |
|  | Clérigo | Dominate Person | 68 | 48 × 1.42 | 48 de dano negado (2 turno(s) de criatura) |
|  | Druida | Conjure Elemental | 66 | 46 × 1.42 | 46 de aliado conjurado |
|  | Guerreiro | Action Mastery | 57 | 19 × 3.08 | 19 de golpe a mais |
|  | Bardo | Animate Objects | 53 | 38 × 1.42 | 38 de aliado conjurado |
|  | Feiticeiro | Dimension Door | 51 | 36 × 1.42 | 36 de dano cortado |
|  | Paladino | Avatar da Luz | 41 | 41 × 1.00 | 11 de regeneração; dano extra enquanto dura |
|  | Xamã | Guerreiros ancioes | 36 | 36 × 1.00 | 36 de cura no grupo |
|  | Artífice | Arcane Jolt — restaurador | 34 | 11 × 3.08 | 11 de cura |
| << | Artífice | Arcane Jolt — destrutivo | 22 | 7 × 3.08 | 7 de golpe a mais |
| << | Feiticeiro | Polymorph | 21 | 15 × 1.42 | 15 da forma em 3 rodadas |
| << | Monge | Perfect Strike | 21 | 7 × 3.08 | 7 de golpe a mais |
| << | Bárbaro | Brutal Strike | 6 | 6 × 1.00 | 6 de golpe a mais |
| << | Mago | Circle of Power | 0 | 0 × 1.42 | efeito que esta conta não cobre (reação, vantagem) |
| << | Druida | Antilife Shell | 0 | 0 × 1.42 | efeito que esta conta não cobre (reação, vantagem) |

### Tier 6 — mediana 34 HP-eq, 2 ativas

|  | Classe | Habilidade | Por masmorra | Conta | De onde vem |
|---|---|---|---|---|---|
|  | Mago | Contingencia | 34 | 24 × 1.42 | 24 de THP |
| << | Monge | Deflect Energy | 0 | 0 × 1.00 | efeito que esta conta não cobre (reação, vantagem) |

## O escopo de recarga se autocorrige

Por uso, quem recarrega por incursão é o mais forte; multiplicado pela
frequência, os três escopos encostam. Isto é desenho funcionando.

| Escopo | Ativas | Mediana por uso | Usos/masmorra | Mediana por masmorra |
|---|---|---|---|---|
| combate | 18 | 14 | 3.08 | 42 |
| descanso | 47 | 18 | 1.42 | 26 |
| incursao | 8 | 44 | 1.00 | 44 |

### A mesma magia com disponibilidade diferente

Mesmo nome, mesmo efeito, escopo de recarga diferente entre classes:

| Magia | Classe | Tier | Recarga | Usos/masmorra |
|---|---|---|---|---|
| Charm Person | Bruxo | T1 | 1x por combate | 3.08 |
| Charm Person | Bardo | T1 | 1x por descanso | 1.42 |
| Hold Monster | Bruxo | T5 | 1x por combate | 3.08 |
| Hold Monster | Mago | T5 | 1x por descanso | 1.42 |
| Hypnotic Pattern | Bruxo | T3 | 1x por combate | 3.08 |
| Hypnotic Pattern | Clérigo | T3 | 1x por incursao | 1.00 |
| Hypnotic Pattern | Mago | T3 | 1x por incursao | 1.00 |
| Hypnotic Pattern | Bardo | T3 | 1x por incursao | 1.00 |

## Tier que não melhora nada ofensivo

Nenhum: toda passagem de tier melhora acerto ou dano.

## Testes de sala

As 26 salas de teste do conteúdo caem em faixas fechadas, com
CD e alvo de progresso acoplados:

| CD | Alvo de progresso | Salas | Fatia |
|---|---|---|---|
| 12 | 10 | 6 | 23% |
| 15 | 10 | 16 | 62% |
| 18 | 10 | 4 | 15% |

A CD escrita é a do tier 1. A que o grupo rola sobe com o tier, pelo
mesmo passo do bônus de proficiência (`rules.AJUSTE_DE_CD_POR_TIER`),
e é por isso que a chance fica igual nos seis tiers — uma sala
difícil quer dizer a mesma coisa em qualquer incursão.

Chance de um grupo de cinco superar a sala, cada um rolando uma vez:

| Tier | Mod típico | Base 12 | Base 15 | Base 18 |
|---|---|---|---|---|
| T1 | +5 | CD 12 · 91% | CD 15 · 68% | CD 18 · 29% |
| T2 | +7 | CD 14 · 91% | CD 17 · 68% | CD 20 · 29% |
| T3 | +8 | CD 15 · 91% | CD 18 · 69% | CD 21 · 29% |
| T4 | +10 | CD 17 · 91% | CD 20 · 69% | CD 23 · 29% |
| T5 | +11 | CD 18 · 91% | CD 21 · 69% | CD 24 · 29% |
| T6 | +13 | CD 20 · 91% | CD 23 · 69% | CD 26 · 29% |
