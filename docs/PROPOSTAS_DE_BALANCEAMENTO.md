# Pacote de balanceamento de 31/12/2026

**Aprovado e aplicado, menos a parte 5** (incursões do T4), que fica para o ajuste
das dungeons. "Hoje" quer dizer antes do pacote. Os números vêm das
incursões reais do bot, com o grupo fugindo do combate: 3.000 masmorras por tier
e sementes novas na confirmação. Os pontos são a vitória dos grupos com a classe
menos a dos grupos sem ela; a margem é de uns 2 pontos por classe. As tabelas são
da simulação das propostas, com as incursões do T4 trocadas; a medição do jogo
como ele ficou está em `FORCA_DAS_CLASSES.md`.

## O resultado do pacote recomendado

Cada classe com as melhores escolhas dela:

| | T1 | T2 | T3 | T4 | T5 |
|---|---|---|---|---|---|
| Diferença entre classes, hoje | −5 a +7 | −10 a +11 | −13 a +12 | −6 a +5 | −8 a +15 |
| Com o pacote | −5 a +5 | −5 a +7 | −5 a +5 | −5 a +7 | −5 a +9 |
| Vitória do grupo, hoje | 82% | 81% | 68% | 91% | 79% |
| Com o pacote | 85% | 88% | 77% | 87% | 84% |

Com escolhas sorteadas a diferença é maior, hoje e depois. No T3 ela vai de
−13 a +14 para −10 a +11; no T5, de −11 a +21 para −6 a +10.

O T6 não foi medido, porque ainda não tem incursão.

## 1. Defeitos do bot

| O quê | Hoje | Proposta |
|---|---|---|
| Magias que tiram a vez (Sleep, Command, Hold Monster...) | Não tiram nada de quem já agiu na rodada; Hold Monster promete 3 vezes e tira 2 | Valem a partir da próxima vez da criatura, como o texto diz |
| Guiding Bolt, "próxima rodada" | Mesmo defeito, na vantagem do grupo | Vale na próxima vez de cada um do grupo |
| Brutal Strike (Bárbaro T5) | Nunca pode ser usado: exige o Reckless Attack ligado, que vence na virada da rodada | Tirar a exigência e ajustar o texto. Vale uns +1 ponto |
| Recuperar o fôlego (descanso duro) | 20% de cura + 10% de vida temporária, que o combate seguinte zera | Cura 30%. Vale uns +1 ponto no T5 |

O conserto do controle sozinho dá a grupos com Mago, Bardo ou Clérigo de 3 a 5
pontos no T3 e uns 4 no T5. O pacote foi medido contando com ele.

## 2. Classes fracas

**De 1x para 2x**, mantendo "por descanso" ou "por incursão":

- Clérigo: Cure Wounds, Guiding Bolt, Spirit Guardians, Mass Healing Word
- Mago: Magic Missile, Thunderwave, Fireball, Fly
- Feiticeiro: Chromatic Orb, Burning Hands
- Bardo: Healing Word

**Dano básico:**

| Classe | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|
| Clérigo | 1d8 → 1d8+3 | 2d8 → 2d8+3 | 2d8 → 2d8+4 | 3d8 → 3d8+4 | 3d8 → 3d8+5 |
| Mago | 1d10 → 1d10+2 | 2d10 → 2d10+2 | – | – | – |
| Feiticeiro | 1d10 → 1d10+2 | 2d10 → 2d10+2 | 2d10 → 2d10+2 | – | – |
| Bardo | 1d6 → 1d6+2 | – | – | – | – |
| Bruxo | 1d10 → 1d10+2 | – | – | – | – |
| Patrulheiro | – | 1d8+4 → 1d8+6 | 1d8+5 → 1d8+6 | 1d8+5 → 1d8+7 | 1d10+6 → 1d10+7 |
| Monge | – | 1d8+4 → 1d8+5 | 1d8+5 → 1d8+6 | 1d10+5 → 1d10+6 | 1d10+6 → 1d10+7 |
| Artífice | – | 2d10 → 2d10+2 | 2d10 → 2d10+2 | 3d10 → 3d10+2 | – |

## 3. Classe forte

| O quê | Hoje | Proposta |
|---|---|---|
| Dança totêmica (Xamã), vida temporária do grupo | 4d6 | 2d6 |

É o único corte. Os de Ladino, Paladino, Guerreiro e Feiticeiro foram testados e
quase não mudam nada depois que as fracas sobem.

## 4. Escolhas que são armadilha, ou obrigatórias

A coluna de pontos compara a opção com as outras da mesma decisão.

| Opção | Proposta | Pontos |
|---|---|---|
| Antilife Shell (Druida T5) | O grupo todo leva metade do dano por 2 rodadas | −10 → +3 |
| Fly (Mago T3) | Três aliados levam metade do dano por 3 rodadas | −9 → 0 |
| Invisibility (Bardo T3) | Dois aliados, com vantagem e metade do dano, por 3 rodadas | −11 → +6 |
| Dimension Door (Feiticeiro T5) | Ele e um aliado, metade do dano por 3 rodadas, e ele ainda ataca | −10 → −1 |
| Dominate Person (Clérigo T5) | O alvo também perde as duas próximas vezes | −13 → −5 |
| Healing Light (Bruxo T3) | 2x por combate, cura 60% (era 1x, 40%) | −10 → 0 com 3x; com 2x, menos |
| Conjure Animals (Druida T3) | O bando cresce: T4 55 HP, 3d6+5, ataque +9; T5 80 HP, 5d6+5, ataque +10 | T5: −14 → −3 |
| Quickened Spell (Feiticeiro T4) | Uma magia rápida por rodada (era sem limite) | T5: +12 → +6 |

"Sair da mira" não protege: as criaturas concentram os golpes em quem sobrou.
Por isso quatro dessas magias passam a cortar o dano. O corte não acumula; vale
só o maior.

## 5. Incursões do T4 (não aplicado)

Três das quatro são quase vitória certa. Só mudam as criaturas do combate final,
com os números do bestiário:

| Incursão | Combate final proposto | Vitória hoje → com o pacote |
|---|---|---|
| A Cripta do Vórtice | Observador, 2 Nothics e **2 Zumbis Beholder** | 98% → 88% |
| A Maré Sonhadora | Aboleth, **1 Elemental da Água e 3 Chuuls** | 98% → 90% |
| A Brecha de Fogo Pálido | Diabo Ósseo, Vrock e **3 Diabos Barbados** (eram 2) | 97% → 93% |
| O Sino de Ferro | Não muda | 70% → 79% |

## O que foi decidido

1. **Dificuldade:** o jogo ficou mais fácil no T2, no T3 e no T5. As dungeons
   serão ajustadas depois.
2. **Magias de controle em 1x:** Sleep, Command, Hypnotic Pattern (Mago e
   Clérigo), Charm Person e Dissonant Whispers não dobraram. Em 2x, um grupo só
   de controladores fazia o chefe do T5 perder 88% das vezes dele, contra 82% em
   1x e 74% antes do pacote.
3. **Healing Light em 2 usos.**

## O que continua fora do alvo

- Xamã +9 e Guerreiro +7 no T5; Guerreiro +7 no T2; Mago +7 no T4.
- Com escolhas sorteadas: Paladino +11 e Artífice −10 no T3.
- Forçar a marcha e Queimar as reservas (descanso duro) custam 21 e 41 pontos no
  T5 contra o fôlego, porque a Exaustão cai nos cinco. Exaustão em um só reduz
  isso para 3 e 7, mas ficou fora: quem já tem 4 pontos sairia da incursão.
- Um controle curto encurta um longo que já está no alvo (`aplicar_efeito`
  substitui o prazo). Defeito antigo; consertar deixa o chefe ainda mais preso.
