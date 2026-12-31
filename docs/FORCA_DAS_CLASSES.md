# Força das classes na incursão

Gerado por `tools/medir_classes.py`; não edite à mão.

Grupos de cinco classes sorteadas, sem repetir, jogando as incursões do bot
com as criaturas como estão no jogo. O grupo foge do combate: entre as três
portas, abre a sala de teste em que é melhor.
Os números são **pontos de vitória** a mais com a classe do que sem ela; ⬆️ e
⬇️ marcam o que passa de 10 pontos e de três erros padrão.

Fora da conta: itens, poções, o jogador que combina com o grupo e os tiers
que ainda não têm incursão.

Código medido: `f850820a9732`.

## Classes, cada uma com as melhores escolhas dela

| Classe | T1 | T2 | T3 | T4 | T5 | Média | Salas de teste |
|---|---|---|---|---|---|---|---|
| Paladino | +2 | +4 | +7 | -0 | -0 | +3 | -1 |
| Guerreiro | -0 | +6 | +1 | +2 | +4 | +2 | -2 |
| Ladino | +5 | +7 | -5 | +1 | +2 | +2 | +6 |
| Bárbaro | +1 | +2 | +4 | +1 | +1 | +2 | -1 |
| Xamã | -1 | +1 | +3 | +1 | +1 | +1 | -0 |
| Clérigo | +3 | +1 | +3 | +1 | -3 | +1 | -1 |
| Feiticeiro | +1 | -2 | -1 | -0 | +3 | +0 | -1 |
| Mago | -5 | +0 | -2 | +0 | +4 | -1 | +1 |
| Bruxo | -1 | -5 | +0 | -1 | +3 | -1 | -0 |
| Druida | -2 | +1 | -0 | -2 | -2 | -1 | -0 |
| Bardo | -2 | -6 | +1 | -0 | -0 | -2 | +0 |
| Monge | -2 | -2 | -0 | -1 | -6 | -2 | -0 |
| Patrulheiro | +2 | -3 | -4 | -1 | -5 | -2 | +0 |
| Artífice | -1 | -3 | -6 | -2 | -2 | -3 | -0 |

**Salas de teste** é quanto o grupo vence a mais, em pontos, armadilhas,
eventos e tesouros. Já está dentro da vitória: a coluna só mostra de onde vem.

Erro padrão: até 1.7 pontos.

## Incursões

Quanto o grupo sorteado vence cada uma.

| Tier | Incursão | Vitória |
|---|---|---|
| T1 | O Contrato Rasgado | 87% ± 1 |
| T1 | A Agulha de Vidro | 86% ± 1 |
| T1 | O Posto de Vigia Calado | 82% ± 1 |
| T2 | A Cobrança de Terça | 89% ± 1 |
| T2 | A Sala dos Nomes | 89% ± 1 |
| T2 | O Ossuário de Vael | 88% ± 1 |
| T2 | O Poço dos Olhos | 87% ± 1 |
| T3 | O Segundo Enterro | 79% ± 1 |
| T3 | Ninho do Behir | 75% ± 1 |
| T4 | A Maré Sonhadora | 99% ± 0 |
| T4 | A Brecha de Fogo Pálido | 99% ± 0 |
| T4 | A Cripta do Vórtice | 99% ± 0 |
| T4 | O Sino de Ferro | 86% ± 1 |
| T5 | O Último Trovão | 87% ± 1 |
| T5 | A Coroa em Chamas | 86% ± 1 |

### Cada classe em cada incursão

O erro aqui é maior: repita com outro `--seed` antes de agir.

| T1 | A Agulha de Vidro | O Contrato Rasgado | O Posto de Vigia Calado |
|---|---|---|---|
| Paladino | +2 ± 2 | +0 ± 2 | +3 ± 3 |
| Guerreiro | +2 ± 2 | -4 ± 2 | +1 ± 3 |
| Ladino | +3 ± 2 | +9 ± 2 | +2 ± 3 |
| Bárbaro | +1 ± 2 | +1 ± 2 | +1 ± 3 |
| Xamã | -1 ± 2 | -0 ± 2 | -1 ± 3 |
| Clérigo | +5 ± 2 | +4 ± 2 | +1 ± 3 |
| Feiticeiro | +1 ± 2 | -2 ± 2 | +5 ± 3 |
| Mago | -6 ± 2 | -4 ± 2 | -5 ± 3 |
| Bruxo | -4 ± 2 | -2 ± 2 | +2 ± 3 |
| Druida | -0 ± 2 | -1 ± 2 | -5 ± 3 |
| Bardo | -5 ± 2 | -4 ± 2 | +2 ± 3 |
| Monge | -3 ± 2 | +0 ± 2 | -3 ± 3 |
| Patrulheiro | +5 ± 2 | +2 ± 2 | -0 ± 3 |
| Artífice | -0 ± 2 | -0 ± 2 | -3 ± 3 |

| T2 | A Cobrança de Terça | A Sala dos Nomes | O Ossuário de Vael | O Poço dos Olhos |
|---|---|---|---|---|
| Paladino | +3 ± 2 | +7 ± 2 | +1 ± 2 | +5 ± 2 |
| Guerreiro | +2 ± 2 | +8 ± 2 | +5 ± 2 | +9 ± 2 |
| Ladino | +8 ± 2 | +11 ± 2 | +8 ± 2 | +1 ± 3 |
| Bárbaro | +2 ± 2 | +0 ± 2 | +3 ± 2 | +1 ± 3 |
| Xamã | -3 ± 3 | +2 ± 2 | +5 ± 2 | +1 ± 3 |
| Clérigo | +3 ± 2 | -1 ± 2 | +1 ± 2 | +1 ± 3 |
| Feiticeiro | -4 ± 3 | -2 ± 2 | +3 ± 2 | -5 ± 3 |
| Mago | -0 ± 2 | -4 ± 2 | -0 ± 2 | +5 ± 2 |
| Bruxo | -3 ± 2 | -5 ± 2 | -5 ± 3 | -6 ± 3 |
| Druida | -3 ± 3 | +1 ± 2 | +2 ± 2 | +4 ± 2 |
| Bardo | +1 ± 2 | -7 ± 2 | -10 ± 3 | -9 ± 3 |
| Monge | +0 ± 2 | +1 ± 2 | -6 ± 3 | -1 ± 3 |
| Patrulheiro | -1 ± 2 | -3 ± 2 | -4 ± 3 | -6 ± 3 |
| Artífice | -4 ± 3 | -7 ± 3 | -1 ± 2 | +0 ± 3 |

| T3 | Ninho do Behir | O Segundo Enterro |
|---|---|---|
| Paladino | +1 ± 2 | +14 ± 2 |
| Guerreiro | -0 ± 2 | +2 ± 2 |
| Ladino | -8 ± 2 | -2 ± 2 |
| Bárbaro | +7 ± 2 | +1 ± 2 |
| Xamã | +4 ± 2 | +2 ± 2 |
| Clérigo | +3 ± 2 | +2 ± 2 |
| Feiticeiro | -2 ± 2 | -0 ± 2 |
| Mago | -4 ± 2 | -1 ± 2 |
| Bruxo | -2 ± 2 | +3 ± 2 |
| Druida | +2 ± 2 | -2 ± 2 |
| Bardo | +8 ± 2 | -6 ± 2 |
| Monge | +1 ± 2 | -1 ± 2 |
| Patrulheiro | -5 ± 2 | -3 ± 2 |
| Artífice | -4 ± 2 | -7 ± 2 |

| T4 | A Brecha de Fogo Pálido | A Cripta do Vórtice | A Maré Sonhadora | O Sino de Ferro |
|---|---|---|---|---|
| Paladino | -2 ± 1 | +1 ± 1 | -1 ± 1 | +1 ± 3 |
| Guerreiro | +1 ± 1 | +1 ± 1 | +0 ± 1 | +4 ± 3 |
| Ladino | +0 ± 1 | +1 ± 1 | +1 ± 1 | +4 ± 3 |
| Bárbaro | -0 ± 1 | +1 ± 1 | +0 ± 1 | +4 ± 3 |
| Xamã | +1 ± 1 | -1 ± 1 | +0 ± 1 | +4 ± 3 |
| Clérigo | -1 ± 1 | +0 ± 1 | -0 ± 1 | +5 ± 3 |
| Feiticeiro | -0 ± 1 | -0 ± 1 | +0 ± 1 | +1 ± 3 |
| Mago | +0 ± 1 | -0 ± 1 | -1 ± 1 | +2 ± 3 |
| Bruxo | +2 ± 1 | +1 ± 1 | +0 ± 1 | -5 ± 3 |
| Druida | -1 ± 1 | -1 ± 1 | -0 ± 1 | -4 ± 3 |
| Bardo | +0 ± 1 | -0 ± 1 | -0 ± 1 | -1 ± 3 |
| Monge | +1 ± 1 | -3 ± 1 | +1 ± 1 | -3 ± 3 |
| Patrulheiro | +0 ± 1 | +1 ± 1 | +0 ± 1 | -5 ± 3 |
| Artífice | -2 ± 1 | +1 ± 1 | -0 ± 1 | -6 ± 3 |

| T5 | A Coroa em Chamas | O Último Trovão |
|---|---|---|
| Paladino | +4 ± 2 | -4 ± 2 |
| Guerreiro | +5 ± 2 | +3 ± 2 |
| Ladino | +4 ± 2 | -1 ± 2 |
| Bárbaro | +3 ± 2 | -1 ± 2 |
| Xamã | +2 ± 2 | +1 ± 2 |
| Clérigo | -3 ± 2 | -2 ± 2 |
| Feiticeiro | +1 ± 2 | +5 ± 2 |
| Mago | +0 ± 2 | +7 ± 2 |
| Bruxo | +1 ± 2 | +5 ± 2 |
| Druida | -2 ± 2 | -2 ± 2 |
| Bardo | -1 ± 2 | +1 ± 2 |
| Monge | -5 ± 2 | -6 ± 2 |
| Patrulheiro | -5 ± 2 | -5 ± 2 |
| Artífice | -3 ± 2 | -0 ± 2 |

## Tier 1

### Escolhas

Cada opção contra as outras da mesma decisão.

| Classe | Decisão | Opção | Pontos |  |
|---|---|---|---|---|
| Artífice | Magia de ferramenta | Thunderwave | +8 ± 2 |  |
| Artífice | Magia de ferramenta | Cure Wounds | -1 ± 3 |  |
| Artífice | Magia de ferramenta | Faerie Fire | -7 ± 3 |  |
| Bardo | Cancao de abertura | Dissonant Whispers | +5 ± 3 |  |
| Bardo | Cancao de abertura | Charm Person | +1 ± 3 |  |
| Bardo | Cancao de abertura | Healing Word | -6 ± 3 |  |
| Bruxo | Dadiva do pacto | Hex | +6 ± 3 |  |
| Bruxo | Dadiva do pacto | Arms of Hadar | +0 ± 3 |  |
| Bruxo | Dadiva do pacto | Charm Person | -6 ± 3 |  |
| Clérigo | Magia de 1o circulo | Guiding Bolt | +8 ± 2 |  |
| Clérigo | Magia de 1o circulo | Cure Wounds | -1 ± 3 |  |
| Clérigo | Magia de 1o circulo | Command | -7 ± 3 |  |
| Druida | Wild Shape | Lobo | +3 ± 3 |  |
| Druida | Wild Shape | Aranha | -1 ± 3 |  |
| Druida | Wild Shape | Urso | -2 ± 3 |  |
| Feiticeiro | Fagulha inata | Chromatic Orb | +6 ± 2 |  |
| Feiticeiro | Fagulha inata | Burning Hands | +1 ± 3 |  |
| Feiticeiro | Fagulha inata | Dissonant Whispers | -6 ± 3 |  |
| Mago | Magia de 1o circulo | Thunderwave | +2 ± 3 |  |
| Mago | Magia de 1o circulo | Sleep | +0 ± 3 |  |
| Mago | Magia de 1o circulo | Magic Missile | -2 ± 3 |  |

### Habilidades ativas

Quanto o grupo perde de vitória quando a classe joga sem ela.

| Classe | Habilidade | Pontos |  |
|---|---|---|---|
| Clérigo | Guiding Bolt | +19 ± 3 | ⬆️ |
| Feiticeiro | Chromatic Orb | +10 ± 3 |  |
| Paladino | Cura pelas Maos | +7 ± 3 |  |
| Bardo | Dissonant Whispers | +6 ± 3 |  |
| Bruxo | Hex | +6 ± 3 |  |
| Mago | Thunderwave | +5 ± 3 |  |
| Bárbaro | Rage | +5 ± 3 |  |
| Patrulheiro | Marca do Cacador | +4 ± 3 |  |
| Monge | Flurry of Blows | +3 ± 3 |  |
| Druida | Wild Shape — Lobo | +2 ± 3 |  |
| Artífice | Thunderwave | +2 ± 3 |  |
| Guerreiro | Second Wind | +2 ± 3 |  |
| Xamã | Tradicao xamanica — marcial | +1 ± 3 |  |
| Xamã | Tradicao xamanica — espiritual | +0 ± 3 |  |

## Tier 2

### Escolhas

Cada opção contra as outras da mesma decisão.

| Classe | Decisão | Opção | Pontos |  |
|---|---|---|---|---|
| Artífice | Magia de ferramenta | Cure Wounds | +3 ± 2 |  |
| Artífice | Magia de ferramenta | Faerie Fire | -1 ± 2 |  |
| Artífice | Magia de ferramenta | Thunderwave | -2 ± 2 |  |
| Artífice | Infusao | Municao infundida | +6 ± 2 |  |
| Artífice | Infusao | Armas infundidas | -0 ± 2 |  |
| Artífice | Infusao | Armaduras infundidas | -5 ± 3 |  |
| Bardo | Inspiracao Bardica | Na pericia | +5 ± 3 |  |
| Bardo | Inspiracao Bardica | No ataque | +1 ± 3 |  |
| Bardo | Inspiracao Bardica | Na resistencia | -6 ± 3 |  |
| Bardo | Cancao de abertura | Healing Word | +2 ± 3 |  |
| Bardo | Cancao de abertura | Dissonant Whispers | -0 ± 3 |  |
| Bardo | Cancao de abertura | Charm Person | -1 ± 3 |  |
| Bruxo | Eldritch Invocation | Agonizing Blast | +3 ± 2 |  |
| Bruxo | Eldritch Invocation | Devil's Sight | -1 ± 3 |  |
| Bruxo | Eldritch Invocation | Fiendish Vigor | -1 ± 3 |  |
| Bruxo | Dadiva do pacto | Arms of Hadar | +4 ± 2 |  |
| Bruxo | Dadiva do pacto | Charm Person | -2 ± 3 |  |
| Bruxo | Dadiva do pacto | Hex | -2 ± 3 |  |
| Clérigo | Dominio divino | Curandeiro | +1 ± 2 |  |
| Clérigo | Dominio divino | Taumaturgo | +0 ± 2 |  |
| Clérigo | Dominio divino | Protetor | -1 ± 2 |  |
| Clérigo | Magia de 1o circulo | Cure Wounds | +2 ± 2 |  |
| Clérigo | Magia de 1o circulo | Guiding Bolt | -0 ± 2 |  |
| Clérigo | Magia de 1o circulo | Command | -1 ± 2 |  |
| Druida | Companheiro selvagem | Lambe as feridas | +3 ± 2 |  |
| Druida | Companheiro selvagem | Avisa do perigo | -0 ± 2 |  |
| Druida | Companheiro selvagem | Morde junto | -2 ± 2 |  |
| Druida | Wild Shape | Urso | +2 ± 2 |  |
| Druida | Wild Shape | Lobo | +1 ± 2 |  |
| Druida | Wild Shape | Aranha | -3 ± 2 |  |
| Feiticeiro | Fagulha inata | Burning Hands | +4 ± 2 |  |
| Feiticeiro | Fagulha inata | Chromatic Orb | +2 ± 2 |  |
| Feiticeiro | Fagulha inata | Dissonant Whispers | -6 ± 3 |  |
| Feiticeiro | Metamagia | Twinned Spell | +6 ± 2 |  |
| Feiticeiro | Metamagia | Empowered Spell | -3 ± 3 |  |
| Feiticeiro | Metamagia | Heightened Spell | -4 ± 3 |  |
| Guerreiro | Fighting Style | Heavy | +3 ± 2 |  |
| Guerreiro | Fighting Style | Ofensivo | -1 ± 2 |  |
| Guerreiro | Fighting Style | Defensivo | -2 ± 2 |  |
| Mago | Magia de 1o circulo | Sleep | +1 ± 2 |  |
| Mago | Magia de 1o circulo | Thunderwave | +1 ± 2 |  |
| Mago | Magia de 1o circulo | Magic Missile | -2 ± 2 |  |

### Habilidades ativas

Quanto o grupo perde de vitória quando a classe joga sem ela.

| Classe | Habilidade | Pontos |  |
|---|---|---|---|
| Feiticeiro | Burning Hands | +12 ± 3 | ⬆️ |
| Mago | Thunderwave | +8 ± 3 |  |
| Xamã | Tradicao xamanica — espiritual | +7 ± 3 |  |
| Clérigo | Cure Wounds | +7 ± 3 |  |
| Artífice | Cure Wounds | +6 ± 2 |  |
| Bardo | Healing Word | +4 ± 3 |  |
| Druida | Wild Shape — Urso | +3 ± 2 |  |
| Bárbaro | Rage | +3 ± 2 |  |
| Bruxo | Arms of Hadar | +3 ± 3 |  |
| Monge | Flurry of Blows | +3 ± 3 |  |
| Guerreiro | Second Wind | +0 ± 2 |  |
| Xamã | Tradicao xamanica — marcial | -0 ± 3 |  |
| Ladino | Marca Fatal | -0 ± 2 |  |
| Paladino | Cura pelas Maos | -0 ± 2 |  |
| Patrulheiro | Marca do Cacador | -1 ± 2 |  |

## Tier 3

### Escolhas

Cada opção contra as outras da mesma decisão.

| Classe | Decisão | Opção | Pontos |  |
|---|---|---|---|---|
| Artífice | Engenho | Precisao Guiada | +1 ± 3 |  |
| Artífice | Engenho | Arma Arcana | +0 ± 3 |  |
| Artífice | Engenho | Sabedoria Alquimica | -1 ± 3 |  |
| Artífice | Magia de ferramenta | Cure Wounds | +1 ± 3 |  |
| Artífice | Magia de ferramenta | Thunderwave | +0 ± 3 |  |
| Artífice | Magia de ferramenta | Faerie Fire | -1 ± 3 |  |
| Artífice | Infusao | Municao infundida | +5 ± 3 |  |
| Artífice | Infusao | Armaduras infundidas | +0 ± 3 |  |
| Artífice | Infusao | Armas infundidas | -6 ± 3 |  |
| Bardo | Inspiracao Bardica | Na pericia | +3 ± 3 |  |
| Bardo | Inspiracao Bardica | No ataque | -1 ± 3 |  |
| Bardo | Inspiracao Bardica | Na resistencia | -2 ± 3 |  |
| Bardo | Cancao de abertura | Charm Person | +5 ± 3 |  |
| Bardo | Cancao de abertura | Dissonant Whispers | -1 ± 3 |  |
| Bardo | Cancao de abertura | Healing Word | -4 ± 3 |  |
| Bardo | Cancao da faculdade | Invisibility | +5 ± 3 |  |
| Bardo | Cancao da faculdade | Aid | -1 ± 3 |  |
| Bardo | Cancao da faculdade | Hypnotic Pattern | -3 ± 3 |  |
| Bruxo | Eldritch Invocation | Devil's Sight | +3 ± 3 |  |
| Bruxo | Eldritch Invocation | Agonizing Blast | +0 ± 3 |  |
| Bruxo | Eldritch Invocation | Fiendish Vigor | -3 ± 3 |  |
| Bruxo | Dadiva do pacto | Hex | +2 ± 3 |  |
| Bruxo | Dadiva do pacto | Charm Person | +0 ± 3 |  |
| Bruxo | Dadiva do pacto | Arms of Hadar | -2 ± 3 |  |
| Bruxo | Favor do patrono | Hypnotic Pattern | +3 ± 3 |  |
| Bruxo | Favor do patrono | Hunger of Hadar | +2 ± 3 |  |
| Bruxo | Favor do patrono | Healing Light | -5 ± 3 |  |
| Clérigo | Dominio divino | Protetor | +3 ± 3 |  |
| Clérigo | Dominio divino | Taumaturgo | +1 ± 3 |  |
| Clérigo | Dominio divino | Curandeiro | -4 ± 3 |  |
| Clérigo | Magia de 1o circulo | Guiding Bolt | +6 ± 3 |  |
| Clérigo | Magia de 1o circulo | Cure Wounds | +3 ± 3 |  |
| Clérigo | Magia de 1o circulo | Command | -9 ± 3 |  |
| Clérigo | Magia de 2o circulo | Mass Healing Word | +9 ± 3 |  |
| Clérigo | Magia de 2o circulo | Hypnotic Pattern | +1 ± 3 |  |
| Clérigo | Magia de 2o circulo | Spirit Guardians | -10 ± 3 | ⬇️ |
| Druida | Companheiro selvagem | Lambe as feridas | +3 ± 3 |  |
| Druida | Companheiro selvagem | Avisa do perigo | +2 ± 3 |  |
| Druida | Companheiro selvagem | Morde junto | -5 ± 3 |  |
| Druida | Wild Shape | Lobo | +5 ± 3 |  |
| Druida | Wild Shape | Aranha | +1 ± 3 |  |
| Druida | Wild Shape | Urso | -6 ± 3 |  |
| Druida | Magia de circulo | Aura of Vitality | +3 ± 3 |  |
| Druida | Magia de circulo | Call Lightning | +2 ± 3 |  |
| Druida | Magia de circulo | Conjure Animals | -5 ± 3 |  |
| Feiticeiro | Fagulha inata | Chromatic Orb | +6 ± 3 |  |
| Feiticeiro | Fagulha inata | Burning Hands | -0 ± 3 |  |
| Feiticeiro | Fagulha inata | Dissonant Whispers | -6 ± 3 |  |
| Feiticeiro | Magia da origem | Lightning Bolt | +8 ± 3 |  |
| Feiticeiro | Magia da origem | Haste | -3 ± 3 |  |
| Feiticeiro | Magia da origem | Grilhoes Planares | -5 ± 3 |  |
| Feiticeiro | Metamagia | Empowered Spell | +8 ± 3 |  |
| Feiticeiro | Metamagia | Twinned Spell | -2 ± 3 |  |
| Feiticeiro | Metamagia | Heightened Spell | -5 ± 3 |  |
| Guerreiro | Fighting Style | Defensivo | +2 ± 3 |  |
| Guerreiro | Fighting Style | Ofensivo | +0 ± 3 |  |
| Guerreiro | Fighting Style | Heavy | -3 ± 3 |  |
| Mago | Magia de 1o circulo | Sleep | +1 ± 3 |  |
| Mago | Magia de 1o circulo | Thunderwave | -0 ± 3 |  |
| Mago | Magia de 1o circulo | Magic Missile | -1 ± 3 |  |
| Mago | Magia de 3o circulo | Fireball | +9 ± 3 |  |
| Mago | Magia de 3o circulo | Fly | -4 ± 3 |  |
| Mago | Magia de 3o circulo | Hypnotic Pattern | -5 ± 3 |  |
| Xamã | Multiattack ou Cantico Benevolente | Multiattack | +3 ± 3 |  |
| Xamã | Multiattack ou Cantico Benevolente | Cantico Benevolente | -3 ± 3 |  |

### Habilidades ativas

Quanto o grupo perde de vitória quando a classe joga sem ela.

| Classe | Habilidade | Pontos |  |
|---|---|---|---|
| Feiticeiro | Lightning Bolt | +19 ± 4 | ⬆️ |
| Bruxo | Hypnotic Pattern | +17 ± 4 | ⬆️ |
| Mago | Fireball | +13 ± 4 | ⬆️ |
| Feiticeiro | Chromatic Orb | +12 ± 4 | ⬆️ |
| Clérigo | Mass Healing Word | +12 ± 4 | ⬆️ |
| Paladino | Golpe Divino | +9 ± 4 |  |
| Patrulheiro | Marca do Cacador | +8 ± 4 |  |
| Druida | Aura of Vitality | +8 ± 4 |  |
| Bardo | Invisibility | +7 ± 4 |  |
| Xamã | Danca totemica | +6 ± 4 |  |
| Artífice | Cure Wounds | +6 ± 3 |  |
| Bardo | Charm Person | +5 ± 4 |  |
| Bárbaro | Rage | +5 ± 3 |  |
| Monge | Flurry of Blows | +5 ± 4 |  |
| Ladino | Marca Fatal | +4 ± 4 |  |
| Clérigo | Guiding Bolt | +4 ± 4 |  |
| Druida | Wild Shape — Lobo | +4 ± 4 |  |
| Guerreiro | Action Surge | +3 ± 4 |  |
| Ladino | Furtividade | +2 ± 4 |  |
| Paladino | Cura pelas Maos | +2 ± 3 |  |
| Patrulheiro | Rajada do Cacador | +2 ± 4 |  |
| Bárbaro | Reckless Attack | +1 ± 4 |  |
| Bruxo | Hex | +1 ± 3 |  |
| Xamã | Tradicao xamanica — marcial | +0 ± 4 |  |
| Monge | Stunning Strike | -1 ± 4 |  |
| Mago | Sleep | -4 ± 3 |  |
| Xamã | Tradicao xamanica — espiritual | -5 ± 4 |  |
| Guerreiro | Second Wind | -7 ± 3 |  |

## Tier 4

### Escolhas

Cada opção contra as outras da mesma decisão.

| Classe | Decisão | Opção | Pontos |  |
|---|---|---|---|---|
| Artífice | Engenho | Sabedoria Alquimica | +3 ± 2 |  |
| Artífice | Engenho | Precisao Guiada | +1 ± 2 |  |
| Artífice | Engenho | Arma Arcana | -4 ± 2 |  |
| Artífice | Magia de ferramenta | Thunderwave | +5 ± 2 |  |
| Artífice | Magia de ferramenta | Cure Wounds | -2 ± 2 |  |
| Artífice | Magia de ferramenta | Faerie Fire | -3 ± 2 |  |
| Artífice | Infusao | Armas infundidas | +2 ± 2 |  |
| Artífice | Infusao | Armaduras infundidas | -0 ± 2 |  |
| Artífice | Infusao | Municao infundida | -2 ± 2 |  |
| Bardo | Inspiracao Bardica | Na pericia | +2 ± 2 |  |
| Bardo | Inspiracao Bardica | No ataque | +2 ± 2 |  |
| Bardo | Inspiracao Bardica | Na resistencia | -4 ± 2 |  |
| Bardo | Cancao de abertura | Healing Word | +3 ± 2 |  |
| Bardo | Cancao de abertura | Charm Person | +0 ± 2 |  |
| Bardo | Cancao de abertura | Dissonant Whispers | -2 ± 2 |  |
| Bardo | Cancao da faculdade | Invisibility | +1 ± 2 |  |
| Bardo | Cancao da faculdade | Hypnotic Pattern | -0 ± 2 |  |
| Bardo | Cancao da faculdade | Aid | -1 ± 2 |  |
| Bardo | Repertorio | Jack of All Trades | +2 ± 2 |  |
| Bardo | Repertorio | Expertise | +1 ± 2 |  |
| Bardo | Repertorio | Versatilidade | -3 ± 2 |  |
| Bruxo | Eldritch Invocation | Devil's Sight | +1 ± 2 |  |
| Bruxo | Eldritch Invocation | Agonizing Blast | +1 ± 2 |  |
| Bruxo | Eldritch Invocation | Fiendish Vigor | -1 ± 2 |  |
| Bruxo | Dadiva do pacto | Charm Person | +4 ± 2 |  |
| Bruxo | Dadiva do pacto | Hex | +2 ± 2 |  |
| Bruxo | Dadiva do pacto | Arms of Hadar | -6 ± 2 |  |
| Bruxo | Favor do patrono | Hypnotic Pattern | +2 ± 2 |  |
| Bruxo | Favor do patrono | Hunger of Hadar | +1 ± 2 |  |
| Bruxo | Favor do patrono | Healing Light | -3 ± 2 |  |
| Bruxo | Benesse do patrono | Dark One's Own Luck | +4 ± 2 |  |
| Bruxo | Benesse do patrono | Dark One's Blessing | -1 ± 2 |  |
| Bruxo | Benesse do patrono | Radiant Soul | -4 ± 2 |  |
| Clérigo | Dominio divino | Curandeiro | +4 ± 2 |  |
| Clérigo | Dominio divino | Taumaturgo | -2 ± 2 |  |
| Clérigo | Dominio divino | Protetor | -2 ± 2 |  |
| Clérigo | Dominio maior | Especialista em cura | +3 ± 2 |  |
| Clérigo | Dominio maior | Ataques abencoados | +1 ± 2 |  |
| Clérigo | Dominio maior | Restauracao | -4 ± 2 |  |
| Clérigo | Magia de 1o circulo | Guiding Bolt | +3 ± 2 |  |
| Clérigo | Magia de 1o circulo | Command | +1 ± 2 |  |
| Clérigo | Magia de 1o circulo | Cure Wounds | -4 ± 2 |  |
| Clérigo | Magia de 2o circulo | Spirit Guardians | +2 ± 2 |  |
| Clérigo | Magia de 2o circulo | Mass Healing Word | +1 ± 2 |  |
| Clérigo | Magia de 2o circulo | Hypnotic Pattern | -2 ± 2 |  |
| Druida | Companheiro selvagem | Lambe as feridas | +2 ± 2 |  |
| Druida | Companheiro selvagem | Morde junto | -0 ± 2 |  |
| Druida | Companheiro selvagem | Avisa do perigo | -2 ± 2 |  |
| Druida | Wild Shape | Lobo | +2 ± 2 |  |
| Druida | Wild Shape | Aranha | -1 ± 2 |  |
| Druida | Wild Shape | Urso | -1 ± 2 |  |
| Druida | Magia de circulo | Call Lightning | +4 ± 2 |  |
| Druida | Magia de circulo | Aura of Vitality | +0 ± 2 |  |
| Druida | Magia de circulo | Conjure Animals | -5 ± 2 |  |
| Druida | Dadiva da natureza | Forma Lunar | +1 ± 2 |  |
| Druida | Dadiva da natureza | Golpe Primal | +0 ± 2 |  |
| Druida | Dadiva da natureza | Pressagio | -1 ± 2 |  |
| Feiticeiro | Fagulha inata | Burning Hands | +1 ± 2 |  |
| Feiticeiro | Fagulha inata | Chromatic Orb | -0 ± 2 |  |
| Feiticeiro | Fagulha inata | Dissonant Whispers | -1 ± 2 |  |
| Feiticeiro | Magia da origem | Lightning Bolt | +5 ± 2 |  |
| Feiticeiro | Magia da origem | Grilhoes Planares | -3 ± 2 |  |
| Feiticeiro | Magia da origem | Haste | -3 ± 2 |  |
| Feiticeiro | Metamagia | Empowered Spell | +2 ± 2 |  |
| Feiticeiro | Metamagia | Twinned Spell | -0 ± 2 |  |
| Feiticeiro | Metamagia | Heightened Spell | -2 ± 2 |  |
| Feiticeiro | Segunda metamagia | Quickened Spell | +3 ± 2 |  |
| Feiticeiro | Segunda metamagia | Twinned Spell | -0 ± 2 |  |
| Feiticeiro | Segunda metamagia | Empowered Spell | -1 ± 2 |  |
| Feiticeiro | Segunda metamagia | Heightened Spell | -4 ± 2 |  |
| Guerreiro | Fighting Style | Heavy | +3 ± 2 |  |
| Guerreiro | Fighting Style | Ofensivo | +1 ± 2 |  |
| Guerreiro | Fighting Style | Defensivo | -4 ± 2 |  |
| Mago | Magia de 1o circulo | Sleep | +5 ± 2 |  |
| Mago | Magia de 1o circulo | Magic Missile | -1 ± 2 |  |
| Mago | Magia de 1o circulo | Thunderwave | -4 ± 2 |  |
| Mago | Magia de 3o circulo | Fireball | +6 ± 2 |  |
| Mago | Magia de 3o circulo | Fly | -2 ± 2 |  |
| Mago | Magia de 3o circulo | Hypnotic Pattern | -3 ± 2 |  |
| Mago | Tradicao arcana | Sabedoria Arcana | +5 ± 2 |  |
| Mago | Tradicao arcana | Evocacao Potente | -2 ± 2 |  |
| Mago | Tradicao arcana | Escudo Arcano | -2 ± 2 |  |
| Xamã | Multiattack ou Cantico Benevolente | Multiattack | +1 ± 2 |  |
| Xamã | Multiattack ou Cantico Benevolente | Cantico Benevolente | -1 ± 2 |  |

### Habilidades ativas

Quanto o grupo perde de vitória quando a classe joga sem ela.

| Classe | Habilidade | Pontos |  |
|---|---|---|---|
| Feiticeiro | Burning Hands | +8 ± 2 |  |
| Clérigo | Mass Healing Word | +7 ± 2 |  |
| Feiticeiro | Lightning Bolt | +7 ± 2 |  |
| Xamã | Danca totemica | +7 ± 3 |  |
| Bardo | Invisibility | +6 ± 2 |  |
| Mago | Fireball | +6 ± 2 |  |
| Patrulheiro | Rajada do Cacador | +5 ± 2 |  |
| Patrulheiro | Marca do Cacador | +4 ± 2 |  |
| Monge | Flurry of Blows | +3 ± 2 |  |
| Bruxo | Hypnotic Pattern | +3 ± 2 |  |
| Clérigo | Guiding Bolt | +3 ± 2 |  |
| Artífice | Thunderwave | +2 ± 2 |  |
| Guerreiro | Action Surge | +2 ± 2 |  |
| Druida | Aura of Vitality | +2 ± 2 |  |
| Paladino | Cura pelas Maos | +1 ± 2 |  |
| Druida | Wild Shape — Aranha | +1 ± 2 |  |
| Xamã | Tradicao xamanica — marcial | +1 ± 2 |  |
| Guerreiro | Second Wind | +1 ± 2 |  |
| Xamã | Tradicao xamanica — espiritual | +0 ± 2 |  |
| Bárbaro | Reckless Attack | +0 ± 2 |  |
| Bardo | Charm Person | -1 ± 2 |  |
| Paladino | Golpe Divino | -1 ± 2 |  |
| Bárbaro | Rage | -1 ± 2 |  |
| Monge | Stunning Strike | -1 ± 2 |  |
| Ladino | Furtividade | -1 ± 2 |  |
| Bruxo | Charm Person | -1 ± 2 |  |
| Mago | Sleep | -2 ± 2 |  |
| Ladino | Marca Fatal | -3 ± 2 |  |

## Tier 5

### Escolhas

Cada opção contra as outras da mesma decisão.

| Classe | Decisão | Opção | Pontos |  |
|---|---|---|---|---|
| Artífice | Engenho | Arma Arcana | +3 ± 3 |  |
| Artífice | Engenho | Sabedoria Alquimica | -0 ± 3 |  |
| Artífice | Engenho | Precisao Guiada | -3 ± 3 |  |
| Artífice | Magia de ferramenta | Cure Wounds | +3 ± 3 |  |
| Artífice | Magia de ferramenta | Thunderwave | -0 ± 3 |  |
| Artífice | Magia de ferramenta | Faerie Fire | -3 ± 3 |  |
| Artífice | Infusao | Municao infundida | +1 ± 3 |  |
| Artífice | Infusao | Armaduras infundidas | -0 ± 3 |  |
| Artífice | Infusao | Armas infundidas | -1 ± 3 |  |
| Bardo | Inspiracao Bardica | Na pericia | +3 ± 3 |  |
| Bardo | Inspiracao Bardica | No ataque | +2 ± 3 |  |
| Bardo | Inspiracao Bardica | Na resistencia | -5 ± 3 |  |
| Bardo | Cancao de abertura | Healing Word | +1 ± 3 |  |
| Bardo | Cancao de abertura | Dissonant Whispers | +0 ± 3 |  |
| Bardo | Cancao de abertura | Charm Person | -1 ± 3 |  |
| Bardo | Cancao da faculdade | Hypnotic Pattern | +2 ± 3 |  |
| Bardo | Cancao da faculdade | Aid | +1 ± 3 |  |
| Bardo | Cancao da faculdade | Invisibility | -3 ± 3 |  |
| Bardo | Cancao maior | Animate Objects | +2 ± 3 |  |
| Bardo | Cancao maior | Mass Cure Wounds | +0 ± 3 |  |
| Bardo | Cancao maior | Otto's Irresistible Dance | -2 ± 3 |  |
| Bardo | Repertorio | Jack of All Trades | +3 ± 3 |  |
| Bardo | Repertorio | Expertise | -0 ± 3 |  |
| Bardo | Repertorio | Versatilidade | -3 ± 3 |  |
| Bruxo | Eldritch Invocation | Fiendish Vigor | +2 ± 3 |  |
| Bruxo | Eldritch Invocation | Devil's Sight | +0 ± 3 |  |
| Bruxo | Eldritch Invocation | Agonizing Blast | -2 ± 3 |  |
| Bruxo | Dadiva do pacto | Hex | +6 ± 3 |  |
| Bruxo | Dadiva do pacto | Arms of Hadar | +1 ± 3 |  |
| Bruxo | Dadiva do pacto | Charm Person | -6 ± 3 |  |
| Bruxo | Favor do patrono | Hypnotic Pattern | +7 ± 3 |  |
| Bruxo | Favor do patrono | Hunger of Hadar | -1 ± 3 |  |
| Bruxo | Favor do patrono | Healing Light | -6 ± 3 |  |
| Bruxo | Grande favor | Synaptic Static | +6 ± 3 |  |
| Bruxo | Grande favor | Summon Greater Demon | -3 ± 3 |  |
| Bruxo | Grande favor | Hold Monster | -3 ± 3 |  |
| Bruxo | Benesse do patrono | Dark One's Own Luck | +3 ± 3 |  |
| Bruxo | Benesse do patrono | Dark One's Blessing | -0 ± 3 |  |
| Bruxo | Benesse do patrono | Radiant Soul | -3 ± 3 |  |
| Clérigo | Dominio divino | Taumaturgo | +2 ± 3 |  |
| Clérigo | Dominio divino | Curandeiro | +1 ± 3 |  |
| Clérigo | Dominio divino | Protetor | -3 ± 3 |  |
| Clérigo | Dominio maior | Restauracao | +4 ± 3 |  |
| Clérigo | Dominio maior | Ataques abencoados | +2 ± 3 |  |
| Clérigo | Dominio maior | Especialista em cura | -6 ± 3 |  |
| Clérigo | Magia de 1o circulo | Cure Wounds | +6 ± 3 |  |
| Clérigo | Magia de 1o circulo | Guiding Bolt | -1 ± 3 |  |
| Clérigo | Magia de 1o circulo | Command | -5 ± 3 |  |
| Clérigo | Magia de 2o circulo | Hypnotic Pattern | +4 ± 3 |  |
| Clérigo | Magia de 2o circulo | Mass Healing Word | +2 ± 3 |  |
| Clérigo | Magia de 2o circulo | Spirit Guardians | -6 ± 3 |  |
| Clérigo | Magia de 3o circulo | Mass Cure Wounds | +2 ± 3 |  |
| Clérigo | Magia de 3o circulo | Flame Strike | +2 ± 3 |  |
| Clérigo | Magia de 3o circulo | Dominate Person | -5 ± 3 |  |
| Druida | Companheiro selvagem | Lambe as feridas | +3 ± 3 |  |
| Druida | Companheiro selvagem | Morde junto | -1 ± 3 |  |
| Druida | Companheiro selvagem | Avisa do perigo | -2 ± 3 |  |
| Druida | Wild Shape | Lobo | +4 ± 3 |  |
| Druida | Wild Shape | Aranha | -1 ± 3 |  |
| Druida | Wild Shape | Urso | -3 ± 3 |  |
| Druida | Magia de circulo | Aura of Vitality | +3 ± 3 |  |
| Druida | Magia de circulo | Call Lightning | +1 ± 3 |  |
| Druida | Magia de circulo | Conjure Animals | -4 ± 3 |  |
| Druida | Magia maior | Mass Cure Wounds | +4 ± 3 |  |
| Druida | Magia maior | Conjure Elemental | -1 ± 3 |  |
| Druida | Magia maior | Antilife Shell | -3 ± 3 |  |
| Druida | Dadiva da natureza | Pressagio | +0 ± 3 |  |
| Druida | Dadiva da natureza | Forma Lunar | +0 ± 3 |  |
| Druida | Dadiva da natureza | Golpe Primal | -0 ± 3 |  |
| Feiticeiro | Fagulha inata | Dissonant Whispers | +1 ± 3 |  |
| Feiticeiro | Fagulha inata | Chromatic Orb | +1 ± 3 |  |
| Feiticeiro | Fagulha inata | Burning Hands | -2 ± 3 |  |
| Feiticeiro | Magia da origem | Haste | +2 ± 3 |  |
| Feiticeiro | Magia da origem | Lightning Bolt | +1 ± 3 |  |
| Feiticeiro | Magia da origem | Grilhoes Planares | -2 ± 3 |  |
| Feiticeiro | Magia maior | Cone of Cold | +3 ± 3 |  |
| Feiticeiro | Magia maior | Dimension Door | +2 ± 3 |  |
| Feiticeiro | Magia maior | Polymorph | -5 ± 3 |  |
| Feiticeiro | Metamagia | Twinned Spell | +4 ± 3 |  |
| Feiticeiro | Metamagia | Empowered Spell | -0 ± 3 |  |
| Feiticeiro | Metamagia | Heightened Spell | -3 ± 3 |  |
| Feiticeiro | Segunda metamagia | Quickened Spell | +7 ± 3 |  |
| Feiticeiro | Segunda metamagia | Empowered Spell | +2 ± 3 |  |
| Feiticeiro | Segunda metamagia | Twinned Spell | -2 ± 3 |  |
| Feiticeiro | Segunda metamagia | Heightened Spell | -8 ± 3 |  |
| Guerreiro | Fighting Style | Ofensivo | +2 ± 2 |  |
| Guerreiro | Fighting Style | Heavy | +1 ± 2 |  |
| Guerreiro | Fighting Style | Defensivo | -3 ± 2 |  |
| Mago | Magia de 1o circulo | Sleep | +9 ± 3 |  |
| Mago | Magia de 1o circulo | Magic Missile | -0 ± 3 |  |
| Mago | Magia de 1o circulo | Thunderwave | -9 ± 3 |  |
| Mago | Magia de 3o circulo | Fireball | +5 ± 3 |  |
| Mago | Magia de 3o circulo | Fly | -1 ± 3 |  |
| Mago | Magia de 3o circulo | Hypnotic Pattern | -4 ± 3 |  |
| Mago | Magia de 5o circulo | Cone of Cold | +3 ± 3 |  |
| Mago | Magia de 5o circulo | Circle of Power | +3 ± 3 |  |
| Mago | Magia de 5o circulo | Hold Monster | -6 ± 3 |  |
| Mago | Tradicao arcana | Sabedoria Arcana | +6 ± 3 |  |
| Mago | Tradicao arcana | Escudo Arcano | +2 ± 3 |  |
| Mago | Tradicao arcana | Evocacao Potente | -8 ± 3 |  |
| Xamã | Multiattack ou Cantico Benevolente | Multiattack | +2 ± 2 |  |
| Xamã | Multiattack ou Cantico Benevolente | Cantico Benevolente | -2 ± 2 |  |

### Habilidades ativas

Quanto o grupo perde de vitória quando a classe joga sem ela.

| Classe | Habilidade | Pontos |  |
|---|---|---|---|
| Druida | Aura of Vitality | +18 ± 4 | ⬆️ |
| Bardo | Hypnotic Pattern | +14 ± 4 | ⬆️ |
| Xamã | Guerreiros ancioes | +14 ± 4 | ⬆️ |
| Bruxo | Hypnotic Pattern | +13 ± 4 | ⬆️ |
| Feiticeiro | Dimension Door | +11 ± 4 |  |
| Mago | Circle of Power | +10 ± 4 |  |
| Clérigo | Mass Healing Word | +8 ± 4 |  |
| Feiticeiro | Lightning Bolt | +8 ± 4 |  |
| Artífice | Arcane Jolt — destrutivo | +7 ± 4 |  |
| Paladino | Golpe Divino | +7 ± 4 |  |
| Guerreiro | Action Surge | +7 ± 3 |  |
| Xamã | Danca totemica | +7 ± 4 |  |
| Bardo | Mass Cure Wounds | +7 ± 4 |  |
| Clérigo | Mass Cure Wounds | +6 ± 4 |  |
| Paladino | Cura pelas Maos | +6 ± 4 |  |
| Guerreiro | Second Wind | +6 ± 3 |  |
| Clérigo | Cure Wounds | +5 ± 4 |  |
| Artífice | Cure Wounds | +5 ± 4 |  |
| Guerreiro | Action Mastery | +5 ± 3 |  |
| Druida | Mass Cure Wounds | +5 ± 4 |  |
| Patrulheiro | Cacador Supremo | +5 ± 4 |  |
| Feiticeiro | Dissonant Whispers | +4 ± 3 |  |
| Bárbaro | Brutal Strike | +4 ± 4 |  |
| Ladino | Marca Fatal | +3 ± 3 |  |
| Monge | Perfect Strike | +3 ± 4 |  |
| Paladino | Avatar da Luz | +3 ± 4 |  |
| Druida | Wild Shape — Lobo | +3 ± 3 |  |
| Monge | Flurry of Blows | +2 ± 4 |  |
| Mago | Fireball | +2 ± 3 |  |
| Bárbaro | Rage | +2 ± 4 |  |
| Mago | Sleep | +2 ± 3 |  |
| Bardo | Healing Word | +1 ± 3 |  |
| Patrulheiro | Marca do Cacador | +1 ± 4 |  |
| Bruxo | Synaptic Static | -0 ± 3 |  |
| Patrulheiro | Rajada do Cacador | -0 ± 4 |  |
| Artífice | Arcane Jolt — restaurador | -1 ± 3 |  |
| Xamã | Tradicao xamanica — espiritual | -1 ± 4 |  |
| Bruxo | Hex | -1 ± 3 |  |
| Monge | Stunning Strike | -1 ± 4 |  |
| Ladino | Furtividade | -3 ± 3 |  |
| Bárbaro | Reckless Attack | -4 ± 3 |  |
| Xamã | Tradicao xamanica — marcial | -7 ± 3 |  |
