# Criaturas

**Este arquivo é gerado.** Ele sai de `tools/gerar_criaturas_md.py`, que lê o
bestiário. Para refazer depois de importar criaturas novas:

```
.venv/Scripts/python.exe tools/gerar_criaturas_md.py
```

São **799 criaturas**, e uma sala pode chamar qualquer uma delas
**só pelo nome** — os números saem daqui no lugar das colunas vazias. A regra
de como isso funciona está em [mecanicas/bestiario.md](mecanicas/bestiario.md);
aqui estão as fichas.

501 são do *Monster Manual* 2025 (`data/bestiario.json`) e 298 dos
livros de 2024 (`data/criaturas/`, uma por livro, com o livro nas notas).

## Como ler

**Os números valem como estão escritos.** Nada aqui é multiplicado por tier:
a criatura de 52 HP tem 52 HP em qualquer incursão. O tier está em QUEM a sala
chama — cada sala de combate tem uma lista por tier, e se a criatura não serve
ao tier o conteúdo usa outra, que é para isso que estas 799 existem. (Havia um
multiplicador até aqui: ele batia em cima de fichas já em força cheia de
*Monster Manual* e dizimava o grupo — cinco Gárgulas de 52 HP viravam 416 HP
numa sala de tier 2.)

**O agrupamento é por faixa de CR**, que é a tabela que decide a dificuldade do
jogo: `tools/balanco.py` tira dela a criatura típica de cada tier, e é contra
essa criatura que as 14 classes são medidas. O campo `meta.tier` de cada entrada
do JSON **não** é isto — ele vem do arquivo de origem e discorda desta tabela em
um terço do bestiário. Quem manda na dificuldade é a faixa de CR.

**Golpes por rodada** é a lista inteira: a criatura dá todos eles a cada
rodada, e `×2` quer dizer o mesmo golpe duas vezes. Quem monta a criatura usa
`ataques = len(golpes)` — o `num_acoes` do JSON não é lido por ninguém.

**Habilidade com `rec. N+` sai carregada**: ela cai na **rodada 1** e só volta
quando o d6 da criatura tirar N ou mais. É a surpresa que mais pega quem monta
objetivo — um Golpe Poderoso de 5d6 em 3 alvos abre o combate, não o fecha.

**Traços do livro que o motor não implementa** ficam no campo `fora` de cada
entrada do JSON (invisibilidade, voo, mudança de forma, regeneração condicional).
Eles não valem em jogo: o que vale é o que está nas colunas abaixo.

| Tier | Faixa de CR | Criaturas |
|---|---|---|
| 1 | CR 0 a 1 | 218 |
| 2 | CR 2 a 4 | 185 |
| 3 | CR 5 a 8 | 167 |
| 4 | CR 9 a 13 | 108 |
| 5 | CR 14 a 17 | 57 |
| 6 | CR 18 ou mais | 64 |

## Tier 1 — CR 0 a 1

218 criaturas.

| Criatura | CR | CA | HP | Golpes por rodada | Habilidade | Notas |
|---|---|---|---|---|---|---|
| **Aarakocra Escaramuçador** *(Aarakocra Skirmisher)* | 1/4 | 12 | 11 | Azagaia do Vento +4 1d6+2+1d4 | — | minion · livro XMM |
| **Abutre** *(Vulture)* | 0 | 10 | 5 | Bico +2 1d4 | — | matilha · minion · livro XMM |
| **Abutre Gigante** *(Giant Vulture)* | 1 | 10 | 25 | Goivada +4 2d6+2 + envenenado (save CON CD 16) | — | matilha · minion, âncora · livro XMM |
| **Acólito** *(Priest Acolyte)* | 1/4 | 13 | 11 | Maça +4 1d6+2+1d4 | — | minion · livro XMM |
| **Alce** *(Elk)* | 1/4 | 10 | 11 | Investida +5 1d6+3 | — | minion · livro XMM |
| **Andarilho do Vazio** *(Voidwalker)* | 1 | 16 | 38 | Sombras Devoradoras +6 1d4+4 | — | livro WoW |
| **Aranha** *(Spider)* | 0 | 12 | 1 | Mordida +4 1+1d4 | — | minion · livro XMM |
| **Aranha Gigante** *(Giant Spider)* | 1 | 14 | 26 | Mordida +5 1d8+3+2d6 | **Teia** · save DES CD 13 · atordoa 1 · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Aranha-Lobo Gigante** *(Giant Wolf Spider)* | 1/4 | 13 | 11 | Mordida +5 1d4+3+2d4 | — | minion · livro XMM |
| **Arbusto Desperto** *(Awakened Shrub)* | 0 | 9 | 10 | Rasgo +1 1 | — | minion · livro XMM |
| **Armadura Animada** *(Animated Armor)* | 1 | 18 | 33 | Pancada +4 1d6+2 ×2 | — | minion, âncora · livro XMM |
| **Artista** *(Performer)* | 1/2 | 13 | 27 | Espada Curta +5 1d6+3 | — | minion · livro XMM |
| **Babuíno** *(Baboon)* | 0 | 12 | 3 | Mordida +1 1d4-1 | — | matilha · minion · livro XMM |
| **Bandido** *(Bandit)* | 1/8 | 12 | 11 | Besta Leve +3 1d8+1 | — | minion · livro XMM |
| **Batedor** *(Scout)* | 1/2 | 13 | 16 | Espada Curta +4 1d6+2 ×2 | — | minion · livro XMM |
| **Besouro de Fogo Gigante** *(Giant Fire Beetle)* | 0 | 13 | 4 | Mordida +1 1 | — | minion · livro XMM |
| **Bico-de-Machado** *(Axe Beak)* | 1/4 | 11 | 19 | Bico +4 1d6+2 | — | minion · livro XMM |
| **Bode** *(Goat)* | 0 | 10 | 4 | Investida +2 1 | — | minion · livro XMM |
| **Broto Toma-Corpos** *(Bodytaker Podling)* | 1/2 | 12 | 26 | Pancada +5 1d6+3 | — | livro RHW |
| **Cabeça da Morte** *(Death's Head)* | 1/2 | 16 | 17 | Mordida +3 1d4+1+2d6 | — | livro RHW |
| **Cabeça da Morte Aberrante** *(Aberrant Death's Head)* | 1 | 16 | 24 | Mordida Rasga-Mente +3 1d4+1+1d6 + medo (save SAB CD 15) | — | livro RHW |
| **Cabeça da Morte Petrificante** *(Petrifying Death's Head)* | 1 | 16 | 21 | Mordida Petrificante +3 1d4+1+1d6 + efeito (save CON CD 11) | — | livro RHW |
| **Cabra Gigante** *(Giant Goat)* | 1/2 | 11 | 19 | Investida +5 1d6+3 | — | minion · livro XMM |
| **Camelo** *(Camel)* | 1/8 | 10 | 17 | Mordida +4 1d4+2 | — | minion · livro XMM |
| **Capanga** *(Tough)* | 1/2 | 12 | 32 | Besta Pesada +3 1d10+1 | — | matilha · minion · livro XMM |
| **Caranguejo** *(Crab)* | 0 | 11 | 3 | Garra +2 1 | — | minion · livro XMM |
| **Caranguejo Gigante** *(Giant Crab)* | 1/8 | 15 | 13 | Garra +3 1d6+1 | — | minion · livro XMM |
| **Carniçal** *(Ghoul)* | 1 | 12 | 22 | Mordida +4 1d6+2+1d6 ×2 | — | minion, âncora · livro XMM |
| **Carniçal Lacedon** *(Lacedon Ghoul)* | 1 | 12 | 22 | Mordida Gélida +4 2d6+2 ×2 | — | minion, âncora · livro XMM |
| **Carrionete** *(Carrionette)* | 1 | 15 | 17 | Agulha de Prata +4 1+1d6 + envenenado (save CAR CD 11) | **Troca de Almas** · save CAR CD 11 · atordoa 1 · *rec. 5+, sai na rodada 1* | livro RHW |
| **Cavalo de Guerra** *(Warhorse)* | 1/2 | 11 | 19 | Cascos +6 2d4+4 | — | minion · livro XMM |
| **Cavalo de Montaria** *(Riding Horse)* | 1/4 | 11 | 13 | Cascos +5 1d8+3 | — | minion · livro XMM |
| **Cavalo de Tração** *(Draft Horse)* | 1/4 | 10 | 15 | Cascos +6 1d4+4 | — | minion · livro XMM |
| **Cavalo-Marinho Gigante** *(Giant Seahorse)* | 1/2 | 14 | 16 | Investida +4 2d6+2 | — | minion · livro XMM |
| **Centopeia Gigante** *(Giant Centipede)* | 1/4 | 14 | 9 | Mordida +4 1d4+2 + envenenado (save CON CD 16) | — | minion · livro XMM |
| **Cervo** *(Deer)* | 0 | 13 | 4 | Investida +2 1d4 | — | minion · livro XMM |
| **Chacal** *(Jackal)* | 0 | 12 | 3 | Mordida +1 1d4-1 | — | minion · livro XMM |
| **Chacalobisomem** *(Jackalwere)* | 1/2 | 12 | 18 | Dilacerar +4 1d6+2 ×2 | **Olhar Sonífero** · save SAB CD 10 · atordoa 1 · *rec. 5+, sai na rodada 1* | matilha · minion · livro XMM |
| **Chefe Goblin** *(Goblin Boss)* | 1 | 17 | 21 | Cimitarra +4 1d6+2 ×2 | — | minion, âncora · livro XMM |
| **Chicote Kuo-toa** *(Kuo-toa Whip)* | 1 | 11 | 45 | Conjurar Glóbulo Viscoso +4 3d4+2 | — | minion, âncora · livro XMM |
| **Cobra Constritora** *(Constrictor Snake)* | 1/4 | 13 | 13 | Mordida +4 1d8+2 | **Constrição** · 3d4 · save FOR CD 12 · *a cada 2 rodadas* | minion · livro XMM |
| **Cobra de Fogo** *(Salamander Fire Snake)* | 1 | 14 | 27 | Mordida +4 1d8+2+1d6 | — | minion, âncora · livro XMM |
| **Cobra Venenosa** *(Venomous Snake)* | 1/8 | 12 | 5 | Mordida +4 1d4+2+1d6 | — | minion · livro XMM |
| **Cobra Venenosa Gigante** *(Giant Venomous Snake)* | 1/4 | 14 | 11 | Mordida +6 1d4+4+1d8 | — | minion · livro XMM |
| **Cobra Voadora** *(Flying Snake)* | 1/8 | 14 | 5 | Mordida +4 1+2d4 | — | minion · livro XMM |
| **Cocatriz** *(Cockatrice)* | 1/2 | 11 | 22 | Mordida Petrificante +3 1d4+1 + efeito (save CON CD 11) | — | minion · livro XMM |
| **Contrabandista Boromar** *(Boromar Smuggler)* | 1/2 | 13 | 27 | Espada Curta +4 1d6+2+1d4 | — | livro EFA |
| **Coruja** *(Owl)* | 0 | 11 | 1 | Talões +3 1 | — | minion · livro XMM |
| **Coruja Gigante** *(Giant Owl)* | 1/4 | 12 | 19 | Talões +4 1d10+2 | — | minion · livro XMM |
| **Corvo** *(Raven)* | 0 | 12 | 2 | Bico +4 1 | — | minion · livro XMM |
| **Crocodilo** *(Crocodile)* | 1/2 | 12 | 13 | Mordida +4 1d8+2 + efeito (save CON CD 16) | — | minion · livro XMM |
| **Cultista** *(Cultist)* | 1/8 | 12 | 9 | Foice Ritual +3 1d4+1+1 | — | minion · livro XMM |
| **Cultista de Demogorgon** *(Cultist of Demogorgon)* | 1/8 | 12 | 9 | Foice Ritual +4 1d4+2+1 | — | livro WttHC |
| **Cão da Morte** *(Death Dog)* | 1 | 12 | 39 | Mordida +4 1d4+2 + envenenado, deterioracao (save CON CD 12) ×2 | — | minion, âncora · livro XMM |
| **Cão Intermitente** *(Blink Dog)* | 1/4 | 13 | 22 | Mordida +5 1d4+3 | — | minion · livro XMM |
| **Democão** *(Demodog)* | 1 | 14 | 27 | Mordida +5 1d10+3 | — | matilha · livro WttHC |
| **Demomorcego** *(Demobat)* | 1/2 | 13 | 21 | Mordida +5 2d6+3 | — | livro WttHC |
| **Desossado** *(Boneless)* | 1 | 12 | 22 | Sufocar +4 2d4+2 + perdicao (save CON CD 16) | **Carne Desfiada** · save SAB CD 11 · em 3 · deixa medo · *rec. 6+, sai na rodada 1* | livro RHW |
| **Diabrete** *(Imp)* | 1 | 13 | 21 | Ferroada +5 1d6+3+2d6 | — | minion, âncora · livro XMM |
| **Diabrete Trapaceiro** *(Imp Trickster)* | 1 | 13 | 21 | Ferroada +5 1d6+3+2d6 | — | livro WttHC |
| **Diabrete Vil** *(Fel Imp)* | 1 | 13 | 21 | Seta de Fogo Vil +4 2d6 ×2 | — | livro WoW |
| **Doninha** *(Weasel)* | 0 | 13 | 1 | Mordida +5 1 | — | minion · livro XMM |
| **Doninha Gigante** *(Giant Weasel)* | 1/8 | 13 | 9 | Mordida +5 1d4+3 | — | minion · livro XMM |
| **Dragão Feérico Jovem** *(Faerie Dragon Youth)* | 1 | 13 | 21 | Mordida +5 1d4+3+1d4 | **Sopro de Euforia** · save SAB CD 12 · em 3 · atordoa 1 · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Dretch** | 1/4 | 11 | 18 | Dilacerar +3 1d6+1 | **Nuvem Fétida** · save CON CD 11 · em 3 · deixa envenenado · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Drow de Lolth** *(Drow of Lolth)* | 1/4 | 15 | 13 | Besta de Mão Drow +4 1d4+2 + envenenado (save CON CD 12) | — | livro FRAiF |
| **Dríade** *(Dryad)* | 1 | 16 | 22 | Açoite de Vinha +6 1d8+4 | — | minion, âncora · livro XMM |
| **Duodrone** *(Modron Duodrone)* | 1/4 | 15 | 11 | Lâmina Mecânica +3 1d6+1 ×2 | — | minion · livro XMM |
| **Eco** *(Echo)* | 1/2 | 13 | 22 | Clava +4 1d4+2 ×2 | — | livro PL |
| **Eco Vazio** *(Empty Echo)* | 1/2 | 13 | 22 | Pancada +4 1d8+2 | **Grito Estático** · 2d4 · save CON CD 11 · em 3 · *rec. 6+, sai na rodada 1* | livro PL |
| **Enxame de Corvos** *(Swarm of Ravens)* | 1/4 | 12 | 11 | Bicos +4 1d6+2 | — | minion · livro XMM |
| **Enxame de Insetos** *(Swarm of Insects)* | 1/2 | 11 | 19 | Mordidas +3 2d4+1 | — | minion · livro XMM |
| **Enxame de Larvas** *(Swarm of Larvae)* | 1 | 13 | 22 | Mordidas +4 2d6+2 | — | minion, âncora · livro XMM |
| **Enxame de Membros de Zumbi** *(Swarm of Zombie Limbs)* | 1 | 12 | 26 | Carne Podre +4 2d6+2 + envenenado (save CON CD 16) | — | livro RHW |
| **Enxame de Morcegos** *(Swarm of Bats)* | 1/4 | 12 | 11 | Mordidas +4 2d4 | — | minion · livro XMM |
| **Enxame de Piranhas** *(Swarm of Piranhas)* | 1 | 13 | 28 | Mordidas +5 2d4+3 | — | minion, âncora · livro XMM |
| **Enxame de Ratos** *(Swarm of Rats)* | 1/4 | 10 | 14 | Mordidas +2 2d4 | — | minion · livro XMM |
| **Enxame de Ratos Corrompidos** *(Swarm of Corrupted Rats)* | 1 | 12 | 27 | Mordida +4 2d4+2 | — | livro WttHC |
| **Escorpião** *(Scorpion)* | 0 | 11 | 1 | Ferroada +2 1+1d6 | — | minion · livro XMM |
| **Esfinge da Maravilha** *(Sphinx of Wonder)* | 1 | 13 | 24 | Dilacerar +5 1d4+3+2d6 | — | minion, âncora · livro XMM |
| **Espada Voadora** *(Animated Flying Sword)* | 1/4 | 17 | 14 | Corte +4 1d8+2 | — | minion · livro XMM |
| **Espantalho** *(Scarecrow)* | 1 | 11 | 27 | Garra Temível +3 2d4+1 + medo (save SAB CD 15) | **Olhar Aterrorizante** · save SAB CD 11 · deixa medo · atordoa 1 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Espectro** *(Specter)* | 1 | 12 | 22 | Drenar Vida +4 2d6 + deterioracao (save CON CD 16) | — | minion, âncora · livro XMM |
| **Espectro de Springvale** *(Springvale's Specter)* | 1 | 12 | 13 | Drenar Vida +4 2d6 + deterioracao (save CON CD 16) | **Gritos do Passado** · 2d6 · save CON CD 12 · em 3 · *a cada 2 rodadas* | livro WoW |
| **Espião** *(Spy)* | 1 | 12 | 27 | Espada Curta +4 1d6+2+2d6 | — | minion, âncora · livro XMM |
| **Esporo de Gás** *(Gas Spore Fungus)* | 1/2 | 8 | 13 | Gavinha +0 1d6 + envenenado (save CON CD 12) | — | minion · livro XMM |
| **Esqueleto** *(Skeleton)* | 1/4 | 14 | 13 | Espada Curta +5 1d6+3 | — | minion · livro XMM |
| **Esqueleto de Cavalo de Guerra** *(Warhorse Skeleton)* | 1/2 | 13 | 22 | Cascos +6 1d6+4 | — | minion · livro XMM |
| **Falcão** *(Hawk)* | 0 | 13 | 1 | Talões +5 1 | — | minion · livro XMM |
| **Filhote de Dragão de Cobre** *(Copper Dragon Wyrmling)* | 1 | 16 | 22 | Dilacerar +4 1d10+2 | **Sopro Ácido** · 4d8 · save DES CD 11 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Filhote de Dragão de Latão** *(Brass Dragon Wyrmling)* | 1 | 15 | 22 | Dilacerar +4 1d10+2 | **Sopro de Fogo** · 4d6 · save DES CD 11 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Filhote de Dragão Profundo** *(Deep Dragon Wyrmling)* | 1 | 15 | 27 | Dilacerar +4 1d8+2 | **Sopro de Pesadelo** · 2d6 · save SAB CD 11 · em 3 · deixa medo · metade quem resiste · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Filhote de Phaerimm** *(Phaerimm Hatchling)* | 1/4 | 12 | 13 | Ferrão +3 1d4+1 ×2 | — | livro FRAiF |
| **Flizzlebin** | 1 | 12 | 38 | Confete Ofuscante +5 2d6+3 | — | livro WttHC |
| **Flumph** | 1/8 | 12 | 7 | Tentáculo +4 1d4+2 | **Jato Fedorento** · save DES CD 10 · deixa envenenado · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Fungo Violeta** *(Violet Fungus)* | 1/4 | 5 | 18 | Toque Putrefato +2 1d8 ×2 | — | minion · livro XMM |
| **Garra Rastejante** *(Crawling Claw)* | 0 | 12 | 2 | Pancada +3 2 | — | minion · livro XMM |
| **Gato** *(Cat)* | 0 | 12 | 2 | Arranhão +4 1 | — | minion · livro XMM |
| **Gavião-Sanguinário** *(Blood Hawk)* | 1/8 | 12 | 7 | Bico +4 1d4+2 | — | matilha · minion · livro XMM |
| **Girino Slaad** *(Slaad Tadpole)* | 1/8 | 12 | 7 | Mordida +4 1d6+2 | — | minion · livro XMM |
| **Glóbulo de Gosma Cinzenta** *(Gray Ooze Glob)* | 1/2 | 9 | 19 | Pseudópode +3 2d8+1 | — | livro HotB |
| **Gosma Cinzenta** *(Gray Ooze)* | 1/2 | 9 | 22 | Pseudópode +3 2d8+1 | — | minion · livro XMM |
| **Gosma Cinzenta Psíquica** *(Psychic Gray Ooze)* | 1 | 9 | 37 | Pseudópode +3 3d6+1 | **Esmagamento Psíquico** · 3d8 · save INT CD 10 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Grimlock** | 1/4 | 11 | 11 | Porrete de Osso +5 1d6+3+1d4 | — | minion · livro XMM |
| **Guarda** *(Guard)* | 1/8 | 16 | 11 | Lança +3 1d6+1 | — | minion · livro XMM |
| **Guardião do Povo-Lagarto** *(Lizardfolk Warden)* | 1 | 15 | 32 | Mordida +4 1d6+2+1d6 · Pique de Osso +4 1d10+2 | — | livro HotB |
| **Guerreiro Bugbear** *(Bugbear Warrior)* | 1 | 14 | 33 | Martelo Leve +4 3d4+2 | — | minion, âncora · livro XMM |
| **Guerreiro Bullywug** *(Bullywug Warrior)* | 1/4 | 15 | 11 | Rapieira Insetoide +4 1d8+2+1d4 | — | minion · livro XMM |
| **Guerreiro Gnoll** *(Gnoll Warrior)* | 1/2 | 15 | 27 | Arco de Osso +3 1d10+1 | — | minion · livro XMM |
| **Guerreiro Goblin** *(Goblin Warrior)* | 1/4 | 15 | 10 | Cimitarra +4 1d6+2 | — | minion · livro XMM |
| **Guerreiro Hobgoblin** *(Hobgoblin Warrior)* | 1/2 | 18 | 11 | Arco Longo +3 1d8+1+3d4 | — | matilha · minion · livro XMM |
| **Guerreiro Kobold** *(Kobold Warrior)* | 1/8 | 14 | 7 | Adaga +4 1d4+2 | — | matilha · minion · livro XMM |
| **Guerreiro Sahuagin** *(Sahuagin Warrior)* | 1/2 | 12 | 22 | Garra +3 1d6+1 ×2 | — | minion · livro XMM |
| **Harpia** *(Harpy)* | 1 | 11 | 38 | Garra +3 2d4+1 | **Canção Sedutora** · save SAB CD 11 · em 3 · atordoa 2 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Hiena** *(Hyena)* | 0 | 11 | 5 | Mordida +2 1d6 | — | matilha · minion · livro XMM |
| **Hiena Gigante** *(Giant Hyena)* | 1 | 12 | 45 | Mordida +5 2d6+3 | — | minion, âncora · livro XMM |
| **Hipogrifo** *(Hippogriff)* | 1 | 11 | 26 | Dilacerar +5 1d8+3 ×2 | — | minion, âncora · livro XMM |
| **Homúnculo** *(Homunculus)* | 0 | 13 | 4 | Mordida +4 1 + envenenado (save CON CD 12) | — | minion · livro XMM |
| **Infiltrador Yuan-ti** *(Yuan-ti Infiltrator)* | 1 | 11 | 40 | Cimitarra +3 1d6+1 ×2 | — | minion, âncora · livro XMM |
| **Iota Empíreo** *(Empyrean Iota)* | 1 | 13 | 22 | Golpe do Outro Mundo +5 1d8+3 | — | minion, âncora · livro XMM |
| **Jacko** | 1 | 13 | 22 | Adaga Envenenada +5 1d4+3+1d6 ×2 | — | livro HotB |
| **Javali** *(Boar)* | 1/4 | 11 | 13 | Chifrada +3 1d6+1 | — | minion · livro XMM |
| **K-Nine** | 1 | 14 | 22 | Mordida +5 1d10+3 | — | matilha · livro PL |
| **Kenku** | 1/4 | 13 | 13 | Lâmina das Sombras +5 1d6+3 | — | minion · livro XMM |
| **Kobold Alado** *(Winged Kobold)* | 1/4 | 15 | 10 | Lâmina de Dente de Dragão +5 1d6+3 | — | matilha · minion · livro XMM |
| **Kuo-toa** | 1/4 | 13 | 18 | Lança +3 1d8+1 | **Rede Grudenta** · save DES CD 10 · atordoa 1 · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Lacaio Goblin** *(Goblin Minion)* | 1/8 | 12 | 7 | Adaga +4 1d4+2 | — | minion · livro XMM |
| **Lagarto** *(Lizard)* | 0 | 10 | 2 | Mordida +2 1 | — | minion · livro XMM |
| **Lagarto Gigante** *(Giant Lizard)* | 1/4 | 12 | 19 | Mordida +4 1d8+2 | — | minion · livro XMM |
| **Larva** | 0 | 9 | 9 | Mordida +1 1d4-1 | — | minion · livro XMM |
| **Leão** *(Lion)* | 1 | 12 | 22 | Dilacerar +5 1d8+3 ×2 | **Rugido** · save SAB CD 11 · deixa medo · *a cada 2 rodadas* | matilha · minion, âncora · livro XMM |
| **Lobo** *(Wolf)* | 1/4 | 12 | 11 | Mordida +4 1d6+2 | — | matilha · minion · livro XMM |
| **Lobo Atroz** *(Dire Wolf)* | 1 | 14 | 22 | Mordida +5 1d10+3 | — | matilha · minion, âncora · livro XMM |
| **Lâmina-Ferrão Vulkoori** *(Vulkoori Stingblade)* | 1/2 | 14 | 27 | Lâmina-Ferrão +4 1d6+2+1d4 | — | livro EFA |
| **Lêmure** *(Lemure)* | 0 | 9 | 9 | Limo Vil +2 1d4 | — | minion · livro XMM |
| **Macaco** *(Ape)* | 1/2 | 12 | 19 | Punho +5 1d4+3 ×2 | **Rocha** · 2d6+3 · rola ataque · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Magmin** | 1/2 | 14 | 13 | Toque +4 2d4+2 | — | minion · livro XMM |
| **Manes** | 1/8 | 9 | 9 | Garra +2 2d4 | — | minion · livro XMM |
| **Manes Cria do Vapor** *(Manes Vaporspawn)* | 1 | 13 | 19 | Garra +4 1d6+2+2d4 | — | minion, âncora · livro XMM |
| **Manto Negro** *(Darkmantle)* | 1/2 | 11 | 22 | Esmagar +5 1d6+3 + perdicao (save CAR CD 17) | — | minion · livro XMM |
| **Mastim** *(Mastiff)* | 1/8 | 12 | 5 | Mordida +3 1d6+1 | — | minion · livro XMM |
| **Mecanostrider** *(Mechanostrider)* | 1/2 | 13 | 34 | Bicada +4 2d4+2 | — | livro WoW |
| **Membro de Troll** *(Troll Limb)* | 1/2 | 13 | 14 | Dilacerar +6 2d4+4 | — | regenera 5/rodada · minion · livro XMM |
| **Mephit de Fumaça** *(Smoke Mephit)* | 1/4 | 12 | 13 | Garra +4 1d4+2 | **Sopro de Cinzas** · save DES CD 11 · deixa perdicao · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Mephit de Gelo** *(Ice Mephit)* | 1/2 | 11 | 21 | Garra +3 1d4+1+1d4 | **Sopro Congelante** · 3d4 · save CON CD 10 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Mephit de Lama** *(Mud Mephit)* | 1/4 | 11 | 13 | Pancada +3 1d6+1 | **Sopro de Lama** · save DES CD 11 · atordoa 1 · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Mephit de Magma** *(Magma Mephit)* | 1/2 | 11 | 18 | Garra +3 1d4+1+1d6 | **Sopro de Fogo** · 2d6 · save DES CD 11 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Mephit de Poeira** *(Dust Mephit)* | 1/2 | 12 | 17 | Garra +4 1d4+2 | **Sopro Ofuscante** · save DES CD 10 · em 3 · deixa perdicao · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Mephit de Vapor** *(Steam Mephit)* | 1/4 | 10 | 17 | Garra +2 1d4+1d4 | **Sopro de Vapor** · 2d4 · save CON CD 10 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Monodrone** *(Modron Monodrone)* | 1/8 | 15 | 5 | Engrenagem +4 1d8+2 | — | minion · livro XMM |
| **Monstro da Ferrugem** *(Rust Monster)* | 1/2 | 14 | 33 | Mordida +3 1d8+1 | — | minion · livro XMM |
| **Morcego** *(Bat)* | 0 | 12 | 1 | Mordida +4 1 | — | minion · livro XMM |
| **Morcego Gigante** *(Giant Bat)* | 1/4 | 13 | 22 | Mordida +5 1d6+3 | — | minion · livro XMM |
| **Mula** *(Mule)* | 1/8 | 10 | 11 | Cascos +4 1d4+2 | — | minion · livro XMM |
| **Murloc Coletor** *(Murloc Forager)* | 1 | 13 | 32 | Lâmina Serrilhada +4 1d6+2 ×2 | **Rajada Fria** · 2d4+3 · save FOR CD 13 · *a cada 2 rodadas* | livro WoW |
| **Myconid Adulto** *(Myconid Adult)* | 1/2 | 12 | 16 | Pancada +2 1d8+1d6 | **Esporos Pacificadores** · save CON CD 11 · atordoa 2 · *rec. 6+, sai na rodada 1* | minion · livro XMM |
| **Myconid Broto** *(Myconid Sprout)* | 0 | 10 | 3 | Pancada +1 1d4-1+1d4 | — | minion · livro XMM |
| **Narthus** | 1 | 13 | 22 | Maça Vil +4 1d6+2+1d6 ×2 | — | livro HotB |
| **Nobre** *(Noble)* | 1/8 | 15 | 9 | Rapieira +3 1d8+1 | — | minion · livro XMM |
| **Noggle Mago Selvagem** *(Noggle Wild Mage)* | 1 | 13 | 22 | Bastão Noggle +5 1d4+3+1d4 ×2 | — | livro LFL |
| **Noggle Saqueador** *(Noggle Ransacker)* | 1/4 | 12 | 13 | Golpe Sabotador +4 1d8+2 | — | livro LFL |
| **Ogro Ogrilhão** *(Ogrillon Ogre)* | 1 | 12 | 52 | Machado de Batalha +5 1d8+3 | — | minion, âncora · livro XMM |
| **Pantera** *(Panther)* | 1/4 | 13 | 13 | Dilacerar +5 1d6+3 | — | minion · livro XMM |
| **Perfurador** *(Piercer)* | 1/2 | 15 | 22 | Mordida +3 1d8+1 | **Queda** · 3d6 · save DES CD 11 · *a cada 2 rodadas* | minion · livro XMM |
| **Piranha** | 0 | 13 | 1 | Mordida +5 1 | — | minion · livro XMM |
| **Pirata** *(Pirate)* | 1 | 14 | 33 | Adaga +5 1d4+3 ×2 | **Garbo Cativante** · save SAB CD 12 · atordoa 1 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Pixie** | 1/4 | 15 | 9 | Pó de Fada +4 1 + envenenado (save CON CD 16) | — | minion · livro XMM |
| **Plebeu** *(Commoner)* | 0 | 10 | 4 | Clava +2 1d4 | — | minion · livro XMM |
| **Polvo** *(Octopus)* | 0 | 12 | 3 | Tentáculos +4 1 | — | minion · livro XMM |
| **Polvo Gigante** *(Giant Octopus)* | 1 | 11 | 45 | Tentáculos +5 2d6+3 + efeito (save CON CD 17) | — | minion, âncora · livro XMM |
| **Praga de Agulhas** *(Needle Blight)* | 1/4 | 12 | 16 | Garra +3 2d4+1 | — | minion · livro XMM |
| **Praga de Gravetos** *(Twig Blight)* | 1/8 | 14 | 7 | Garra +4 1d4+2 | — | matilha · minion · livro XMM |
| **Praga de Vinhas** *(Vine Blight)* | 1/2 | 12 | 19 | Vinha Constritora +4 1d8+2 | — | minion · livro XMM |
| **Praga de Vinhas Enredadora** *(Vine Blight Tangler)* | 1/2 | 12 | 19 | Vinha Constritora +4 1d10+2 | **Vinhas Enredadoras** · save FOR CD 12 · atordoa 1 · *rec. 5+, sai na rodada 1* | livro WttHC |
| **Pral** | 1 | 14 | 52 | Rapieira +5 1d8+3 | — | livro HotB |
| **Pseudodragão** *(Pseudodragon)* | 1/4 | 14 | 10 | Mordida +4 1d4+2 ×2 | **Ferroada** · 2d4 · save CON CD 12 · deixa envenenado · atordoa 1 · *a cada 2 rodadas* | minion · livro XMM |
| **Pteranodonte** *(Pteranodon)* | 1/4 | 13 | 13 | Mordida +4 1d8+2 | — | minion · livro XMM |
| **Pônei** *(Pony)* | 1/8 | 10 | 11 | Cascos +4 1d4+2 | — | minion · livro XMM |
| **Quadrone** *(Modron Quadrone)* | 1 | 16 | 22 | Pancada +4 1d4+2 ×4 | — | minion, âncora · livro XMM |
| **Quasit** | 1 | 13 | 25 | Dilacerar +5 1d4+3 + envenenado (save CON CD 17) | **Assustar** · save SAB CD 10 · deixa medo · *rec. 6+, sai na rodada 1* | minion, âncora · livro XMM |
| **Rato** *(Rat)* | 0 | 10 | 1 | Mordida +2 1 | — | minion · livro XMM |
| **Rato Corrompido** *(Corrupted Rat)* | 0 | 10 | 1 | Mordida +2 1 | — | livro WttHC |
| **Rato Corrompido Gigante** *(Giant Corrupted Rat)* | 1/2 | 13 | 18 | Mordida +5 1d6+3+2d4 | — | livro WttHC |
| **Rato Gigante** *(Giant Rat)* | 1/8 | 13 | 7 | Mordida +5 1d4+3 | — | matilha · minion · livro XMM |
| **Rilly June** | 1/2 | 12 | 13 | Forcado de Feno +4 1d8+2 ×2 | **Xô, Fora Daqui!** · 3d6 · save SAB CD 11 · deixa medo · metade quem resiste · *rec. 6+, sai na rodada 1* | livro WttHC |
| **Rufião Tarkanan** *(Tarkanan Ruffian)* | 1 | 13 | 32 | Lança +4 1d8+2 | — | livro EFA |
| **Rã** *(Frog)* | 0 | 11 | 1 | Mordida +3 1 | — | minion · livro XMM |
| **Rã Gigante** *(Giant Frog)* | 1/4 | 11 | 18 | Mordida +3 1d6+2 | — | minion · livro XMM |
| **Sapo Gigante** *(Giant Toad)* | 1 | 11 | 39 | Mordida +4 1d6+2+2d4 | — | minion, âncora · livro XMM |
| **Saqueador Daask** *(Daask Raider)* | 1 | 15 | 33 | Socar +5 1d4+3 | — | matilha · livro EFA |
| **Saqueador Kuo-toa** *(Kuo-toa Marauder)* | 1/2 | 12 | 22 | Cortador Salgado +4 2d6+2 | — | livro HotB |
| **Saqueador Thri-kreen** *(Thri-kreen Marauder)* | 1 | 15 | 33 | Gythka +3 1d8+1+1d4 ×2 | — | minion, âncora · livro XMM |
| **Servo de Esporos Myconid** *(Myconid Spore Servant)* | 1 | 13 | 37 | Pancada +5 1d6+3+1d4 | — | minion, âncora · livro XMM |
| **Soldado de Infantaria** *(Warrior Infantry)* | 1/8 | 13 | 9 | Lança +3 1d6+1 | — | matilha · minion · livro XMM |
| **Soldado Zhentilar** *(Zhentilar Soldier)* | 1 | 13 | 22 | Espada Curta +4 1d6+2+1d4 ×2 | **Derrubar** · 1d4+2 · save FOR CD 12 · *a cada 2 rodadas* | livro FRAiF |
| **Sombra** *(Shadow)* | 1/2 | 12 | 27 | Golpe Drenante +4 1d6+2 | — | minion · livro XMM |
| **Sprite** | 1/4 | 15 | 10 | Arco Encantador +6 1 + efeito (save CON CD 18) | — | minion · livro XMM |
| **Sprite Escaramuçador** *(Sprite Skirmisher)* | 1/4 | 15 | 10 | Arco Encantador +6 1 + efeito (save CON CD 18) | — | livro HotB |
| **Stirge** | 1/8 | 13 | 5 | Probóscide +5 1d6+3 | — | minion · livro XMM |
| **Sátiro** *(Satyr)* | 1/2 | 13 | 31 | Cascos +5 1d4+3 | **Zombaria** · 1d6+2 · save SAB CD 12 · *a cada 2 rodadas* | minion · livro XMM |
| **Tartaruga-Dragão Pandarena** *(Pandarian Dragon Turtle)* | 1/2 | 17 | 30 | Mordida +5 1d8+3 | — | livro WoW |
| **Texugo** *(Badger)* | 0 | 11 | 5 | Mordida +2 1 | — | minion · livro XMM |
| **Texugo Gigante** *(Giant Badger)* | 1/4 | 13 | 15 | Mordida +3 2d4+1 | — | minion · livro XMM |
| **Tigre** *(Tiger)* | 1 | 13 | 30 | Dilacerar +5 2d6+3 | — | minion, âncora · livro XMM |
| **Tridrone** *(Modron Tridrone)* | 1/2 | 15 | 16 | Lança Mecânica +3 1d6+1 ×3 | — | minion · livro XMM |
| **Tritão Escaramuçador** *(Merfolk Skirmisher)* | 1/8 | 11 | 11 | Lança do Oceano +2 1d6+1d4 | — | minion · livro XMM |
| **Troglodita** *(Troglodyte)* | 1/4 | 11 | 13 | Dilacerar +4 1d6+2 | — | minion · livro XMM |
| **Tubarão de Recife** *(Reef Shark)* | 1/2 | 12 | 22 | Mordida +4 2d4+2 | — | matilha · minion · livro XMM |
| **Urso-Negro** *(Black Bear)* | 1/2 | 11 | 19 | Dilacerar +4 1d6+2 ×2 | — | minion · livro XMM |
| **Urso-Pardo** *(Brown Bear)* | 1 | 11 | 22 | Mordida +5 1d8+3 · Garra +5 1d4+3 | — | minion, âncora · livro XMM |
| **Vassoura Animada** *(Animated Broom)* | 1/4 | 15 | 14 | Pancada +5 1d4+3 | — | minion · livro XMM |
| **Vespa Gigante** *(Giant Wasp)* | 1/2 | 13 | 22 | Ferroada +4 1d6+2+2d4 | — | minion · livro XMM |
| **Vinx** | 1/4 | 13 | 11 | Espada Curta +4 1d6+2 ×2 | — | livro HotB |
| **Worg** | 1/2 | 13 | 26 | Mordida +5 1d8+3 | — | minion · livro XMM |
| **Zumbi** *(Zombie)* | 1/4 | 8 | 15 | Pancada +3 1d8+1 | — | minion · livro XMM |
| **Águia** *(Eagle)* | 0 | 12 | 4 | Talões +4 1d4+2 | — | minion · livro XMM |
| **Águia Gigante** *(Giant Eagle)* | 1 | 13 | 26 | Dilacerar +5 1d4+3+1d6 ×2 | — | minion, âncora · livro XMM |
| **Ícone Infernal** *(Fiendish Icon)* | 1 | 13 | 22 | Pancada +4 1d4+2 ×2 | **Erupção Ígnea** · 2d6 · save DES CD 11 · em 3 · *a cada 2 rodadas* | livro ABH |

## Tier 2 — CR 2 a 4

185 criaturas.

| Criatura | CR | CA | HP | Golpes por rodada | Habilidade | Notas |
|---|---|---|---|---|---|---|
| **Aarakocra Aeromante** *(Aarakocra Aeromancer)* | 4 | 16 | 66 | Cajado do Vento +5 1d8+3+2d10 ×2 | — | minion, âncora · livro XMM |
| **Alce Gigante** *(Giant Elk)* | 2 | 14 | 42 | Investida +6 2d6+4+2d4 | — | minion, âncora · livro XMM |
| **Alossauro** *(Allosaurus)* | 2 | 13 | 51 | Mordida +6 2d10+4 | — | minion, âncora · livro XMM |
| **Andarilho da Névoa** *(Mist Wanderer)* | 3 | 13 | 52 | Rajada Radiante +5 2d10+3 ×2 | — | livro RHW |
| **Ankheg** | 2 | 14 | 45 | Mordida +5 2d6+3+1d6 | **Borrifo Ácido** · 4d6 · save DES CD 12 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | minion, âncora · livro XMM |
| **Anquilossauro** *(Ankylosaurus)* | 3 | 15 | 68 | Cauda +6 1d10+4 ×2 | — | minion, âncora · livro XMM |
| **Aprendiz de Mago** *(Mage Apprentice)* | 2 | 15 | 49 | Rajada Arcana +5 2d10+3 | — | minion, âncora · livro XMM |
| **Aranea** | 2 | 14 | 66 | Mordida +5 1d6+3+1d4 ×2 | — | livro FRAiF |
| **Aranha de Fase** *(Phase Spider)* | 3 | 14 | 45 | Mordida +5 1d10+3+2d8 ×2 | — | minion, âncora · livro XMM |
| **Arquelonte** *(Archelon)* | 4 | 17 | 90 | Mordida +6 3d6+4 ×2 | — | minion, âncora · livro XMM |
| **Artífice Cannith** *(Cannith Artificer)* | 4 | 16 | 71 | Maça Aríete +6 3d6+4 ×2 | — | livro EFA |
| **Banshee** | 4 | 12 | 54 | Toque Corruptor +5 1d8+3 ×2 | **Lamento Mortal** · 3d6 · save CON CD 13 · em 3 · *rec. 6+, sai na rodada 1* | minion, âncora · livro XMM |
| **Baron Ashbury** | 4 | 16 | 82 | Rajada de Dor +4 1d10+2 ×2 | **Asfixiar** · 4d8 · save CON CD 13 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | livro WoW |
| **Basilisco** *(Basilisk)* | 3 | 15 | 52 | Mordida +5 2d6+3+2d6 | **Olhar Petrificante** · save CON CD 12 · em 3 · atordoa 2 · *rec. 4+, sai na rodada 1* | minion, âncora · livro XMM |
| **Batedor Phaerimm** *(Phaerimm Scout)* | 2 | 13 | 44 | Ferrão +3 1d6+1+2d8 ×2 | — | livro NF |
| **Berserker** | 2 | 13 | 67 | Machado Grande +5 1d12+3 | — | minion, âncora · livro XMM |
| **Berserker Enferrujado** *(Rusted Berserker)* | 4 | 16 | 82 | Espada Grande +6 2d6+4 + envenenado (save CON CD 18) ×2 | — | livro FRAiF |
| **Boca Balbuciante** *(Gibbering Mouther)* | 2 | 9 | 52 | Mordida +2 2d6 | **Cuspe Ofuscante** · 2d6 · save DES CD 10 · em 3 · deixa perdicao · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Bruxa do Mar** *(Sea Hag)* | 2 | 14 | 52 | Garra +5 2d6+3 | **Olhar da Morte** · 3d8 · save SAB CD 11 · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Bruxa Verde** *(Green Hag)* | 3 | 17 | 82 | Garra +6 1d8+4+1d6 ×2 | — | minion, âncora · livro XMM |
| **Bugbear Espreitador** *(Bugbear Stalker)* | 3 | 15 | 65 | Azagaia +5 3d6+3 ×2 | — | minion, âncora · livro XMM |
| **Capitão Bandido** *(Bandit Captain)* | 2 | 15 | 52 | Cimitarra +5 1d6+3 ×2 | — | minion, âncora · livro XMM |
| **Capitão Batedor** *(Scout Captain)* | 3 | 15 | 66 | Espada Curta +5 1d6+3 ×2 | — | minion, âncora · livro XMM |
| **Capitão da Guarda** *(Guard Captain)* | 4 | 18 | 75 | Azagaia +6 3d6+4 ×2 | — | minion, âncora · livro XMM |
| **Capitão Hobgoblin** *(Hobgoblin Captain)* | 3 | 17 | 58 | Espada Grande +4 2d6+2+1d6 ×2 | — | minion, âncora · livro XMM |
| **Cavaleiro** *(Knight)* | 3 | 18 | 52 | Espada Grande +5 2d6+3+1d8 ×2 | — | minion, âncora · livro XMM |
| **Cavaleiro da Garra Esmeralda** *(Emerald Claw Knight)* | 2 | 18 | 52 | Mangual +5 1d8+3 ×2 | — | livro EFA |
| **Chefe Capanga** *(Tough Boss)* | 4 | 16 | 82 | Martelo de Guerra +5 2d8+3 ×2 | — | matilha · minion, âncora · livro XMM |
| **Chuul** | 4 | 16 | 76 | Pinça +6 1d10+4 ×2 | **Tentáculos Paralisantes** · save CON CD 13 · deixa envenenado · atordoa 2 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Clamador do Vazio** *(Voidcaller)* | 3 | 16 | 49 | Rajada do Vazio +6 1d6+4 ×2 | — | livro WoW |
| **Cobra Constritora Gigante** *(Giant Constrictor Snake)* | 2 | 12 | 60 | Mordida +6 2d6+4 | **Constrição** · 2d8+4 · save FOR CD 14 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Comandante da Garra Esmeralda** *(Emerald Claw Commander)* | 4 | 20 | 78 | Mangual +6 1d8+4 ×2 | — | livro EFA |
| **Couatl** | 4 | 19 | 60 | Mordida +7 1d12+5 + envenenado (save CON CD 19) | **Constrição** · 1d6+5 · save FOR CD 15 · atordoa 1 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Cria de Demogorgon** *(Demogorgon Spawn)* | 2 | 15 | 44 | Garra +5 1d6+3 ×2 | — | regenera 5/rodada · livro WttHC |
| **Crânio Flamejante** *(Flameskull)* | 4 | 13 | 40 | Raio de Fogo +5 3d6+3 ×2 | — | minion, âncora · livro XMM |
| **Cubo Gelatinoso** *(Gelatinous Cube)* | 2 | 6 | 63 | Pseudópode +4 3d6+2 | **Engolfar** · 3d6+3d6 · save DES CD 12 · em 3 · atordoa 1 · metade quem resiste · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Cão Infernal** *(Hell Hound)* | 3 | 15 | 58 | Mordida +5 1d8+3+1d6 ×2 | **Sopro de Fogo** · 5d6 · save DES CD 12 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | matilha · minion, âncora · livro XMM |
| **Cérebro no Pote** *(Brain in a Jar)* | 3 | 11 | 55 | Rajada Disruptiva +6 2d6+4 ×2 | **Rajada Mental** · 4d6 · save INT CD 14 · em 3 · atordoa 1 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro RHW |
| **Demônio das Sombras** *(Shadow Demon)* | 4 | 14 | 66 | Garra Umbral +5 3d8+3 | — | minion, âncora · livro XMM |
| **Devorador de Intelecto** *(Intellect Devourer)* | 2 | 12 | 28 | Garra +4 2d4+2 | **Devorar Intelecto** · 2d10 · save INT CD 12 · atordoa 1 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Diabo Barbado** *(Bearded Devil)* | 3 | 13 | 58 | Barba +5 1d8+3 + envenenado (save CON CD 17) · Glaive Infernal +5 1d10+3 | — | minion, âncora · livro XMM |
| **Diabo Ceifador** *(Harvester Devil)* | 3 | 14 | 65 | Lâmina Infernal +5 1d6+3+2d6 ×2 | **Contrato Compulsório** · save CAR CD 14 · atordoa 2 · *rec. 6+, sai na rodada 1* | livro ABH |
| **Diabo Espinhoso** *(Spined Devil)* | 2 | 13 | 45 | Forcado Infernal +4 1d6+2+1d6 ×2 | — | minion, âncora · livro XMM |
| **Donzela-Cisne** *(Swanmay)* | 3 | 14 | 71 | Bico +6 1d6+4 ×2 | — | livro FRAiF |
| **Doppelganger** | 3 | 14 | 52 | Pancada +6 2d6+4 ×2 | **Semblante Perturbador** · save SAB CD 12 · em 3 · deixa medo · *rec. 6+, sai na rodada 1* | minion, âncora · livro XMM |
| **Dragão das Sombras Juvenil** *(Juvenile Shadow Dragon)* | 4 | 15 | 45 | Dilacerar +5 1d8+3+1d6 ×2 | **Sopro Sombrio** · 5d6 · save DES CD 13 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Dragão Feérico Adulto** *(Faerie Dragon Adult)* | 2 | 15 | 35 | Mordida +7 1d4+5+1d6 | **Sopro de Euforia** · save SAB CD 13 · em 3 · atordoa 2 · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Druida** *(Druid)* | 2 | 13 | 44 | Cajado de Vinhas +5 1d8+3+1d4 ×2 | — | minion, âncora · livro XMM |
| **Eco Despedaçado** *(Shattered Echo)* | 3 | 13 | 60 | Pancada +6 2d10+4 ×2 | **Grito Sobrenatural** · 2d8 · save CON CD 13 · em 3 · deixa medo · *rec. 6+, sai na rodada 1* | livro PL |
| **Elefante** *(Elephant)* | 4 | 12 | 76 | Chifrada +8 2d8+6 ×2 | **Atropelar** · 2d10+6 · save DES CD 16 · metade quem resiste · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Enxame de Cobras Venenosas** *(Swarm of Venomous Snakes)* | 2 | 14 | 36 | Mordidas +6 1d8+4+3d6 | — | minion, âncora · livro XMM |
| **Enxame de Dretches** *(Swarm of Dretches)* | 4 | 12 | 45 | Dilacerar +4 3d6+2 ×2 | — | minion, âncora · livro XMM |
| **Enxame de Garras Rastejantes** *(Swarm of Crawling Claws)* | 3 | 12 | 49 | Enxame de Mãos +4 4d8+2 | — | minion, âncora · livro XMM |
| **Enxame de Gremishkas** *(Swarm of Gremishkas)* | 2 | 14 | 31 | Mordidas em Enxame +4 3d6+2+2d6 | — | livro RHW |
| **Enxame de Insetos Infestantes** *(Swarm of Infesting Insects)* | 2 | 13 | 33 | Infestação +4 4d4+2 + perdicao, exaustao, deterioracao, envenenado (save CON CD 11) | — | livro RHW |
| **Enxame de Insetos Vorazes** *(Swarm of Ravenous Insects)* | 3 | 13 | 39 | Mordidas Vorazes +4 4d8+2 + envenenado (save CON CD 16) | — | livro RHW |
| **Enxame de Lêmures** *(Swarm of Lemures)* | 3 | 12 | 45 | Limo Vil +4 2d8+2 ×2 | — | minion, âncora · livro XMM |
| **Enxame de Stirges** *(Swarm of Stirges)* | 2 | 14 | 36 | Enxame de Probóscides +5 2d10+3 | — | minion, âncora · livro XMM |
| **Escorpião Gigante** *(Giant Scorpion)* | 3 | 15 | 52 | Garra +5 1d6+3 ×2 · Ferroada +5 1d8+3+2d10 | — | minion, âncora · livro XMM |
| **Escriba Sivis** *(Sivis Scribe)* | 3 | 15 | 56 | Sigilo Explosivo +5 3d6+3 ×2 | — | livro EFA |
| **Espectador** *(Spectator)* | 3 | 14 | 45 | Mordida +4 1d6+2 | **Raios Oculares** · 2d4 · save SAB CD 12 · em 2 · *a cada 1 rodadas* | minion, âncora · livro XMM |
| **Espreitador da Carniça** *(Carrion Stalker)* | 3 | 15 | 55 | Tentáculo +5 2d4+3 ×2 · Ferrão +5 2d6 + envenenado (save CON CD 13) | — | livro RHW |
| **Esqueleto de Minotauro** *(Minotaur Skeleton)* | 2 | 12 | 45 | Pancada +6 2d10+4 | — | minion, âncora · livro XMM |
| **Esqueleto de Strahd** *(Strahd Skeleton)* | 4 | 16 | 65 | Espada Longa Vampírica +5 1d8+3+2d6 + deterioracao (save CON CD 17) ×2 | **Golpe de Escudo** · 2d6+3 · save FOR CD 13 · *a cada 2 rodadas* | livro RHW |
| **Esqueleto Flamejante** *(Flaming Skeleton)* | 3 | 15 | 65 | Cetro de Chamas +4 1d6+2+1d6 ×2 | — | minion, âncora · livro XMM |
| **Estranho da Água** *(Water Weird)* | 3 | 13 | 65 | Vagalhão +5 3d6+3 + efeito (save CON CD 17) | — | minion, âncora · livro XMM |
| **Ettercap** | 2 | 13 | 44 | Mordida +4 1d6+2+1d4 + envenenado (save CON CD 16) · Garra +4 2d4+2 | **Fio de Teia** · save DES CD 12 · atordoa 1 · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Ettin** | 4 | 12 | 85 | Machado de Batalha +7 2d8+5 · Maça Estrela +7 2d8+5 | — | minion, âncora · livro XMM |
| **Executor Orien** *(Orien Enforcer)* | 4 | 16 | 55 | Adaga +6 2d4+4+2d6 ×3 | **Gaiola de Relâmpagos** · 3d8 · save CON CD 13 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro EFA |
| **Fantasma** *(Ghost)* | 4 | 11 | 45 | Toque Definhador +5 3d10+3 ×2 | **Possessão** · save CAR CD 13 · atordoa 1 · *rec. 6+, sai na rodada 1* | minion, âncora · livro XMM |
| **Fanático do Culto** *(Cultist Fanatic)* | 2 | 13 | 44 | Lâmina do Pacto +4 1d8+2+2d6 | — | minion, âncora · livro XMM |
| **Fera Deslocadora** *(Displacer Beast)* | 3 | 13 | 76 | Dilacerar +6 1d10+4 · Tentáculo +6 2d6+4 | — | minion, âncora · livro XMM |
| **Figura de Cera** *(Waxwork)* | 3 | 14 | 52 | Faca de Escultor +5 2d6+3 ×2 | — | livro RHW |
| **Filhote de Bulette** *(Bulette Pup)* | 2 | 16 | 45 | Mordida +5 2d10+3 | — | minion, âncora · livro XMM |
| **Filhote de Dragão Azul** *(Blue Dragon Wyrmling)* | 3 | 17 | 65 | Dilacerar +5 1d10+3+1d6 ×2 | **Sopro de Relâmpago** · 6d6 · save DES CD 12 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Filhote de Dragão Branco** *(White Dragon Wyrmling)* | 2 | 16 | 32 | Dilacerar +4 1d8+2+1d4 ×2 | **Sopro Gélido** · 5d8 · save CON CD 12 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Filhote de Dragão de Bronze** *(Bronze Dragon Wyrmling)* | 2 | 15 | 39 | Dilacerar +5 1d10+3 ×2 | **Sopro de Relâmpago** · 3d10 · save DES CD 12 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Filhote de Dragão de Ouro** *(Gold Dragon Wyrmling)* | 3 | 17 | 60 | Dilacerar +6 1d10+4 ×2 | **Sopro de Fogo** · 4d10 · save DES CD 13 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Filhote de Dragão de Prata** *(Silver Dragon Wyrmling)* | 2 | 17 | 45 | Dilacerar +6 1d10+4 ×2 | **Sopro Gélido** · 4d8 · save CON CD 13 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Filhote de Dragão Espiritual** *(Spirit Dragon Wyrmling)* | 2 | 16 | 52 | Dilacerar +4 2d6+2+1d6 | **Sopro Ruinoso** · 3d8 · save CON CD 12 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Filhote de Dragão Negro** *(Black Dragon Wyrmling)* | 2 | 17 | 33 | Dilacerar +4 1d6+2+1d4 ×2 | **Sopro Ácido** · 5d8 · save DES CD 11 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Filhote de Dragão Verde** *(Green Dragon Wyrmling)* | 2 | 17 | 38 | Dilacerar +4 1d10+2+1d6 ×2 | **Sopro Venenoso** · 6d6 · save CON CD 11 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Filhote de Dragão Vermelho** *(Red Dragon Wyrmling)* | 4 | 17 | 75 | Dilacerar +6 1d10+4+1d6 ×2 | **Sopro de Fogo** · 7d6 · save DES CD 13 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Fogo-Fátuo** *(Will-o'-Wisp)* | 2 | 19 | 27 | Choque +4 2d8+2 | — | minion, âncora · livro XMM |
| **Foreman Rhahk'Zor** | 3 | 13 | 76 | Punho +6 2d6+4 | **Malho Redemoinho** · 1d12+4 · save DES CD 14 · em 3 · *rec. 5+, sai na rodada 1* | livro WoW |
| **Furbolg Totêmico** *(Furbolg Totemic)* | 4 | 13 | 71 | Bordão +4 1d8+2+1d10 ×2 | — | livro WoW |
| **Geist Vingativo** *(Vengeful Geist)* | 3 | 14 | 66 | Garra +6 2d6+4 | — | matilha · livro ICC |
| **Geleia Ocre** *(Ochre Jelly)* | 2 | 8 | 52 | Pseudópode +4 3d6+2 | — | minion, âncora · livro XMM |
| **Gennifer Weathermay-Foxgrove** | 3 | 14 | 44 | Adaga Abençoada +4 1d4+2+2d8 ×2 | **Proteção Esotérica** · 4d8 · save CON CD 13 · em 3 · atordoa 1 · *rec. 6+, sai na rodada 1* | livro RHW |
| **Geomante Povo-Lagarto** *(Lizardfolk Geomancer)* | 2 | 13 | 33 | Explosão de Terra +4 2d6+2 ×2 | **Chuva de Pedras** · 6d4 · save CON CD 12 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Gilnid** | 4 | 15 | 90 | Maça Abrasadora +6 1d6+4+1d6 ×2 | — | livro WoW |
| **Goblin Agourento** *(Goblin Hexer)* | 3 | 13 | 45 | Bastão de Maldição +5 2d8+3 ×2 | — | minion, âncora · livro XMM |
| **Gosma da Pestilência** *(Plagueworks Ooze)* | 4 | 7 | 67 | Pseudópode Grudento +5 4d6+3 | — | livro ICC |
| **Grell** | 3 | 12 | 55 | Bico +4 2d8+2 · Tentáculos Paralisantes +4 1d10+2 + envenenado (save CON CD 11) | — | minion, âncora · livro XMM |
| **Gremishka** | 2 | 14 | 31 | Mordida +4 1d6+2+2d6 | — | livro RHW |
| **Grick** | 2 | 14 | 54 | Bico +4 2d6+2 · Tentáculos +4 1d10+2 | — | minion, âncora · livro XMM |
| **Grifo** *(Griffon)* | 2 | 12 | 59 | Dilacerar +6 1d8+4 ×2 | — | minion, âncora · livro XMM |
| **Guarda Nimblewright** *(Nimblewright Guard)* | 3 | 16 | 67 | Cimitarra +6 1d6+4 ×3 | — | livro FRAiF |
| **Guarda Vil** *(Felguard)* | 4 | 17 | 60 | Machado de Batalha Vil +5 2d8+3+2d6 ×2 | — | matilha · livro WoW |
| **Guerreiro Githyanki** *(Githyanki Warrior)* | 3 | 17 | 49 | Lâmina Psi +4 2d6+2+2d6 ×2 | — | minion, âncora · livro XMM |
| **Gárgula** *(Gargoyle)* | 2 | 15 | 67 | Garra +4 2d4+2 ×2 | — | minion, âncora · livro XMM |
| **Hendrik von Aubrecker** | 3 | 15 | 65 | Pancada +6 1d8+4 ×2 | **Agulha Entorpecente** · 2d6 · save CON CD 14 · metade quem resiste · *a cada 2 rodadas* | livro PL |
| **Herdeiro Lyrandar** *(Lyrandar Scion)* | 4 | 13 | 60 | Raio Trovejante +6 2d6+4+2d8 ×2 | — | livro EFA |
| **Herdeiro Vadalis** *(Vadalis Heir)* | 4 | 14 | 52 | Cimitarra +5 1d6+3+1d6 ×4 | — | matilha · livro EFA |
| **Hipopótamo** *(Hippopotamus)* | 4 | 14 | 82 | Mordida +7 2d10+5 ×2 | — | minion, âncora · livro XMM |
| **Homem-Corvo** *(Wereraven)* | 2 | 12 | 54 | Arranhão +4 2d4+2 ×2 | — | livro RHW |
| **Homem-Javali** *(Wereboar)* | 4 | 15 | 97 | Azagaia +5 3d6+3 ×2 | — | minion, âncora · livro XMM |
| **Homem-Rato** *(Wererat)* | 2 | 13 | 60 | Arranhão +5 1d6+3 ×2 | — | minion, âncora · livro XMM |
| **Homem-Tigre** *(Weretiger)* | 4 | 12 | 120 | Arranhão +5 2d6+3 ×2 | — | minion, âncora · livro XMM |
| **Horror da Névoa** *(Mist Horror)* | 3 | 13 | 45 | Rasgo Mental +5 1d10+3 ×2 | **Incutir Pavor** · save SAB CD 13 · em 3 · deixa medo · *rec. 4+, sai na rodada 1* | livro RHW |
| **Horror Elmado** *(Helmed Horror)* | 4 | 20 | 67 | Espada Arcana +6 1d8+4+1d10 ×2 | — | minion, âncora · livro XMM |
| **Horror Gancho** *(Hook Horror)* | 3 | 15 | 75 | Gancho +6 2d6+4 ×2 | — | minion, âncora · livro XMM |
| **Investigador Medani** *(Medani Inquisitive)* | 3 | 14 | 45 | Cajado Torto +4 1d8+2 ×3 | **Olho Inquisitivo** · 3d6 · save SAB CD 13 · metade quem resiste · *a cada 2 rodadas* | livro EFA |
| **Ivlis** | 2 | 13 | 49 | Rajada do Caos +4 2d6 ×3 | **Comando Sinistro** · save SAB CD 12 · atordoa 1 · *rec. 5+, sai na rodada 1* | livro HotB |
| **Javali Gigante** *(Giant Boar)* | 2 | 13 | 42 | Chifrada +5 2d6+3 | — | minion, âncora · livro XMM |
| **Korex** | 2 | 13 | 52 | Faca Rançosa +5 2d4+3+2d6 + envenenado (save CON CD 17) | **Flauta Hipnótica** · 4d6 · save SAB CD 12 · atordoa 1 · metade quem resiste · *a cada 2 rodadas* | livro WttHC |
| **Laurie Weathermay-Foxgrove** | 3 | 16 | 65 | Teia Fina +6 1d8+4+1d6 ×2 | — | livro RHW |
| **Lobisomem** *(Werewolf)* | 3 | 15 | 71 | Arranhão +5 2d6+3 ×2 | — | matilha · minion, âncora · livro XMM |
| **Lobo do Inverno** *(Winter Wolf)* | 3 | 13 | 75 | Mordida +6 2d6+4 | **Sopro Gélido** · 4d8 · save CON CD 12 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | matilha · minion, âncora · livro XMM |
| **Lâmia** *(Lamia)* | 4 | 13 | 97 | Garra +5 1d8+3+2d6 ×2 | **Toque Corruptor** · 3d8 · save SAB CD 13 · deixa envenenado · atordoa 1 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Lívido** *(Ghast)* | 2 | 13 | 36 | Garra +5 2d6+3 + efeito (save CON CD 10) | — | minion, âncora · livro XMM |
| **Magen Caldeirão** *(Caldron Magen)* | 4 | 20 | 67 | Punho Estendido +6 1d8+4+1d10 ×2 | — | livro NF |
| **Mantícora** *(Manticore)* | 3 | 14 | 68 | Dilacerar +5 1d8+3 ×3 | — | minion, âncora · livro XMM |
| **Merrow** | 2 | 13 | 45 | Mordida +6 1d4+4 + envenenado (save CON CD 18) ×2 | — | minion, âncora · livro XMM |
| **Merrow Língua-Dupla** *(Merrow Doublespeaker)* | 4 | 14 | 67 | Cauda Espinhosa +6 3d6+4 ×3 | — | livro LFL |
| **Minotauro de Baphomet** *(Minotaur of Baphomet)* | 3 | 14 | 85 | Glaive Abissal +6 1d12+4+3d6 | **Chifrada** · 4d6+4 · rola ataque · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Monge Githzerai** *(Githzerai Monk)* | 2 | 14 | 38 | Golpe Psi +4 1d8+2+2d8 ×2 | — | minion, âncora · livro XMM |
| **Monitor Kuo-toa** *(Kuo-toa Monitor)* | 3 | 13 | 65 | Chicote de Osso +5 1d6+3+2d6 ×2 | — | minion, âncora · livro XMM |
| **Monstruosidade Pustulenta** *(Pustulant Monstrosity)* | 2 | 9 | 57 | Pancada +6 1d8+4 | **Cuspir Praga** · 1d6 · save DES CD 14 · deixa envenenado · *a cada 2 rodadas* | livro WoW |
| **Montaria Nimblewright** *(Nimblewright Steed)* | 2 | 16 | 47 | Cascos +6 1d8+3 | — | livro FRAiF |
| **Murloc Oráculo** *(Murloc Oracle)* | 3 | 15 | 54 | Cajado de Coral +5 1d6+3+1d6 ×2 | — | livro WoW |
| **Myconid Soberano** *(Myconid Sovereign)* | 2 | 13 | 45 | Pancada +3 2d4+1+2d4 | **Esporos Pacificadores** · save CON CD 12 · atordoa 2 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Médico Jorasco** *(Jorasco Medic)* | 4 | 16 | 58 | Rajada Radiante +5 2d6 + perdicao (save CAR CD 17) ×2 | — | livro EFA |
| **Mímico** *(Mimic)* | 2 | 12 | 58 | Mordida +5 1d8+3+1d8 | — | minion, âncora · livro XMM |
| **Múmia** *(Mummy)* | 3 | 11 | 58 | Punho Putrefato +5 1d10+3+3d6 + deterioracao (save CON CD 17) ×2 | **Olhar Aterrador** · save SAB CD 11 · deixa medo · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Naga Ossuária** *(Bone Naga)* | 4 | 15 | 65 | Mordida +5 2d6+3+2d6 ×2 | **Olhar Serpentino** · 3d6+3 · save SAB CD 13 · atordoa 1 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Nothic** | 2 | 15 | 45 | Garra +5 1d10+3 ×2 | **Olhar Putrefato** · 5d6 · save CON CD 13 · metade quem resiste · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Ogro** *(Ogre)* | 2 | 11 | 68 | Clava Grande +6 2d8+4 | — | minion, âncora · livro XMM |
| **Orca** *(Killer Whale)* | 3 | 12 | 90 | Mordida +6 5d6+4 | — | minion, âncora · livro XMM |
| **Paladino Zhentilar de Bane** *(Zhentilar Paladin of Bane)* | 4 | 18 | 58 | Lâmina da Perdição +5 1d8+3+2d6 ×3 | — | livro FRAiF |
| **Pentadrone** *(Modron Pentadrone)* | 2 | 16 | 32 | Pancada +4 1d6+2 ×5 | — | minion, âncora · livro XMM |
| **Peritonte** *(Peryton)* | 2 | 13 | 33 | Chifrada +5 1d8+3 · Talões +5 2d4+3 | — | minion, âncora · livro XMM |
| **Pesadelo** *(Nightmare)* | 3 | 13 | 68 | Cascos +6 2d8+4+3d6 | — | minion, âncora · livro XMM |
| **Plesiossauro** *(Plesiosaurus)* | 2 | 13 | 68 | Mordida +6 2d6+4 | — | minion, âncora · livro XMM |
| **Poltergeist** | 2 | 12 | 22 | Pancada de Objeto +4 2d4+2 | **Empurrão Telecinético** · 2d6+2 · save FOR CD 12 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Presa de Yeenoghu Gnoll** *(Gnoll Fang of Yeenoghu)* | 4 | 14 | 71 | Mordida +5 1d6+3+2d6 + envenenado (save CON CD 17) · Mangual de Osso +5 1d8+3 ×2 | — | minion, âncora · livro XMM |
| **Pudim Negro** *(Black Pudding)* | 4 | 7 | 68 | Pseudópode Dissolvente +5 4d6+3 | — | minion, âncora · livro XMM |
| **Pégaso** *(Pegasus)* | 2 | 12 | 59 | Cascos +6 1d6+4+2d4 | — | minion, âncora · livro XMM |
| **Quaggoth** | 2 | 13 | 45 | Garra +5 1d6+3 ×2 | — | minion, âncora · livro XMM |
| **Rastejante da Carniça** *(Carrion Crawler)* | 2 | 13 | 51 | Mordida +4 2d4+2+1d6 | **Tentáculos Paralisantes** · save CON CD 12 · deixa envenenado · atordoa 2 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Rinoceronte** *(Rhinoceros)* | 2 | 13 | 45 | Chifrada +7 2d8+5 | — | minion, âncora · livro XMM |
| **Sacerdote** *(Priest)* | 2 | 13 | 38 | Maça +5 1d6+3+2d4 ×2 | — | minion, âncora · livro XMM |
| **Sacerdote do Veneno Vulkoori** *(Vulkoori Venom Priest)* | 2 | 15 | 44 | Cajado Venenoso +4 2d6+2 + envenenado (save CON CD 16) | — | livro EFA |
| **Sacerdote Sahuagin** *(Sahuagin Priest)* | 2 | 12 | 38 | Mandíbulas Espectrais +4 2d8+2 ×2 | — | minion, âncora · livro XMM |
| **Senhor da Matilha Gnoll** *(Gnoll Pack Lord)* | 2 | 15 | 49 | Chicote de Osso +5 2d4+3 ×2 | — | minion, âncora · livro XMM |
| **Sentinela Azer** *(Azer Sentinel)* | 2 | 17 | 39 | Martelo Ardente +5 1d10+3+1d6 | — | minion, âncora · livro XMM |
| **Serpente Polar** *(Polar Serpent)* | 3 | 14 | 58 | Mordida +6 1d8+4+1d6 | **Constrição** · 1d6+2d6 · save FOR CD 14 · atordoa 1 · *a cada 2 rodadas* | livro FRAiF |
| **Servo de Vampiro** *(Vampire Familiar)* | 3 | 15 | 65 | Adaga Umbral +5 1d4+3+3d4 ×2 | — | minion, âncora · livro XMM |
| **Sneed's Shredder** | 4 | 16 | 93 | Serra a Vapor +6 1d10+4 ×2 | **Aterrorizar** · save SAB CD 13 · deixa medo · *rec. 5+, sai na rodada 1* | livro WoW |
| **Soberano Povo-Lagarto** *(Lizardfolk Sovereign)* | 4 | 15 | 78 | Mordida +5 1d10+3 · Malho de Terra +5 2d6+3 | — | minion, âncora · livro XMM |
| **Soldado Centauro** *(Centaur Trooper)* | 2 | 16 | 45 | Pique +6 1d10+4 ×2 | **Investida Atropeladora** · 1d6+4 · save FOR CD 14 · *rec. 5+, sai na rodada 1* | minion, âncora · livro XMM |
| **Solucionador Ghallanda** *(Ghallanda Troubleshooter)* | 3 | 14 | 78 | Adaga Envenenada +5 1d4+3 + envenenado (save CON CD 17) ×2 | — | livro EFA |
| **Strigoi** | 4 | 16 | 52 | Garra +5 2d6+3 ×2 · Probóscide +5 1d4+3+2d6 + deterioracao (save CON CD 17) | **Enxame Protetor** · 1d6 · save CON CD 13 · deixa envenenado · *rec. 6+, sai na rodada 1* | livro RHW |
| **Sábio do Brejo Bullywug** *(Bullywug Bog Sage)* | 4 | 16 | 52 | Cajado do Brejo +5 1d8+3+3d6 ×2 | — | minion, âncora · livro XMM |
| **Sátiro Espreita-Sombra** *(Shadowstalker Satyr)* | 2 | 15 | 55 | Lâmina Vil +5 1d6+3+1d4 ×2 | — | livro WoW |
| **Sátiro Juravil** *(Felsworn Satyr)* | 4 | 15 | 78 | Garra +5 2d6+3+1d6 ×2 | — | livro WoW |
| **Súcubo** *(Succubus)* | 4 | 15 | 71 | Toque Demoníaco +7 2d10+5 | **Beijo Drenante** · 3d8 · save CON CD 15 · metade quem resiste · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Tapete Sufocante** *(Animated Rug of Smothering)* | 2 | 12 | 27 | Sufocar +5 2d6+3 + perdicao (save CON CD 17) | — | minion, âncora · livro XMM |
| **Thonot Quaggoth** *(Quaggoth Thonot)* | 3 | 15 | 67 | Garra +5 1d6+3+2d4 ×2 | — | minion, âncora · livro XMM |
| **Tigre-Dente-de-Sabre** *(Saber-Toothed Tiger)* | 2 | 13 | 52 | Dilacerar +6 2d6+4 ×2 | — | minion, âncora · livro XMM |
| **Tubarão Caçador** *(Hunter Shark)* | 2 | 12 | 45 | Mordida +6 3d6+4 | — | minion, âncora · livro XMM |
| **Urso-Coruja** *(Owlbear)* | 3 | 13 | 59 | Dilacerar +7 2d8+5 ×2 | — | minion, âncora · livro XMM |
| **Urso-Polar** *(Polar Bear)* | 2 | 12 | 42 | Dilacerar +7 1d8+5 ×2 | — | minion, âncora · livro XMM |
| **Veterano** *(Warrior Veteran)* | 3 | 17 | 65 | Espada Grande +5 2d6+3 ×2 | — | minion, âncora · livro XMM |
| **Wight** | 3 | 14 | 82 | Espada Necrótica +4 1d8+2+1d8 ×2 | **Drenar Vida** · 1d8+2 · save CON CD 13 · deixa deterioracao · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Wight Bebedor de Vida** *(Wight Lifedrinker)* | 3 | 14 | 82 | Espada Necrótica +4 1d8+2+1d8 ×2 | **Beber Vida** · 1d8+2 · save CON CD 13 · *rec. 5+, sai na rodada 1* | livro HotB |
| **Yeti** | 3 | 12 | 51 | Garra +6 1d6+4+1d6 ×2 | **Olhar Gélido** · 2d4 · save CON CD 13 · atordoa 1 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Yuan-ti Malison (Tipo 1)** *(Yuan-ti Malison (Type 1))* | 3 | 12 | 66 | Mordida +5 1d4+3+2d6 ×2 | — | minion, âncora · livro XMM |
| **Yuan-ti Malison (Tipo 2)** *(Yuan-ti Malison (Type 2))* | 3 | 12 | 66 | Mordida +5 1d8+3+2d6 ×2 | — | minion, âncora · livro XMM |
| **Yuan-ti Malison (Tipo 3)** *(Yuan-ti Malison (Type 3))* | 3 | 12 | 66 | Explosão de Veneno +5 2d8+3 ×2 | **Constrição** · 4d8+3 · save FOR CD 13 · atordoa 1 · *a cada 2 rodadas* | minion, âncora · livro XMM |
| **Zumbi de Ogro** *(Ogre Zombie)* | 2 | 8 | 85 | Pancada +6 2d8+4 | — | minion, âncora · livro XMM |
| **Zumbi Propagador da Praga** *(Zombie Plague Spreader)* | 4 | 10 | 78 | Pancada +5 1d6+3+2d8 ×2 | **Miasma Virulento** · 4d6 · save CON CD 12 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | livro RHW |
| **Árvore das Cabeças da Morte** *(Death's Head Tree)* | 4 | 15 | 95 | Pancada +6 2d10+4 ×2 | **Cabeça Explosiva** · 3d6 · save DES CD 14 · em 3 · deixa envenenado · metade quem resiste · *a cada 2 rodadas* | livro RHW |
| **Árvore Desperta** *(Awakened Tree)* | 2 | 13 | 59 | Pancada +6 2d8+4 | — | minion, âncora · livro XMM |
| **Íncubo** *(Incubus)* | 4 | 15 | 66 | Toque Inquieto +7 3d6+5 ×2 | **Pesadelo** · 4d8 · save SAB CD 15 · atordoa 1 · *rec. 6+, sai na rodada 1* | minion, âncora · livro XMM |

## Tier 3 — CR 5 a 8

167 criaturas.

| Criatura | CR | CA | HP | Golpes por rodada | Habilidade | Notas |
|---|---|---|---|---|---|---|
| **Abominação Yuan-ti** *(Yuan-ti Abomination)* | 7 | 15 | 127 | Mordida +7 2d6+4+3d6 ×2 | **Jato de Veneno** · 6d6 · save CON CD 14 · em 3 · deixa envenenado, perdicao · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Agente da Marca da Sombra** *(Shadow-Marked Agent)* | 7 | 17 | 132 | Faca Sombria +8 2d4+5+4d6 ×2 | — | livro EFA |
| **Agente Phaerimm** *(Phaerimm Agent)* | 8 | 15 | 123 | Ferrão do Pavor +7 1d6+4+2d12 ×3 | — | livro FRAiF |
| **Aku'mai** | 8 | 14 | 149 | Mordida +7 1d10+4 ×3 | **Bile Cáustica** · 2d8+1d8 · save DES CD 16 · em 3 · *rec. 5+, sai na rodada 1* | livro WoW |
| **Aparição** *(Wraith)* | 5 | 13 | 67 | Drenar Vida +6 4d8+3 + deterioracao (save CON CD 18) | — | âncora, boss · livro XMM |
| **Arquissacerdote Kuo-toa** *(Kuo-toa Archpriest)* | 6 | 13 | 105 | Cetro Estranho +6 5d6+3 ×3 | — | âncora, boss · livro XMM |
| **Assassino** *(Assassin)* | 8 | 16 | 97 | Espada Curta +7 1d6+4+5d6 + envenenado (save CON CD 19) ×3 | — | âncora, boss · livro XMM |
| **Azer Piromante** *(Azer Pyromancer)* | 6 | 18 | 97 | Explosão de Chamas +7 2d10+4 ×2 | — | âncora, boss · livro XMM |
| **Bandido Enganador** *(Bandit Deceiver)* | 7 | 16 | 130 | Adaga +6 2d4+3+3d6 ×3 | **Clarão Ofuscante** · 3d6+3 · save CON CD 14 · em 3 · deixa perdicao · metade quem resiste · *rec. 4+, sai na rodada 1* | âncora, boss · livro XMM |
| **Barlgura** | 5 | 15 | 85 | Mordida Atormentadora +7 2d6+4+2d12 · Debater-se +7 1d10+4 ×2 | — | âncora, boss · livro XMM |
| **Baron Silverlaine** | 5 | 12 | 54 | Pancada de Objeto +5 2d4+2 | **Empurrão Telecinético** · 2d6+2 · save FOR CD 13 · *a cada 2 rodadas* | livro WoW |
| **Barão Sahuagin** *(Sahuagin Baron)* | 5 | 16 | 76 | Tridente +7 2d8+4 ×3 | — | âncora, boss · livro XMM |
| **Bico-de-Machado Gigante** *(Giant Axe Beak)* | 5 | 15 | 84 | Bico Afiado +8 2d12+5 · Talões +8 2d8+5 | — | âncora, boss · livro XMM |
| **Bruxa da Noite** *(Night Hag)* | 5 | 17 | 112 | Garra +7 2d8+4 ×2 | — | âncora, boss · livro XMM |
| **Bulette** | 5 | 17 | 94 | Mordida +7 2d12+4 ×2 | **Salto Mortal** · 3d12 · save DES CD 15 · em 3 · metade quem resiste · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Cambion** | 5 | 19 | 105 | Garra +7 1d8+4+2d6 ×2 | — | âncora, boss · livro XMM |
| **Canisvil** *(Felhound)* | 5 | 15 | 84 | Mordida +6 3d6+3 · Tentáculos Agarradores +6 2d8+3 | **Beber Magia** · 3d6 · save CON CD 13 · *a cada 2 rodadas* | livro WoW |
| **Capitão Pirata** *(Pirate Captain)* | 6 | 17 | 84 | Rapieira +7 2d8+4 ×3 | **Charme do Capitão** · save SAB CD 14 · atordoa 1 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Captain Greenskin** | 5 | 16 | 66 | Arpão Envenenado +6 1d8+3+2d6 ×3 | — | livro WoW |
| **Cavaleiro Githyanki** *(Githyanki Knight)* | 8 | 18 | 117 | Espada de Prata +6 2d6+3+4d6 ×3 | — | âncora, boss · livro XMM |
| **Caçador Tharashk** *(Tharashk Hunter)* | 6 | 16 | 97 | Espada Curta +7 2d6+4 ×3 | — | livro EFA |
| **CEO Viktra Mordenheim** | 7 | 15 | 123 | Bastão Elétrico +6 2d8+3 ×2 | **Seringa** · 4d4+2d10+3d6 · save CON CD 16 · deixa envenenado · *a cada 2 rodadas* | livro PL |
| **Chasme** | 6 | 15 | 78 | Probóscide +5 4d6+2+6d6 + deterioracao (save CON CD 17) | **Zumbido** · save CON CD 12 · em 3 · atordoa 2 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Cocatriz Regente** *(Cockatrice Regent)* | 8 | 15 | 136 | Mordida Petrificante +7 2d8+4 + efeito (save CON CD 14) · Talões +7 4d6+4 ×2 | — | âncora, boss · livro XMM |
| **Colosso Necrótico de Fungo Violeta** *(Violet Fungus Necrohulk)* | 7 | 17 | 123 | Pancada Putrefata +7 1d10+4+2d6 ×2 | **Bomba de Esporos** · 8d6 · save CON CD 15 · em 3 · deixa envenenado · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Colosso Nimblewright** *(Nimblewright Hulk)* | 7 | 18 | 104 | Pancada Paralisante +7 2d10+4 ×4 | — | livro FRAiF |
| **Colosso Umbral** *(Umber Hulk)* | 5 | 18 | 93 | Dilacerar +8 2d6+5 ×3 | — | âncora, boss · livro XMM |
| **Comandante Berserker** *(Berserker Commander)* | 8 | 16 | 136 | Machado Grande +7 1d12+4+3d6 ×3 | — | âncora, boss · livro XMM |
| **Commander Springvale** | 5 | 18 | 66 | Golpe Maléfico +6 2d6+3 ×2 | **Escudo do Pérfido** · 4d10 · save DES CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Coágulo de Zumbis** *(Zombie Clot)* | 6 | 12 | 104 | Pancada +8 3d6+5 ×2 | **Sepultura de Carne** · 3d10+3d6 · save FOR CD 16 · atordoa 1 · *rec. 5+, sai na rodada 1* | livro RHW |
| **Cria de Vampiro** *(Vampire Spawn)* | 5 | 16 | 90 | Garra +6 2d4+3 ×2 | **Mordida** · 1d4+3+3d6 · save CON CD 14 · deixa deterioracao · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Criação** *(Created)* | 5 | 9 | 127 | Pancada +7 2d8+4+1d8 ×2 | **Defeito** · 3d8+3d8 · save CON CD 15 · em 3 · deixa envenenado · metade quem resiste · *rec. 6+, sai na rodada 1* | livro PL |
| **Crocodilo Gigante** *(Giant Crocodile)* | 5 | 14 | 85 | Mordida +8 3d10+5 + efeito (save CON CD 20) · Cauda +8 3d8+5 | — | âncora, boss · livro XMM |
| **Cultista Aberrante** *(Aberrant Cultist)* | 8 | 14 | 137 | Açoite de Tentáculo +7 1d6+4+4d6 + efeito (save CON CD 19) ×2 | **Podridão Mental** · 6d8 · save SAB CD 15 · deixa envenenado · metade quem resiste · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Cultista da Morte** *(Death Cultist)* | 8 | 17 | 127 | Foice do Pavor +7 1d10+4+2d10 ×3 | **Lamento Espiritual** · 4d6 · save SAB CD 14 · em 3 · deixa medo · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Cultista de Bhaal** *(Cultist of Bhaal)* | 7 | 16 | 144 | Lâmina Amaldiçoada +7 3d6+4 ×3 | — | livro FRAiF |
| **Cultista Demoníaco** *(Fiend Cultist)* | 8 | 16 | 127 | Machado do Pacto +7 1d12+4+3d8 ×3 | — | âncora, boss · livro XMM |
| **Cultista Elemental** *(Elemental Cultist)* | 8 | 16 | 135 | Mangual Elemental +7 6d6+4 ×3 | — | âncora, boss · livro XMM |
| **Dardew** | 5 | 19 | 105 | Garra Flamejante +7 1d8+4+2d6 ×2 | **Acorde Poderoso** · 3d6+3 · save CON CD 14 · *a cada 2 rodadas* | livro WttHC |
| **Demodragão** *(Demodragon)* | 5 | 16 | 102 | Mordida +7 2d6+4+1d8 ×2 | **Sopro Ácido** · 4d10 · save DES CD 13 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | regenera 10/rodada · livro WttHC |
| **Devorador de Mentes** *(Mind Flayer)* | 7 | 15 | 99 | Tentáculos +7 4d8+4 + efeito (save CON CD 19) | **Rajada Mental** · 6d8+4 · save INT CD 15 · em 3 · atordoa 1 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Devorador de Mentes Vampiro** *(Vampire Mind Flayer)* | 5 | 15 | 85 | Garra +7 1d8+4+3d6 ×3 · Tentáculos +7 2d6+4 | **Explosão Mental** · save INT CD 15 · em 3 · atordoa 2 · *rec. 5+, sai na rodada 1* | livro RHW |
| **Diabo Acorrentado** *(Chain Devil)* | 8 | 15 | 85 | Corrente +7 2d6+4 + efeito (save CON CD 19) ×2 | **Conjurar Corrente Infernal** · 2d4+4 · save DES CD 15 · atordoa 1 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Diabo Farpado** *(Barbed Devil)* | 5 | 15 | 110 | Garras +6 2d6+3 · Cauda +6 2d10+3 · Arremessar Chama +5 5d6 ×2 | — | âncora, boss · livro XMM |
| **Dragonete da Revoada Azul** *(Blue Dragonflight Whelp)* | 7 | 16 | 120 | Dilacerar +7 4d6+4 ×3 | **Sopro Congela-Magia** · 9d6 · save CON CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragonete da Revoada Verde** *(Green Dragonflight Whelp)* | 6 | 16 | 127 | Dilacerar +7 3d6+4 ×3 | **Sopro de Gás Esmeralda** · 4d6+4d6 · save CON CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragonete da Revoada Vermelha** *(Red Dragonflight Whelp)* | 8 | 16 | 135 | Dilacerar +7 5d6+4 ×3 | **Sopro de Fogo Arrasador** · 12d6 · save DES CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragão Branco Jovem** *(Young White Dragon)* | 6 | 17 | 123 | Dilacerar +7 2d4+4+1d4 ×3 | **Sopro Gélido** · 9d8 · save CON CD 15 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Dragão de Bronze Jovem** *(Young Bronze Dragon)* | 8 | 17 | 142 | Dilacerar +8 2d10+5 ×3 | **Sopro de Relâmpago** · 9d10 · save DES CD 15 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Dragão de Cobre Jovem** *(Young Copper Dragon)* | 7 | 17 | 119 | Dilacerar +7 2d10+4 ×3 | **Sopro Ácido** · 9d8 · save DES CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Dragão de Latão Jovem** *(Young Brass Dragon)* | 6 | 17 | 110 | Dilacerar +7 2d10+4 ×3 | **Sopro de Fogo** · 11d6 · save DES CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Dragão Espiritual Jovem** *(Young Spirit Dragon)* | 8 | 17 | 152 | Dilacerar +7 3d6+4+2d6 ×3 | **Sopro Ruinoso** · 8d8 · save CON CD 15 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Dragão Negro Jovem** *(Young Black Dragon)* | 7 | 18 | 127 | Dilacerar +7 2d4+4+1d6 ×3 | **Sopro Ácido** · 14d6 · save DES CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Dragão Profundo Jovem** *(Young Deep Dragon)* | 5 | 16 | 93 | Dilacerar +7 2d6+4+1d6 ×3 | **Sopro de Pesadelo** · 4d10 · save SAB CD 14 · em 3 · deixa medo · metade quem resiste · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Dragão Verde Jovem** *(Young Green Dragon)* | 8 | 18 | 136 | Dilacerar +7 2d6+4+2d6 ×3 | **Sopro Venenoso** · 12d6 · save CON CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Drider** | 6 | 19 | 123 | Pata Dianteira +7 2d8+4 ×3 | — | âncora, boss · livro XMM |
| **Edwin VanCleef** | 5 | 16 | 93 | Cimitarra +7 1d6+4 ×3 | — | livro WoW |
| **Elemental da Terra** *(Earth Elemental)* | 5 | 17 | 147 | Pancada +8 2d8+5 ×2 | — | âncora, boss · livro XMM |
| **Elemental da Água** *(Water Elemental)* | 5 | 14 | 114 | Pancada +7 2d8+4 ×2 | **Engolir** · 4d8+4+2d8 · save FOR CD 15 · em 3 · atordoa 1 · metade quem resiste · *rec. 4+, sai na rodada 1* | âncora, boss · livro XMM |
| **Elemental do Ar** *(Air Elemental)* | 5 | 15 | 90 | Pancada Trovejante +8 2d8+5 ×2 | **Redemoinho** · 4d10+2 · save FOR CD 13 · metade quem resiste · *rec. 4+, sai na rodada 1* | âncora, boss · livro XMM |
| **Elemental do Fogo** *(Fire Elemental)* | 5 | 13 | 93 | Queimadura +6 2d6+3 ×2 | — | âncora, boss · livro XMM |
| **Encarnação da Transitoriedade** *(Incarnation of Transience)* | 7 | 16 | 142 | Mordida +8 2d8+5 ×3 | **Debandada Espectral** · 4d8 · save DES CD 16 · metade quem resiste · *a cada 2 rodadas* | livro LFL |
| **Esfinge dos Segredos** *(Sphinx of Secrets)* | 8 | 16 | 136 | Garra +7 2d8+4+2d6 ×3 | **Maldição do Enigma** · 6d6 · save INT CD 15 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Espreitador Invisível** *(Invisible Stalker)* | 6 | 14 | 97 | Rajada Cortante +7 2d6+4 ×3 | **Vórtice** · 1d8+3+2d6 · save CON CD 14 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Espreitador Manto** *(Cloaker)* | 8 | 14 | 91 | Prender-se +6 3d6+3 + perdicao (save CAR CD 18) · Cauda +6 1d10+3 ×2 | **Gemido** · save SAB CD 13 · em 3 · deixa medo · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Ez d'Avenir** | 8 | 14 | 120 | Lâmina do Caçador +7 1d8+4+2d10 ×3 | — | livro RHW |
| **Fomoriano** *(Fomorian)* | 8 | 14 | 172 | Clava de Pedra +9 4d8+6 ×2 | **Maldição Deformante** · 6d6 · save SAB CD 16 · deixa exaustao · metade quem resiste · *rec. 4+, sai na rodada 1* | âncora, boss · livro XMM |
| **Furbolg Ursa** | 5 | 13 | 110 | Azagaia +7 2d6+4 ×3 | **Pisão Trovejante** · 2d6 · save CON CD 14 · *a cada 2 rodadas* | livro WoW |
| **Galeb Duhr** | 6 | 16 | 123 | Pancada de Avalanche +8 2d6+5 | — | âncora, boss · livro XMM |
| **Gelihast** | 5 | 15 | 78 | Cimitarra +7 1d6+4 ×4 | **Rede Grudenta** · save DES CD 15 · atordoa 1 · *a cada 2 rodadas* | livro WoW |
| **Gerta von Aubrecker** | 5 | 14 | 84 | Criopistola +6 3d8+3 ×3 | **Criocanhão** · 8d8 · save CON CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro PL |
| **Ghamoo-Ra** | 7 | 17 | 126 | Garra +7 1d8+4 ×2 · Mordida +7 2d10+4 | **Giro da Carapaça** · 6d6 · save DES CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Gigante da Colina** *(Hill Giant)* | 5 | 13 | 105 | Clava de Árvore +8 3d8+5 ×2 | — | âncora, boss · livro XMM |
| **Gigante da Pedra** *(Stone Giant)* | 7 | 17 | 126 | Clava de Pedra +9 3d10+6 ×2 | — | âncora, boss · livro XMM |
| **Gigante de Lorwyn** *(Lorwyn Giant)* | 6 | 13 | 115 | Espada de Pedra +8 3d10+5 ×2 | — | livro LFL |
| **Gigante de Shadowmoor** *(Shadowmoor Giant)* | 8 | 14 | 172 | Clava de Árvore +9 2d10+6 ×3 | **Cataclismo de Magia Selvagem** · 8d6 · save DES CD 15 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro LFL |
| **Gigante do Gelo** *(Frost Giant)* | 8 | 15 | 149 | Machado de Gelo +9 2d12+6+2d8 ×2 | — | âncora, boss · livro XMM |
| **Gladiador** *(Gladiator)* | 5 | 16 | 112 | Lança +7 2d6+4 ×3 | **Golpe de Escudo** · 2d4+4 · save FOR CD 15 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Gnoll Demoníaco** *(Gnoll Demoniac)* | 8 | 16 | 135 | Golpe Abissal +6 5d6+3 ×2 | **Fome de Yeenoghu** · 8d6 · save DES CD 14 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Golem de Carne** *(Flesh Golem)* | 5 | 9 | 127 | Pancada +7 2d8+4+1d8 ×2 | — | âncora, boss · livro XMM |
| **Grick Ancião** *(Grick Ancient)* | 7 | 18 | 135 | Bico +7 4d8+4 · Pancada +7 1d6+4 · Tentáculos +7 2d10+4 | — | âncora, boss · livro XMM |
| **Guardião Centauro** *(Centaur Warden)* | 7 | 16 | 105 | Cajado da Floresta +7 2d8+4+4d6 ×2 | **Trilha Enredante** · 2d6+4 · save FOR CD 15 · atordoa 1 · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Guardião Kundarak** *(Kundarak Warden)* | 5 | 14 | 82 | Chicote Arcano +6 3d6+3 ×2 | **Glifo Algemador** · save FOR CD 14 · atordoa 1 · *rec. 6+, sai na rodada 1* | livro EFA |
| **Guardião Protetor** *(Shield Guardian)* | 7 | 17 | 142 | Punho +7 2d6+4+2d6 ×2 | — | regenera 10/rodada · âncora, boss · livro XMM |
| **Guerreiro de Elite Drow de Lolth** *(Drow Elite Warrior of Lolth)* | 5 | 18 | 71 | Espada Curta +7 2d6+4+3d6 ×2 | — | livro FRAiF |
| **Górgona** *(Gorgon)* | 5 | 19 | 114 | Chifrada +8 2d12+5 | **Sopro Petrificante** · save CON CD 15 · em 3 · atordoa 2 · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Hezrou** | 8 | 18 | 157 | Dilacerar +7 1d4+4+2d8 ×3 | — | âncora, boss · livro XMM |
| **Hidra** *(Hydra)* | 8 | 15 | 184 | Mordida +8 1d10+5 ×5 | — | âncora, boss · livro XMM |
| **Homem-Serpe** *(Werewyvern)* | 8 | 16 | 152 | Azagaia +7 4d6+4 ×3 | — | livro FRAiF |
| **Homem-Urso** *(Werebear)* | 5 | 15 | 135 | Machadinha +7 3d6+4 ×2 | — | âncora, boss · livro XMM |
| **Horror Indizível** *(Unspeakable Horror)* | 8 | 13 | 126 | Ataque Fantasmagórico +8 4d6 ×3 | — | regenera 10/rodada · livro RHW |
| **Horror Pustulento** *(Pustulating Horror)* | 7 | 9 | 152 | Pancada +7 2d8+4 ×2 | **Cuspir Praga** · 3d6 · save DES CD 15 · deixa envenenado · *a cada 2 rodadas* | livro ICC |
| **Infiltrador do Sonho Sombrio** *(Dreaming Dark Infiltrator)* | 7 | 15 | 104 | Lâmina Mental +7 3d6+4 ×3 | **Maldição Mental** · 4d6 · save SAB CD 15 · metade quem resiste · *a cada 2 rodadas* | livro EFA |
| **Inquisidor da Espada** *(Inquisitor of the Sword)* | 8 | 16 | 120 | Espada Longa Prateada +7 2d8+4+1d8 ×3 | — | livro RHW |
| **Inquisidor do Fogo Mental** *(Inquisitor of the Mind Fire)* | 8 | 16 | 104 | Espada Longa Prateada +8 2d8+5+1d8 + medo (save SAB CD 20) ×3 | **Comando do Inquisidor** · save SAB CD 16 · em 3 · atordoa 1 · *rec. 5+, sai na rodada 1* | livro RHW |
| **Inquisidor do Tomo** *(Inquisitor of the Tome)* | 8 | 14 | 88 | Lâmina de Energia +7 4d8+4 ×3 | **Implodir** · 6d8 · save DES CD 15 · em 3 · metade quem resiste · *rec. 4+, sai na rodada 1* | livro RHW |
| **Ivan Dilisnya** | 5 | 12 | 90 | Pata Dianteira +7 2d6+4 ×2 | **Engenhoca Mortal** · 3d8 · save DES CD 15 · *a cada 2 rodadas* | livro RHW |
| **Ivana Boritsi** | 5 | 17 | 104 | Toque Tóxico +7 1d8+4 ×2 | **Perfume Sufocante** · 3d8 · save CON CD 15 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro RHW |
| **Karas Chembryl** | 8 | 17 | 104 | Adaga do Pavor +8 2d4+5+1d8 ×2 | — | livro FRAiF |
| **Lady Sarevess** | 8 | 16 | 135 | Rajada de Relâmpago +7 4d6 ×3 | — | livro WoW |
| **Laçador** *(Roper)* | 5 | 20 | 93 | Mordida +7 3d8+4 ×2 | — | âncora, boss · livro XMM |
| **Lord Godfrey** | 6 | 16 | 104 | Pistola com Lâmina +6 2d10+3 + medo (save SAB CD 18) ×2 | **Rajada de Pistola** · 8d6 · save DES CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Lord Walden** | 6 | 16 | 97 | Lasca de Gelo +7 2d10 ×2 | **Frascos Alquímicos** · 2d6+1d6 · save CON CD 15 · em 3 · deixa envenenado · metade quem resiste · *a cada 2 rodadas* | livro WoW |
| **Lula Gigante** *(Giant Squid)* | 6 | 12 | 120 | Mordida +9 4d10+6 · Tentáculo +9 3d8+6 | — | âncora, boss · livro XMM |
| **Lívido Invocador de Tumbas** *(Ghast Gravecaller)* | 6 | 16 | 97 | Necrose Horrível +7 2d10+4 + medo (save SAB CD 19) ×2 | — | âncora, boss · livro XMM |
| **Macaco Gigante** *(Giant Ape)* | 7 | 12 | 168 | Punho +9 3d10+6 ×2 | **Arremesso de Pedregulho** · 7d6 · save DES CD 17 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | âncora, boss · livro XMM |
| **Maestro** *(Performer Maestro)* | 6 | 18 | 110 | Rapieira +7 1d8+4+2d6 ×3 | **Canção Sedutora** · 3d10+4 · save SAB CD 15 · em 3 · atordoa 1 · metade quem resiste · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Magen Terrano** *(Terran Magen)* | 8 | 21 | 121 | Punho-Martelo +6 3d8+3+3d8 ×2 | — | livro NF |
| **Magen Virvos** *(Virvos Magen)* | 6 | 21 | 110 | Rajada Psíquica +6 6d6 ×2 | — | livro NF |
| **Mago** *(Mage)* | 6 | 15 | 81 | Rajada Arcana +6 3d8+3 ×3 | — | âncora, boss · livro XMM |
| **Mago Drow de Lolth** *(Drow Mage of Lolth)* | 7 | 15 | 81 | Rajada Abissal +6 4d8+3 ×3 | — | livro FRAiF |
| **Mamute** *(Mammoth)* | 6 | 13 | 126 | Chifrada +10 2d10+7 ×2 | **Atropelar** · 4d10+7 · save DES CD 18 · metade quem resiste · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Marechal Sentinela** *(Sentinel Marshal)* | 6 | 16 | 110 | Espada Longa +7 2d8+4 ×3 | — | livro EFA |
| **Medusa** | 6 | 15 | 127 | Garra +6 2d6+3 ×2 · Cabelo de Serpentes +6 1d4+3+4d6 · Raio de Veneno +5 2d8+2 ×3 | **Olhar Petrificante** · save CON CD 13 · em 3 · atordoa 2 · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Meio-Dragão** *(Half-Dragon)* | 5 | 18 | 105 | Garra +7 1d4+4 ×2 | **Sopro de Dragão** · 8d6 · save DES CD 14 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Merrow Arengador** *(Merrow Haranguer)* | 5 | 14 | 90 | Cetro de Coral +7 2d10+4 ×3 | **Invectiva** · 4d6 · save SAB CD 15 · em 3 · metade quem resiste · *a cada 2 rodadas* | livro LFL |
| **Mezzoloth** | 5 | 18 | 75 | Garras +7 2d4+4 + efeito (save CON CD 19) ×2 | — | âncora, boss · livro XMM |
| **Monte Cambaleante** *(Shambling Mound)* | 5 | 15 | 110 | Gavinha Eletrizada +7 1d6+4+2d4 ×3 | **Engolfar** · 3d6 · save FOR CD 15 · deixa perdicao · atordoa 1 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Mother Lorinda** | 8 | 18 | 105 | Marca da Mãe +7 1d8+4+1d10 ×2 | **Semblante da Mãe** · save SAB CD 14 · deixa medo · *rec. 6+, sai na rodada 1* | livro RHW |
| **Naga Bruxa do Mar** *(Naga Sea Witch)* | 7 | 14 | 136 | Rajada de Relâmpago +7 5d6 ×3 | — | livro WoW |
| **Naga Espiritual** *(Spirit Naga)* | 8 | 17 | 135 | Mordida +7 1d6+4+4d6 ×3 | — | âncora, boss · livro XMM |
| **Naga Mirmidão** *(Naga Myrmidon)* | 5 | 18 | 112 | Lâmina do Oceano +7 2d8+4 ×3 · Tridente +7 2d8+4 ×2 | — | livro WoW |
| **Necricor** *(Necrichor)* | 7 | 14 | 85 | Rajada Necrótica +6 2d8+3+2d10 + envenenado (save CON CD 18) ×2 | **Marionete de Sangue** · save CON CD 15 · atordoa 1 · *rec. 6+, sai na rodada 1* | livro RHW |
| **Nightgaunt** | 8 | 16 | 136 | Garra +8 2d8+5+3d6 ×2 | **Cócegas** · save SAB CD 16 · atordoa 1 · *a cada 2 rodadas* | livro RHW |
| **Oni** | 7 | 17 | 119 | Garra +7 1d12+4+2d8 ×2 | — | regenera 10/rodada · âncora, boss · livro XMM |
| **Orador da Forca** *(Gallows Speaker)* | 6 | 13 | 75 | Lâminas Giratórias +6 3d6+3+3d4 ×2 | **Vento Uivante** · 4d8 · save CON CD 15 · em 3 · deixa medo · metade quem resiste · *rec. 5+, sai na rodada 1* | livro RHW |
| **Otyugh** | 5 | 14 | 104 | Mordida +6 2d8+3 + envenenado, deterioracao (save CON CD 15) · Tentáculo +6 2d8+3 ×2 | **Pancada de Tentáculo** · 3d8+3 · save CON CD 14 · em 3 · atordoa 1 · metade quem resiste · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Pixie Portadora de Maravilhas** *(Pixie Wonderbringer)* | 5 | 15 | 60 | Pó de Fada +7 2d10+4 + envenenado (save CON CD 19) ×2 | — | âncora, boss · livro XMM |
| **Planta Toma-Corpos** *(Bodytaker Plant)* | 7 | 16 | 138 | Vinha +7 3d8+4 ×3 | **Vagem Aprisionadora** · save FOR CD 15 · deixa perdicao · atordoa 1 · *a cada 2 rodadas* | livro RHW |
| **Praga de Árvore** *(Tree Blight)* | 7 | 15 | 115 | Galho +9 3d6+6 ×2 | **Raiz Agarradora** · 2d6+6 · save FOR CD 17 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Psiônico Thri-kreen** *(Thri-kreen Psion)* | 8 | 16 | 149 | Lança Psiônica +7 4d6+4 ×3 | — | âncora, boss · livro XMM |
| **Pároco** *(Curate)* | 6 | 12 | 97 | Radiância Celestial +7 4d8 ×3 | — | livro HotB |
| **Quimera** *(Chimera)* | 6 | 14 | 114 | Investida +7 1d12+4 · Mordida +7 2d6+4 · Garra +7 1d6+4 | **Sopro de Fogo** · 7d8 · save DES CD 15 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Redemoinho Místico** *(Eldritch Eddy)* | 6 | 11 | 144 | Golpe Abrasador +6 3d6+3 ×2 | — | livro NF |
| **Remorhaz Jovem** *(Young Remorhaz)* | 5 | 14 | 93 | Mordida +7 2d10+4+3d8 | — | âncora, boss · livro XMM |
| **Retalhador Implacável** *(Relentless Slasher)* | 8 | 15 | 91 | Faca do Retalhador +7 2d4+4+6d6 ×2 | — | livro RHW |
| **Revenante** *(Revenant)* | 5 | 13 | 127 | Pancada +7 2d6+4 ×2 | **Olhar Vingativo** · save SAB CD 15 · deixa medo · atordoa 2 · *a cada 2 rodadas* | regenera 10/rodada · âncora, boss · livro XMM |
| **Revenante do Cemitério** *(Graveyard Revenant)* | 7 | 14 | 161 | Sufocar +8 1d10+5+3d6 ×2 | **Olhar Assombroso** · save SAB CD 15 · em 3 · atordoa 2 · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Rudolph van Richten** | 5 | 13 | 105 | Bengala-Espada de Prata +5 1d6+2+2d4 + envenenado (save CON CD 17) ×3 | **Repelir o Mal** · 4d8 · save CAR CD 15 · em 3 · deixa medo · metade quem resiste · *rec. 5+, sai na rodada 1* | livro RHW |
| **Rudolph von Aubrecker** | 6 | 15 | 112 | Taser +6 4d6 + efeito (save CON CD 18) | — | livro PL |
| **Sacerdote de Osybus** *(Priest of Osybus)* | 6 | 12 | 60 | Lâmina da Alma +7 2d4+4 + efeito (save CON CD 19) ×2 | — | livro RHW |
| **Salamandra** *(Salamander)* | 5 | 15 | 90 | Lança de Chamas +7 2d8+4+2d6 ×2 | **Constrição** · 2d6+4+2d6 · save FOR CD 15 · atordoa 1 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Senhor da Guerra Hobgoblin** *(Hobgoblin Warlord)* | 6 | 20 | 112 | Azagaia +6 2d6+4 ×3 | — | âncora, boss · livro XMM |
| **Sentinela Ciclope** *(Cyclops Sentry)* | 6 | 14 | 138 | Clava de Pedra +9 3d6+6 ×2 | — | âncora, boss · livro XMM |
| **Serpe** *(Wyvern)* | 6 | 14 | 127 | Mordida +7 2d8+4 · Ferroada +7 2d6+4+7d6 + envenenado (save CON CD 19) | — | âncora, boss · livro XMM |
| **Slaad Azul** *(Blue Slaad)* | 7 | 15 | 133 | Garra Mutante +8 2d6+5+1d6 + deterioracao (save CON CD 15) ×3 | — | regenera 10/rodada · âncora, boss · livro XMM |
| **Slaad Verde** *(Green Slaad)* | 8 | 16 | 144 | Cajado do Caos +7 1d8+4 + medo (save SAB CD 19) ×3 | — | regenera 10/rodada · âncora, boss · livro XMM |
| **Slaad Vermelho** *(Red Slaad)* | 5 | 14 | 93 | Garra Injetora +6 2d6+3 ×3 | — | regenera 10/rodada · âncora, boss · livro XMM |
| **Subchefe Boromar** *(Boromar Underboss)* | 8 | 16 | 104 | Lâmina Envenenada +7 2d8+4+2d6 + envenenado (save CON CD 19) ×3 | — | livro EFA |
| **Sátiro Mestre da Folia** *(Satyr Revelmaster)* | 6 | 17 | 82 | Cabriola +7 2d8+4 + efeito (save CON CD 19) ×3 | **Melodia Feérica** · 2d6+3 · save SAB CD 14 · em 3 · deixa medo · atordoa 1 · *rec. 4+, sai na rodada 1* | âncora, boss · livro XMM |
| **Tecedor de Espinhos Javaliano** *(Quilboar Thornweaver)* | 7 | 17 | 104 | Cajado de Espinhos +7 2d8+4 ×3 | — | livro WoW |
| **Tiranossauro Rex** *(Tyrannosaurus Rex)* | 8 | 13 | 136 | Mordida +10 4d12+7 + efeito (save CON CD 22) · Cauda +10 4d8+7 | — | âncora, boss · livro XMM |
| **Tricerátopo** *(Triceratops)* | 5 | 14 | 114 | Chifrada +9 2d12+6 ×2 | — | âncora, boss · livro XMM |
| **Tritão Dobrador de Ondas** *(Merfolk Wavebender)* | 6 | 14 | 97 | Explosão Aquática +7 3d10+4 ×2 | — | âncora, boss · livro XMM |
| **Troll** | 5 | 15 | 94 | Dilacerar +7 2d6+4 ×3 | — | regenera 15/rodada · âncora, boss · livro XMM |
| **Tubarão Gigante** *(Giant Shark)* | 5 | 13 | 92 | Mordida +9 3d10+6 ×2 | — | âncora, boss · livro XMM |
| **Twilight Lord Kelris** | 7 | 16 | 120 | Rajada Mental +8 2d10+5 ×3 | — | livro WoW |
| **Unicórnio** *(Unicorn)* | 5 | 12 | 97 | Cascos +7 2d6+4 · Chifre Radiante +7 1d10+4 | — | âncora, boss · livro XMM |
| **Urso-Coruja Primevo** *(Primeval Owlbear)* | 7 | 16 | 126 | Devastar +9 2d8+6 ×2 | **Guincho** · 6d8 · save CON CD 15 · em 3 · atordoa 1 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Vampiro Nosferatu** *(Vampire Nosferatu)* | 8 | 16 | 85 | Mordida +8 1d8+5+2d10 + deterioracao (save CON CD 20) · Garra +8 1d8+5 ×2 | **Jorro de Sangue** · 6d8 · save CON CD 16 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | regenera 10/rodada · livro RHW |
| **Vampiro Portador da Noite** *(Vampire Nightbringer)* | 8 | 16 | 142 | Mordida +7 1d6+4+3d6 + deterioracao (save CON CD 19) · Golpe das Sombras +7 1d6+4+4d6 | — | âncora, boss · livro XMM |
| **Viktra Mordenheim** | 7 | 15 | 123 | Bastão Elétrico +6 2d8+3 ×2 | **Seringa** · 4d4+2d10+3d6 · save CON CD 16 · deixa envenenado · *a cada 2 rodadas* | livro RHW |
| **Vrock** | 6 | 15 | 152 | Retalhar +6 2d6+3+3d6 ×2 | **Guincho Atordoante** · 3d6 · save CON CD 15 · em 3 · atordoa 1 · *rec. 6+, sai na rodada 1* | âncora, boss · livro XMM |
| **Wilfred Godefroy** | 6 | 12 | 72 | Pancada de Objeto +6 2d6+3 ×2 | — | livro RHW |
| **Xorn** | 5 | 19 | 84 | Mordida +6 4d6+3 · Garra +6 1d10+3 ×3 | — | âncora, boss · livro XMM |
| **Zerth Githzerai** *(Githzerai Zerth)* | 6 | 17 | 84 | Golpe Psi +7 2d6+4+3d8 ×2 | — | âncora, boss · livro XMM |
| **Zumbi Beholder** *(Beholder Zombie)* | 5 | 15 | 93 | Mordida +5 4d6+2 | **Raios Oculares** · 3d8 · save SAB CD 14 · em 2 · deixa medo · *a cada 1 rodadas* | âncora, boss · livro XMM |

## Tier 4 — CR 9 a 13

108 criaturas.

| Criatura | CR | CA | HP | Golpes por rodada | Habilidade | Notas |
|---|---|---|---|---|---|---|
| **Aboleth** | 10 | 17 | 150 | Tentáculo +9 2d6+5 ×2 | **Consumir Memórias** · 3d6 · save INT CD 16 · metade quem resiste · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Abominação** *(Abomination)* | 12 | 14 | 168 | Cutelo +9 3d10+5+2d6 ×2 · Esmagar +9 3d10+5 + efeito (save CON CD 21) | **Consumir Vida** · 2d10 · save CON CD 16 · *a cada 2 rodadas* | livro WoW |
| **Adam** | 12 | 18 | 161 | Pancada +10 2d6+6+2d6 ×2 | **Esmagar** · 2d6+6+2d6 · save FOR CD 18 · atordoa 1 · *a cada 2 rodadas* | livro PL |
| **Almirante Pirata** *(Pirate Admiral)* | 12 | 20 | 182 | Cimitarra +10 3d6+6+2d6 + envenenado (save CON CD 22) ×3 | — | âncora, boss · livro XMM |
| **Alzzin the Wildshaper** | 13 | 18 | 204 | Garra Vil +12 1d8+7+2d6 ×2 | **Enervação** · 4d8 · save CON CD 19 · *a cada 2 rodadas* | livro WoW |
| **Andarilho das Sombras Umbragen** *(Umbragen Shadow Walker)* | 9 | 14 | 162 | Rajada Lúgubre +9 2d8+5 ×3 | **Capuz Sombrio** · 4d6 · save SAB CD 17 · deixa perdicao · *a cada 2 rodadas* | livro EFA |
| **Arcanaloth** | 12 | 18 | 175 | Explosão Demoníaca +9 4d12+5 ×3 | — | âncora, boss · livro XMM |
| **Arcanist Doan** | 10 | 15 | 165 | Explosão Arcana +9 3d8+5 ×3 | **Detonar** · 7d10 · save DES CD 17 · em 3 · metade quem resiste · *a cada 2 rodadas* | livro WoW |
| **Arquimago** *(Archmage)* | 12 | 17 | 170 | Rajada Arcana +9 4d10+5 ×4 | — | âncora, boss · livro XMM |
| **Arquissacerdote** *(Archpriest)* | 12 | 16 | 240 | Rajada Radiante +9 4d10+5 ×3 | **Palavra Sagrada** · 6d6 · save SAB CD 17 · em 3 · atordoa 1 · metade quem resiste · *rec. 4+, sai na rodada 1* | âncora, boss · livro XMM |
| **Artista Lendário** *(Performer Legend)* | 10 | 20 | 162 | Batuta Cravejada +9 2d4+5+3d6 ×3 | **Canção Majestosa** · 4d8+4 · save SAB CD 17 · em 3 · deixa medo · metade quem resiste · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Aspirante a Cavaleiro da Morte** *(Death Knight Aspirant)* | 11 | 20 | 178 | Lâmina do Pavor +9 2d8+5+3d6 ×3 | **Orbe de Fogo Infernal** · 6d6+6d6 · save DES CD 15 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Assassino Mental do Sonho Sombrio** *(Dreaming Dark Mindkiller)* | 11 | 19 | 180 | Sussurro de Pesadelo +9 5d8+5 + medo (save SAB CD 21) ×2 | **Medo Primordial** · 10d6 · save SAB CD 17 · em 3 · deixa medo · metade quem resiste · *rec. 6+, sai na rodada 1* | livro EFA |
| **Beemote Enferrujado** *(Rusted Behemoth)* | 9 | 18 | 157 | Pancada +10 4d6+6 ×3 | — | livro FRAiF |
| **Behir** | 11 | 17 | 168 | Mordida +10 2d12+6+2d10 | **Sopro de Relâmpago** · 12d10 · save DES CD 16 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Biha Babir** | 12 | 17 | 229 | Rajada Marinha +10 2d10+6 ×2 | — | livro FRAiF |
| **Bloodmage Thalnos** | 9 | 15 | 153 | Seta Sombria +9 3d10+5 ×3 | **Vendaval Espiritual** · 6d8 · save DES CD 17 · em 3 · atordoa 1 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Brutamontes Daask** *(Daask Bruiser)* | 9 | 17 | 150 | Socar +9 2d6+5 ×3 | **Olhar Feroz** · save SAB CD 14 · deixa medo · *a cada 2 rodadas* | livro EFA |
| **Cavaleiro Andante** *(Questing Knight)* | 12 | 18 | 202 | Espada Grande +9 2d6+5+5d8 ×3 | — | âncora, boss · livro XMM |
| **Chakuna** | 11 | 16 | 210 | Arranhão +8 2d8+4 ×3 | — | livro RHW |
| **Cho'Rush the Observer** | 9 | 11 | 133 | Cajado do Relâmpago +11 3d10 ×2 | — | livro WoW |
| **Colosso Implacável** *(Relentless Juggernaut)* | 12 | 16 | 168 | Lâmina do Carrasco +10 3d8+6 ×2 | — | regenera 10/rodada · livro RHW |
| **Comandante Guerreiro** *(Warrior Commander)* | 10 | 18 | 161 | Espada Grande +9 4d6+5 ×3 | — | âncora, boss · livro XMM |
| **Condenado** *(The Damned)* | 12 | 16 | 170 | Garra Ceifadora +9 3d10+5+2d8 ×2 | — | livro ICC |
| **Cultista de Bane** *(Cultist of Bane)* | 9 | 16 | 142 | Manopla +8 3d8+4 ×3 | — | livro FRAiF |
| **Cultista de Myrkul** *(Cultist of Myrkul)* | 11 | 16 | 204 | Rajada Necrótica +9 5d10 ×3 | — | livro FRAiF |
| **Dao** | 11 | 18 | 200 | Malho de Terra +10 4d6+6 ×3 | — | âncora, boss · livro XMM |
| **Demônio da Cripta Nerubiano** *(Nerubian Crypt Fiend)* | 13 | 17 | 187 | Garra +12 4d10+7+2d6 ×3 | **Teia Necrótica** · 2d10+2d10 · save DES CD 20 · atordoa 1 · *a cada 2 rodadas* | livro WoW |
| **Deva** | 10 | 17 | 229 | Maça Sagrada +8 1d6+4+4d8 ×2 | — | âncora, boss · livro XMM |
| **Devorador de Mentes Arcanista** *(Mind Flayer Arcanist)* | 11 | 16 | 143 | Tentáculos Arcanos +9 4d10+5 ×3 | **Explosão Mental** · 8d8+5 · save INT CD 17 · em 3 · atordoa 1 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Diabo Chifrudo** *(Horned Devil)* | 11 | 18 | 199 | Forcado Abrasador +10 2d8+6+2d8 ×3 | **Cauda Infernal** · 1d8+6 · save DES CD 17 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Diabo Orador** *(Speaker Devil)* | 12 | 17 | 189 | Alabarda Trovejante +9 2d10+5+4d6 ×2 | **Palavra de Desfazer** · 4d10 · save CON CD 18 · em 3 · metade quem resiste · *a cada 2 rodadas* | livro ABH |
| **Diabo Ósseo** *(Bone Devil)* | 9 | 16 | 161 | Garra +8 2d8+4 ×2 · Ferrão Infernal +8 2d10+4+4d8 + envenenado (save CON CD 20) | — | âncora, boss · livro XMM |
| **Djinni** | 11 | 17 | 218 | Lâmina da Tempestade +9 2d6+5+2d6 ×3 | **Criar Redemoinho** · 6d6 · save FOR CD 17 · atordoa 2 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Draco da Revoada Azul** *(Blue Dragonflight Drake)* | 13 | 19 | 187 | Dilacerar +13 7d6+8 ×3 | **Sopro Congela-Magia** · 17d6 · save CON CD 20 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Draco da Revoada Verde** *(Green Dragonflight Drake)* | 12 | 19 | 225 | Dilacerar +12 5d6+8 ×3 | **Sopro de Gás Esmeralda** · 7d6+7d6 · save CON CD 19 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragonete da Revoada Bronze** *(Bronze Dragonflight Whelp)* | 10 | 17 | 172 | Dilacerar +8 6d6+4 ×3 | **Sopro de Areia Escaldante** · 7d6+7d6 · save DES CD 15 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragonete da Revoada Negra** *(Black Dragonflight Whelp)* | 9 | 16 | 165 | Dilacerar +8 4d6+4 ×3 | **Sopro de Magma** · 6d8+6d8 · save DES CD 15 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragão Azul Jovem** *(Young Blue Dragon)* | 9 | 18 | 152 | Dilacerar +9 2d6+5+1d10 ×3 | **Sopro de Relâmpago** · 10d10 · save DES CD 16 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Dragão Branco Adulto** *(Adult White Dragon)* | 13 | 18 | 200 | Dilacerar +11 2d6+6+1d8 ×3 | **Sopro Gélido** · 12d8 · save CON CD 19 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão das Sombras** *(Shadow Dragon)* | 13 | 16 | 189 | Dilacerar +10 2d6+5+1d6 ×3 | **Sopro Sombrio** · 10d6 · save DES CD 17 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão de Latão Adulto** *(Adult Brass Dragon)* | 13 | 18 | 172 | Dilacerar +11 2d10+6+1d8 ×3 | **Sopro de Fogo** · 10d8 · save DES CD 18 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão de Ouro Jovem** *(Young Gold Dragon)* | 10 | 18 | 178 | Dilacerar +10 2d10+6 ×3 | **Sopro de Fogo** · 10d10 · save DES CD 17 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Dragão de Prata Jovem** *(Young Silver Dragon)* | 9 | 18 | 168 | Dilacerar +10 2d8+6 ×3 | **Sopro Gélido** · 11d8 · save CON CD 17 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Dragão Profundo Adulto** *(Adult Deep Dragon)* | 11 | 17 | 161 | Dilacerar +9 2d8+5+1d10 ×3 | **Sopro de Pesadelo** · 7d10 · save SAB CD 15 · em 3 · deixa medo · metade quem resiste · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Dragão Vermelho Jovem** *(Young Red Dragon)* | 10 | 18 | 178 | Dilacerar +10 2d6+6+1d6 ×3 | **Sopro de Fogo** · 16d6 · save DES CD 17 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Dullahan** | 10 | 15 | 127 | Lâmina Decapitadora +8 1d10+4+2d10 ×2 | **Lamento sem Cabeça** · 2d12 · save CON CD 15 · em 3 · deixa medo · metade quem resiste · *a cada 2 rodadas* | livro RHW |
| **Ebonbane** | 13 | 17 | 130 | Corte de Chama Sombria +9 1d10+4+3d6 ×3 | **Portador Digno** · 8d8 · save CAR CD 17 · *a cada 2 rodadas* | livro RHW |
| **Efreeti** | 11 | 17 | 212 | Lâmina Incandescente +10 2d6+6+2d12 ×3 | — | âncora, boss · livro XMM |
| **Encarnação da Vivacidade** *(Incarnation of Vibrance)* | 10 | 14 | 230 | Vinha +9 3d8+5 ×2 | **Explosão Radiante** · 2d8+5 · save CON CD 17 · em 3 · metade quem resiste · *a cada 2 rodadas* | livro LFL |
| **Ente** *(Treant)* | 9 | 16 | 138 | Pancada +10 3d6+6 ×2 | — | âncora, boss · livro XMM |
| **Erínia** *(Erinyes)* | 12 | 18 | 178 | Espada Definhante +8 2d8+4+2d10 ×3 | **Corda Enredante** · 4d6 · save FOR CD 16 · atordoa 1 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Esfinge do Saber** *(Sphinx of Lore)* | 11 | 17 | 170 | Garra +8 3d6+4 ×3 | **Rugido Dilacerador de Mentes** · 10d6 · save SAB CD 16 · em 3 · atordoa 1 · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Esporo de Moander** *(Spore of Moander)* | 12 | 19 | 230 | Gavinha +10 1d10+6+3d6 ×4 | **Consumir** · 5d6 · save FOR CD 18 · deixa perdicao · atordoa 1 · *a cada 2 rodadas* | livro FRAiF |
| **Fera de Malar** *(Beast of Malar)* | 11 | 17 | 168 | Mordida +9 4d8+5 ×3 | — | regenera 20/rodada · livro FRAiF |
| **Gigante da Tempestade** *(Storm Giant)* | 13 | 16 | 230 | Espada da Tempestade +14 4d6+9+3d8 ×2 | **Tempestade de Raios** · 10d10 · save DES CD 18 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Gigante das Nuvens** *(Cloud Giant)* | 9 | 14 | 200 | Maça Trovejante +12 3d8+8+2d6 ×2 | — | âncora, boss · livro XMM |
| **Gigante do Fogo** *(Fire Giant)* | 9 | 18 | 162 | Espada Flamejante +11 4d6+7+3d6 ×2 | — | âncora, boss · livro XMM |
| **Glabrezu** | 9 | 17 | 189 | Pinça +9 2d10+5 ×2 | **Socar** · 3d6+5 · save DES CD 17 · metade quem resiste · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Golem de Argila** *(Clay Golem)* | 9 | 14 | 123 | Pancada +9 1d10+5+1d12 + deterioracao (save CON CD 21) ×5 | — | âncora, boss · livro XMM |
| **Golem de Pedra** *(Stone Golem)* | 10 | 18 | 220 | Pancada +10 2d8+6+2d8 ×2 | — | âncora, boss · livro XMM |
| **Guarda Apocalíptico** *(Doomguard)* | 11 | 16 | 180 | Garra Vil +9 4d6+5+3d6 ×2 · Chifrada +9 6d6+5 | **Pisada de Guerra** · 9d8 · save FOR CD 17 · em 3 · metade quem resiste · *a cada 2 rodadas* | livro WoW |
| **Guerreiro Nerubiano** *(Nerubian Warrior)* | 11 | 17 | 199 | Mordida +11 3d10+7+2d10 · Garra +11 3d10+7 ×2 | **Fio de Teia** · 2d10+2d8 · save DES CD 19 · atordoa 1 · *a cada 2 rodadas* | livro WoW |
| **Gug** | 12 | 16 | 250 | Garra +10 3d10+6 ×2 | **Mastigar** · 3d6 · save DES CD 18 · atordoa 1 · *a cada 2 rodadas* | matilha · livro RHW |
| **Górgona de Bronze** *(Brazen Gorgon)* | 9 | 19 | 161 | Chifrada +8 2d6+4+3d6 ×2 | **Investida Fundente** · 2d8+4+3d8 · save DES CD 16 · atordoa 1 · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Hierofante do Culto** *(Cultist Hierophant)* | 10 | 16 | 144 | Lâmina do Pacto +9 2d6+5+4d8 ×3 | — | âncora, boss · livro XMM |
| **High Inquisitor Sally Whitemane** | 13 | 16 | 130 | Cajado Sagrado +10 4d10+5 ×2 | — | livro WoW |
| **Houndmaster Loksey** | 9 | 16 | 170 | Machadinha +9 1d6+5 ×2 | — | livro WoW |
| **Illyanna Ravenoak** | 11 | 18 | 127 | Cimitarra +10 1d6+6+2d4 ×3 | — | livro WoW |
| **Infernal** | 12 | 18 | 195 | Pancada +11 2d8+7+2d8 ×2 | **Arremessar Fogo Vil** · 4d6+4d6 · save DES CD 19 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Jiangshi** | 9 | 16 | 119 | Pancada +8 2d8+4 ×3 | **Consumir Energia** · 4d8 · save CON CD 16 · metade quem resiste · *a cada 2 rodadas* | livro RHW |
| **Loup Garou** | 13 | 17 | 187 | Espada Longa +12 2d10+7+1d6 ×2 | — | livro RHW |
| **Luniscante** *(Moonkin)* | 11 | 17 | 153 | Garra Enluarada +9 2d12+5+2d6 ×3 | — | livro WoW |
| **Madam Eva** | 10 | 15 | 117 | Adaga Amaldiçoada +9 2d4+5+6d6 ×3 | **Visões Apocalípticas** · 7d6+7d6 · save SAB CD 17 · em 3 · deixa medo · metade quem resiste · *rec. 5+, sai na rodada 1* | livro RHW |
| **Manshoon** | 13 | 15 | 214 | Rajada Arcana +11 4d12+6 ×3 | — | livro FRAiF |
| **Marid** | 11 | 17 | 229 | Açoite Aquático +10 2d8+6+2d8 ×3 | **Jato d'Água** · 9d6 · save DES CD 18 · em 3 · metade quem resiste · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Mestre Espião** *(Spy Master)* | 10 | 19 | 137 | Rapieira +9 2d8+5+2d6 ×3 | **Bomba de Fumaça** · 8d6 · save CON CD 16 · em 3 · deixa perdicao · metade quem resiste · *rec. 6+, sai na rodada 1* | âncora, boss · livro XMM |
| **Mi-Go** | 9 | 16 | 120 | Pinça +9 4d8+5+3d10 ×2 | **Raio Atordoante** · 4d10+3d6 · save DES CD 17 · atordoa 1 · *rec. 4+, sai na rodada 1* | livro RHW |
| **Monstro de Mordenheim** *(Mordenheim's Monster)* | 12 | 18 | 161 | Pancada +10 2d6+6+2d6 ×2 | **Esmagar** · 2d6+6+2d6 · save FOR CD 18 · atordoa 1 · *a cada 2 rodadas* | livro RHW |
| **Naga Guardiã** *(Guardian Naga)* | 10 | 18 | 136 | Mordida +8 2d12+4+4d10 ×2 | **Cuspe Venenoso** · 7d8 · save CON CD 16 · deixa perdicao · metade quem resiste · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Naga Sereia** *(Naga Siren)* | 9 | 15 | 123 | Seta Gélida +9 4d6+5 ×3 | — | livro WoW |
| **Nalfeshnee** | 13 | 18 | 184 | Dilacerar +10 2d10+5+2d10 ×3 | **Nimbo de Horror** · 8d6 · save SAB CD 15 · em 3 · deixa medo · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Nobre Prodígio** *(Noble Prodigy)* | 10 | 16 | 148 | Golpe Sedutor +8 4d6+4 + efeito (save CON CD 20) ×3 | — | âncora, boss · livro XMM |
| **Nycaloth** | 9 | 18 | 152 | Machado Mercurial +9 2d12+5+3d6 ×2 | — | âncora, boss · livro XMM |
| **Observador** *(Beholder)* | 13 | 18 | 190 | Mordida +8 3d6+3 | **Raios Oculares** · 4d6 · save SAB CD 16 · em 3 · deixa medo · metade quem resiste · *a cada 1 rodadas* | boss, solo · livro XMM |
| **Oráculo Ciclope** *(Cyclops Oracle)* | 10 | 16 | 207 | Golpe Radiante +10 3d10+6 ×3 | — | âncora, boss · livro XMM |
| **Psiônico Githzerai** *(Githzerai Psion)* | 12 | 18 | 169 | Distorção Psíquica +8 4d10+4 + efeito (save CON CD 20) ×3 | — | âncora, boss · livro XMM |
| **Queen Forfallen** | 10 | 16 | 153 | Machado Grande +9 2d12+5 + envenenado (save CON CD 21) ×3 | **Aperto da Ferrugem** · save CON CD 16 · deixa envenenado · atordoa 2 · *a cada 2 rodadas* | livro FRAiF |
| **Rakshasa** | 13 | 17 | 221 | Toque Amaldiçoado +10 2d6+5+3d12 ×3 | **Comando Funesto** · 8d6 · save SAB CD 18 · em 3 · deixa medo · atordoa 1 · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Remorhaz** | 11 | 17 | 195 | Mordida +11 2d10+7+4d6 + efeito (save CON CD 23) | **Engolir** · 3d6+3d6 · save FOR CD 19 · em 2 · deixa perdicao · atordoa 1 · *a cada 2 rodadas* | âncora, boss · livro XMM |
| **Revenante Assombrador** *(Haunting Revenant)* | 10 | 20 | 203 | Pancada de Objeto +9 5d8+5 ×2 | — | âncora, boss · livro XMM |
| **Roca** *(Roc)* | 11 | 15 | 248 | Bico +13 3d12+9 ×2 | — | âncora, boss · livro XMM |
| **Saidra d'Honaire** | 9 | 13 | 90 | Rajada Necrótica +7 2d10+3 ×3 | **Drenar Vida** · 8d6 · save CON CD 15 · deixa deterioracao · metade quem resiste · *a cada 2 rodadas* | livro RHW |
| **Saqueador Tarkanan** *(Tarkanan Marauder)* | 11 | 16 | 247 | Golpe Aberrante +7 3d6+3 ×3 | **Rasgar o Espaço** · save CON CD 17 · em 3 · deixa perdicao · *a cada 2 rodadas* | livro EFA |
| **Scarlet Commander Mograine** | 13 | 20 | 221 | Golpe do Cruzado +10 1d8+5+6d8 + perdicao (save CAR CD 22) ×2 | — | livro WoW |
| **Senhor do Crime Bandido** *(Bandit Crime Lord)* | 11 | 17 | 169 | Cimitarra +9 2d6+5+4d6 ×3 | — | âncora, boss · livro XMM |
| **Servo do Trono** *(Servant of the Throne)* | 12 | 17 | 195 | Rajada Gélida +9 4d10+5 ×3 | — | livro ICC |
| **Shoggoth** | 11 | 15 | 172 | Pseudópode +10 2d8+6+2d10 ×3 | **Rajada de Sucção** · 4d10 · save FOR CD 18 · atordoa 1 · metade quem resiste · *rec. 4+, sai na rodada 1* | livro RHW |
| **Slaad Cinzento** *(Gray Slaad)* | 9 | 18 | 150 | Garra do Caos +8 1d10+4+2d10 + medo (save SAB CD 20) ×2 | — | regenera 10/rodada · âncora, boss · livro XMM |
| **Slaad da Morte** *(Death Slaad)* | 10 | 18 | 178 | Lâmina do Caos +9 1d12+5+3d6 + medo (save SAB CD 21) ×2 | — | regenera 10/rodada · âncora, boss · livro XMM |
| **Sumo Sacerdote Fala-Morte** *(Deathspeaker High Priest)* | 10 | 17 | 180 | Rajada Sombria +10 2d10+6 ×2 | **Acerto Sombrio** · 6d10 · rola ataque · *rec. 5+, sai na rodada 1* | livro ICC |
| **Ultroloth** | 13 | 19 | 221 | Chicote Mercurial +9 6d6+4 ×2 | **Olhar Hipnótico** · 3d6 · save SAB CD 17 · em 3 · atordoa 1 · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Vampiro** *(Vampire)* | 13 | 16 | 195 | Golpe Sepulcral +9 1d8+4+2d6 ×2 | **Mordida** · 1d4+4+3d8 · save CON CD 17 · deixa deterioracao · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Vampiro Guardião** *(Vampire Warden)* | 10 | 18 | 190 | Garra +9 2d8+5+2d6 ×2 | **Mordida** · 1d4+5+2d6 · save CON CD 16 · deixa deterioracao · *a cada 2 rodadas* | livro ABH |
| **Vladeska Drakov** | 12 | 18 | 170 | Pique +8 2d10+4 ×2 | **Fogo de Artilharia** · 3d8+3d8 · save DES CD 15 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | livro RHW |
| **Worg Atroz** *(Dire Worg)* | 10 | 16 | 147 | Mordida +10 2d8+6+2d6 + envenenado (save CON CD 22) ×3 | **Uivo Aterrador** · 8d8 · save SAB CD 16 · em 3 · deixa medo · metade quem resiste · *rec. 5+, sai na rodada 1* | âncora, boss · livro XMM |
| **Yeti Abominável** *(Abominable Yeti)* | 9 | 15 | 137 | Garra +11 2d6+7+2d6 ×2 | **Sopro Gélido** · 10d8 · save CON CD 18 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | âncora, boss · livro XMM |
| **Yochlol** | 10 | 15 | 153 | Açoite Cáustico +8 6d6+4 ×2 | — | âncora, boss · livro XMM |

## Tier 5 — CR 14 a 17

57 criaturas.

| Criatura | CR | CA | HP | Golpes por rodada | Habilidade | Notas |
|---|---|---|---|---|---|---|
| **Abveku** | 14 | 17 | 209 | Garra Ceifadora +11 3d8+6 ×4 | **Dança Hipnotizante** · save SAB CD 18 · em 3 · atordoa 2 · *rec. 5+, sai na rodada 1* | livro AUD |
| **Anciente da Guerra** *(Ancient of War)* | 14 | 18 | 200 | Pancada +13 4d12+8 ×3 | **Fúria da Natureza** · 5d10+10d10 · save DES CD 17 · em 3 · deixa perdicao · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Ankhtepot** | 17 | 17 | 202 | Rajada de Energia Negativa +11 6d6+5 ×4 | — | livro RHW |
| **Arauto Val'kyr** *(Val'kyr Herald)* | 14 | 18 | 168 | Lança do Ceifador +11 2d6+6+6d8 ×2 | **Essência Cortada** · 4d8 · save CAR CD 19 · metade quem resiste · *rec. 4+, sai na rodada 1* | livro ICC |
| **Cavaleiro da Morte** *(Death Knight)* | 17 | 20 | 199 | Lâmina do Pavor +11 2d6+5+3d8 ×3 | **Orbe de Fogo Infernal** · 10d6+10d6 · save DES CD 18 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Coisa Ancestral** *(Elder Thing)* | 14 | 16 | 209 | Tentáculo Calmante +10 2d8+5 + efeito (save CON CD 22) ×2 | **Esporos Raspa-Mente** · 10d10+3d6 · save INT CD 18 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | livro RHW |
| **Cão da Praga** *(Plague-Dog)* | 14 | 16 | 189 | Dilacerar +11 4d6+6+4d6 ×2 | **Dizimar** · 7d8+30 · save CON CD 17 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | matilha · livro ICC |
| **Diabo do Gelo** *(Ice Devil)* | 14 | 18 | 228 | Lança de Gelo +10 2d8+5+3d6 ×3 | — | boss, solo · livro XMM |
| **Draco da Revoada Bronze** *(Bronze Dragonflight Drake)* | 17 | 20 | 275 | Dilacerar +14 9d6+8 ×3 | **Sopro de Areia Escaldante** · 11d6+11d6 · save DES CD 21 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Draco da Revoada Negra** *(Black Dragonflight Drake)* | 16 | 19 | 275 | Dilacerar +13 7d6+8 ×3 | **Sopro de Magma** · 10d6+10d6 · save DES CD 20 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Draco da Revoada Vermelha** *(Red Dragonflight Drake)* | 15 | 19 | 250 | Dilacerar +13 7d6+8 ×3 | **Sopro de Fogo Arrasador** · 20d6 · save DES CD 20 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dracolich** | 17 | 20 | 225 | Dilacerar +13 2d10+7+1d8 ×3 | **Sopro Necrótico** · 8d12 · save CON CD 20 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dracomante Githyanki** *(Githyanki Dracomancer)* | 16 | 18 | 255 | Golpe Dracônico +10 2d6+5+5d6 + medo (save SAB CD 22) ×3 | **Sopro de Dragão Conjurado** · 6d8+6d8 · save DES CD 18 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão Azul Adulto** *(Adult Blue Dragon)* | 16 | 19 | 212 | Dilacerar +12 2d8+7+1d10 ×3 | **Sopro de Relâmpago** · 11d10 · save DES CD 19 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão de Bronze Adulto** *(Adult Bronze Dragon)* | 15 | 18 | 212 | Dilacerar +12 2d8+7+1d10 ×3 | **Sopro de Relâmpago** · 10d10 · save DES CD 19 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão de Cobre Adulto** *(Adult Copper Dragon)* | 14 | 18 | 184 | Dilacerar +11 2d10+6+1d8 ×3 | **Sopro Ácido** · 12d8 · save DES CD 18 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão de Ouro Adulto** *(Adult Gold Dragon)* | 17 | 19 | 243 | Dilacerar +14 2d8+8+1d8 ×3 | **Sopro de Fogo** · 12d10 · save DES CD 21 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão de Prata Adulto** *(Adult Silver Dragon)* | 16 | 19 | 216 | Dilacerar +13 2d8+8+1d8 ×3 | **Sopro Gélido** · 12d8 · save CON CD 20 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão Enferrujado** *(Rusted Wyrm)* | 14 | 20 | 231 | Mordida +12 4d10+7 ×2 | **Sopro de Vapor** · 7d12 · save DES CD 19 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Dragão Espiritual Adulto** *(Adult Spirit Dragon)* | 15 | 18 | 207 | Dilacerar +11 2d8+6+2d6 ×3 | **Sopro Ruinoso** · 14d8 · save CON CD 18 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Dragão Gélido** *(Frost Wyrm)* | 17 | 20 | 162 | Dilacerar +13 2d10+7+1d8 ×3 | **Sopro Congelante** · 6d12 · save CON CD 20 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro ICC |
| **Dragão Negro Adulto** *(Adult Black Dragon)* | 14 | 19 | 195 | Dilacerar +11 2d6+6+1d8 ×3 | **Sopro Ácido** · 12d8 · save DES CD 18 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão Verde Adulto** *(Adult Green Dragon)* | 15 | 19 | 207 | Dilacerar +11 2d8+6+2d6 ×3 | **Sopro Venenoso** · 16d6 · save CON CD 18 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão Vermelho Adulto** *(Adult Red Dragon)* | 17 | 19 | 256 | Dilacerar +14 1d10+8+2d4 ×3 | **Sopro de Fogo** · 17d6 · save DES CD 21 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Esfinge da Bravura** *(Sphinx of Valor)* | 17 | 17 | 199 | Garra +12 4d6+6 ×2 | **Rugido** · 8d10 · save SAB CD 20 · em 3 · deixa medo · atordoa 2 · metade quem resiste · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Festergut** | 17 | 14 | 207 | Garra +11 6d10+5+4d6 ×2 | **Gás Vil** · 10d6 · save CON CD 19 · em 3 · deixa envenenado · atordoa 1 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro ICC |
| **Golem de Ferro** *(Iron Golem)* | 16 | 20 | 252 | Braço Laminado +12 3d8+7+3d6 ×2 | **Sopro Venenoso** · 10d10 · save CON CD 18 · em 3 · metade quem resiste · *rec. 6+, sai na rodada 1* | boss, solo · livro XMM |
| **Goristro** | 17 | 19 | 310 | Chifrada Brutal +13 6d10+7 · Pancada +13 4d10+7 ×2 | — | boss, solo · livro XMM |
| **Harkon Lukas** | 14 | 15 | 187 | Patada +10 2d10+5 ×2 | **Apresentação Cativante** · save SAB CD 17 · em 3 · atordoa 1 · *a cada 2 rodadas* | livro RHW |
| **Hazlik** | 14 | 16 | 154 | Rajada Arcana +10 3d10+5 ×3 | **Surto de Magia Selvagem** · 2d12+3d6 · save CON CD 18 · deixa perdicao · *a cada 2 rodadas* | livro RHW |
| **Immol'thar** | 16 | 17 | 192 | Mordida +12 2d10+7+1d8 ×2 | **Pisotear** · 3d12 · save FOR CD 20 · metade quem resiste · *a cada 2 rodadas* | livro WoW |
| **King Gordok** | 15 | 16 | 189 | Lâmina Bárbara +12 4d6+7 ×2 | — | livro WoW |
| **Krik'thir the Gatewatcher** | 17 | 20 | 231 | Garra +14 2d10+8 ×2 | **Teia Mental** · 5d10 · save INT CD 20 · atordoa 1 · metade quem resiste · *a cada 2 rodadas* | matilha · livro WoW |
| **Marilith** | 16 | 16 | 220 | Lâmina do Pacto +10 1d10+5+2d6 ×6 | **Constrição** · 2d10+4 · save FOR CD 17 · atordoa 1 · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Phaerimm Ancião** *(Phaerimm Elder)* | 14 | 17 | 218 | Açoite Mental +9 6d8+4 ×3 | — | livro NF |
| **Planetar** | 16 | 19 | 262 | Espada Radiante +12 2d6+7+4d8 ×3 | **Explosão Sagrada** · 7d6 · save DES CD 20 · em 3 · metade quem resiste · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Praga de Gulthias** *(Gulthias Blight)* | 16 | 20 | 264 | Pancada +12 4d8+7 ×2 | **Raiz Drenadora de Vida** · 2d6+7+4d6 · save CON CD 20 · deixa deterioracao · atordoa 1 · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Prince Tortheldrin** | 15 | 17 | 178 | Glaive de Guerra +9 1d6+4+3d6 ×3 | **Impacto Arcano** · 8d6 · save FOR CD 18 · *a cada 2 rodadas* | livro WoW |
| **Ramya Vasavadan** | 15 | 18 | 190 | Lâmina do Pavor +10 2d6+5+2d8 ×3 | **Fogo Vingativo** · 8d6+8d6 · save DES CD 17 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro RHW |
| **Rebento dos Três Mortos** *(Dead Three Scion)* | 16 | 17 | 221 | Toque da Morte +12 4d8+7 ×2 | — | livro FRAiF |
| **Rotface** | 17 | 14 | 250 | Garra +12 6d10+6+4d6 ×2 | **Jato de Lodo** · 4d12 · save DES CD 20 · em 3 · metade quem resiste · *a cada 2 rodadas* | livro ICC |
| **Salamandra Mestra do Inferno** *(Salamander Inferno Master)* | 15 | 18 | 256 | Tridente de Chamas +12 2d8+7+4d6 ×2 | **Rajada Infernal** · 10d6+1d10 · save DES CD 18 · em 3 · deixa exaustao · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Sarrukh Tirano** *(Sarrukh Tyrant)* | 17 | 19 | 256 | Mordida +12 2d6+6+3d8 ×2 | — | livro AUD |
| **Sem-Rosto N'raqi** *(N'raqi Faceless One)* | 15 | 16 | 209 | Tentáculo +12 4d10+7 ×3 | **Armadilha Mental** · 4d12 · save INT CD 20 · em 3 · atordoa 1 · *rec. 4+, sai na rodada 1* | livro WoW |
| **Senhor das Múmias** *(Mummy Lord)* | 15 | 17 | 187 | Punho Putrefato +9 2d10+4+3d6 + deterioracao (save CON CD 21) | **Olhar Aterrador** · 6d6+4 · save SAB CD 17 · atordoa 1 · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Shivarra** | 16 | 17 | 199 | Lâmina Vil +10 2d10+5+2d6 ×6 | — | livro WoW |
| **Sister Svalna** | 16 | 19 | 262 | Lança de Osso +12 2d6+7+4d8 ×3 | **Onda Divina** · 7d6 · save DES CD 20 · em 3 · metade quem resiste · *a cada 2 rodadas* | livro ICC |
| **Strahd von Zarovich** | 15 | 16 | 204 | Golpe Mortal +9 1d8+4+4d6 ×2 | **Mordida** · 1d6+4+3d6 · save CON CD 17 · deixa deterioracao · *a cada 2 rodadas* | livro RHW |
| **Tartaruga-Dragão** *(Dragon Turtle)* | 17 | 20 | 356 | Mordida +13 3d10+7+2d6 ×3 | **Sopro de Vapor** · 16d6 · save CON CD 19 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Tirano da Morte** *(Death Tyrant)* | 14 | 19 | 195 | Mordida +9 2d8+4 | **Raios Oculares** · 3d10 · save CON CD 17 · em 3 · deixa envenenado · metade quem resiste · *a cada 1 rodadas* | boss, solo · livro XMM |
| **Tirion Fordring** | 15 | 18 | 202 | Ashbringer +13 2d6+8+5d10 ×3 | — | livro ICC |
| **Vampiro Infernalista** *(Vampire Infernalist)* | 14 | 16 | 172 | Garra de Fogo Infernal +9 2d8+4+3d6 ×2 | **Mordida** · 1d4+4+3d10 · save CON CD 18 · deixa deterioracao · *a cada 2 rodadas* | livro ABH |
| **Vampiro Senhor Umbral** *(Vampire Umbral Lord)* | 15 | 16 | 187 | Golpe Sepulcral +10 1d8+5+3d8 ×2 | **Dreno Sanguíneo** · 4d6 · save CON CD 18 · deixa deterioracao · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Venomante Nerubiano** *(Nerubian Venomancer)* | 14 | 18 | 209 | Garra Venenosa +12 2d12+7+2d10 ×3 | **Explosão de Teia** · 6d12 · save DES CD 20 · em 3 · atordoa 1 · *rec. 5+, sai na rodada 1* | livro WoW |
| **Verme Púrpura** *(Purple Worm)* | 15 | 18 | 247 | Mordida +14 3d8+9 + efeito (save CON CD 26) · Ferrão da Cauda +14 2d6+9+10d6 | **Engolir** · 5d6 · save FOR CD 19 · em 3 · deixa perdicao · atordoa 1 · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Xelnene Thrul** | 17 | 17 | 208 | Rajada Arcana +11 5d10+5 ×4 | — | livro AUD |
| **Yithiano** *(Yithian)* | 15 | 14 | 180 | Pinça +9 4d6+4 ×3 | **Sorver** · 3d6+5 · save INT CD 18 · deixa deterioracao · *a cada 2 rodadas* | livro RHW |

## Tier 6 — CR 18 ou mais

64 criaturas.

| Criatura | CR | CA | HP | Golpes por rodada | Habilidade | Notas |
|---|---|---|---|---|---|---|
| **Alleria Windrunner** | 21 | 19 | 433 | Adaga do Vazio +13 2d4+6+4d6 ×4 | **Garra do Vazio** · 10d10 · save INT CD 21 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Anduin Wrynn** | 20 | 18 | 348 | Shalamayne +14 2d10+8+2d12 ×4 | **Saraivada Radiante** · 7d12 · save DES CD 19 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Anub'arak** | 22 | 24 | 216 | Garra Gélida +15 2d12+8+2d12 ×2 | — | livro WoW |
| **Arquibruxa** *(Arch-hag)* | 21 | 20 | 333 | Garra Espectral +14 3d6+7 ×2 | **Onda Crepitante** · 5d12 · save DES CD 22 · em 3 · metade quem resiste · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Azalin Rex** | 23 | 20 | 390 | Rajada Mística +12 4d12+5 ×3 | — | livro RHW |
| **Balor** | 19 | 19 | 287 | Chicote de Chamas +14 3d6+8+5d6 · Lâmina de Relâmpago +14 3d8+8+4d10 | — | boss, solo · livro XMM |
| **Blood-Queen Lana'thel** | 23 | 16 | 315 | Mordida Sanguinária +13 2d8+6+2d8 + deterioracao (save CON CD 25) ×2 | — | livro ICC |
| **Cataclismo Elemental** *(Elemental Cataclysm)* | 22 | 20 | 370 | Explosão Elemental +15 5d6+8 ×2 | **Evento Cataclísmico** · 13d6 · save DES CD 23 · em 3 · metade quem resiste · *rec. 4+, sai na rodada 1* | boss, solo · livro XMM |
| **Colosso** *(Colossus)* | 25 | 23 | 553 | Pancada +18 4d10+10 ×3 | **Raio Divino** · 10d12 · save DES CD 26 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Cthulhu** | 25 | 19 | 385 | Garra Mística +17 2d8+9+2d8 ×3 | **Tentáculo** · 6d6+3d8 · save CON CD 25 · metade quem resiste · *a cada 2 rodadas* | livro RHW |
| **Deathbringer Saurfang** | 21 | 20 | 266 | Lâmina de Runa Sangrenta +13 2d6+6+1d8 ×3 | **Sangue Fervente** · 10d12 · save CON CD 21 · deixa exaustao · metade quem resiste · *rec. 5+, sai na rodada 1* | livro ICC |
| **Demilich** | 18 | 20 | 180 | Rajada Necrótica +11 7d6 ×3 | **Uivo** · 20d6 · save CON CD 19 · em 3 · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Diabo das Profundezas** *(Pit Fiend)* | 20 | 21 | 337 | Mordida +14 3d6+8 + envenenado (save CON CD 21) · Garra Diabólica +14 4d8+8 ×2 · Maça Ígnea +14 4d6+8+6d6 | — | boss, solo · livro XMM |
| **Dragão Azul Ancião** *(Ancient Blue Dragon)* | 23 | 22 | 481 | Dilacerar +16 2d8+9+2d10 ×3 | **Sopro de Relâmpago** · 16d10 · save DES CD 23 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão Branco Ancião** *(Ancient White Dragon)* | 20 | 20 | 333 | Dilacerar +14 2d8+8+2d6 ×3 | **Sopro Gélido** · 14d8 · save CON CD 22 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão da Revoada Azul** *(Blue Dragonflight Dragon)* | 20 | 21 | 296 | Dilacerar +15 5d6+9 ×3 | **Sopro Congela-Magia** · 17d6 · save CON CD 22 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragão da Revoada Bronze** *(Bronze Dragonflight Dragon)* | 23 | 22 | 370 | Dilacerar +16 9d6+9 ×3 | **Sopro de Areia Escaldante** · 11d6+11d6 · save DES CD 23 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragão da Revoada Negra** *(Black Dragonflight Dragon)* | 22 | 21 | 351 | Dilacerar +16 7d6+9 ×3 | **Sopro de Magma** · 10d6+10d6 · save DES CD 23 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragão da Revoada Verde** *(Green Dragonflight Dragon)* | 19 | 21 | 222 | Dilacerar +15 5d6+9 ×3 | **Sopro de Gás Esmeralda** · 7d6+7d6 · save CON CD 22 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragão da Revoada Vermelha** *(Red Dragonflight Dragon)* | 21 | 21 | 296 | Dilacerar +16 6d6+9 ×3 | **Sopro de Fogo Arrasador** · 20d6 · save DES CD 23 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro WoW |
| **Dragão de Bronze Ancião** *(Ancient Bronze Dragon)* | 22 | 22 | 444 | Dilacerar +16 2d8+9+2d8 ×3 | **Sopro de Relâmpago** · 15d10 · save DES CD 23 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão de Cobre Ancião** *(Ancient Copper Dragon)* | 21 | 21 | 367 | Dilacerar +15 2d10+8+2d8 ×3 | **Sopro Ácido** · 14d8 · save DES CD 22 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão de Latão Ancião** *(Ancient Brass Dragon)* | 20 | 20 | 332 | Dilacerar +14 2d10+8+2d6 ×3 | **Sopro de Fogo** · 13d8 · save DES CD 21 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão de Ouro Ancião** *(Ancient Gold Dragon)* | 24 | 22 | 546 | Dilacerar +17 2d8+10+2d8 ×3 | **Sopro de Fogo** · 13d10 · save DES CD 24 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão de Prata Ancião** *(Ancient Silver Dragon)* | 23 | 22 | 468 | Dilacerar +17 2d8+10+2d8 ×3 | **Sopro Gélido** · 15d8 · save CON CD 24 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão Espiritual Ancião** *(Ancient Spirit Dragon)* | 22 | 21 | 420 | Dilacerar +15 2d10+8+2d8 ×3 | **Sopro Ruinoso** · 16d8 · save CON CD 22 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Dragão Negro Ancião** *(Ancient Black Dragon)* | 21 | 22 | 367 | Dilacerar +15 2d8+8+2d8 ×3 | **Sopro Ácido** · 15d8 · save DES CD 22 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão Profundo Ancião** *(Ancient Deep Dragon)* | 18 | 20 | 247 | Dilacerar +12 2d10+6+1d10 ×3 | **Sopro de Pesadelo** · 8d10 · save SAB CD 20 · em 3 · deixa medo · metade quem resiste · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Dragão Verde Ancião** *(Ancient Green Dragon)* | 22 | 21 | 402 | Dilacerar +15 2d8+8+3d6 ×3 | **Sopro Venenoso** · 22d6 · save CON CD 22 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Dragão Vermelho Ancião** *(Ancient Red Dragon)* | 24 | 22 | 507 | Dilacerar +17 2d8+10+3d6 ×3 | **Sopro de Fogo** · 26d6 · save DES CD 24 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Emissário Maior da Cria Estelar** *(Greater Star Spawn Emissary)* | 21 | 15 | 304 | Bocarra Açoitante +14 4d12+7+4d8 ×2 | **Bile Sobrenatural** · 12d8 · save DES CD 23 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro RHW |
| **Emissário Menor da Cria Estelar** *(Lesser Star Spawn Emissary)* | 19 | 19 | 241 | Bocarra Açoitante +11 2d10+5+3d8 ×3 | **Inverter Carne** · 4d10+7 · save CON CD 21 · *a cada 2 rodadas* | livro RHW |
| **Empíreo** *(Empyrean)* | 23 | 22 | 346 | Arma Sagrada +17 6d6+10 + efeito (save CON CD 29) ×2 | — | boss, solo · livro XMM |
| **General Sem-Rosto N'raqi** *(N'raqi Faceless General)* | 21 | 21 | 325 | Pinça +15 2d6+8+4d8 ×2 | **Rajada Mental** · 6d6+8 · save INT CD 23 · em 3 · atordoa 1 · metade quem resiste · *rec. 4+, sai na rodada 1* | livro WoW |
| **Hadronox** | 18 | 20 | 232 | Mordida +14 2d10+8+2d6 ×2 | **Veneno Sanguessuga** · 4d6 · save CON CD 19 · em 3 · deixa envenenado · *rec. 5+, sai na rodada 1* | livro WoW |
| **Illidan Stormrage** | 24 | 20 | 430 | Choque de Chamas +14 4d10 · Glaive de Guerra +14 2d10+7+3d12 ×2 | **Rajada Sombria** · 8d6 · save DES CD 22 · em 3 · metade quem resiste · *a cada 2 rodadas* | livro WoW |
| **Jaina Proudmoore** | 22 | 17 | 450 | Cajado de Antonidas +14 2d6+7+4d8 ×3 | **Lança Estilhaçante** · 8d8 · save DES CD 22 · *rec. 5+, sai na rodada 1* | livro WoW |
| **Kraken** | 23 | 18 | 481 | Tentáculo +17 4d6+10 + efeito (save CON CD 29) ×2 | **Engolir** · 3d8+10+7d6 · save DES CD 25 · em 4 · atordoa 1 · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Lady Deathwhisper** | 21 | 20 | 150 | Seta Sombria +13 3d12+6 ×3 | — | livro ICC |
| **Lich** | 21 | 20 | 315 | Rajada Mística +12 4d12+5 ×3 | — | boss, solo · livro XMM |
| **Lich King Arthas** | 25 | 20 | 500 | Frostmourne +18 2d6+10+2d12 + efeito (save CON CD 23) ×2 | — | livro WoW |
| **Lord Marrowgar** | 21 | 21 | 345 | Machado do Trono de Gelo +14 1d12+7+1d12 · Corte de Osso +14 2d10+7 ×2 | **Cemitério de Espinhos de Osso** · 4d6 · save DES CD 21 · em 3 · atordoa 1 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro ICC |
| **Lord Soth of Sithicus** | 19 | 18 | 228 | Marca do Renegado +12 1d8+6+3d8 ×3 | **Fogo Cataclísmico** · 7d6+7d6 · save DES CD 19 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro RHW |
| **Massa da Aniquilação** *(Blob of Annihilation)* | 23 | 18 | 448 | Pseudópode +15 3d10+8 ×2 | **Engolfar** · 6d6 · save FOR CD 23 · em 3 · atordoa 2 · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Prince Keleseth** | 18 | 16 | 475 | Golpe Sepulcral +12 1d8+6+4d8 ×2 | **Dreno Sanguíneo** · 4d6 · save CON CD 20 · deixa deterioracao · *a cada 2 rodadas* | livro ICC |
| **Prince Taldaram** | 18 | 16 | 475 | Golpe Sepulcral +12 1d8+6+4d8 ×2 | **Fagulhas Cintilantes** · 7d8 · save DES CD 20 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro ICC |
| **Prince Valanar** | 18 | 16 | 475 | Golpe Sepulcral +12 1d8+6+4d8 ×2 | **Bomba Cinética** · 12d6 · save DES CD 20 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro ICC |
| **Professor Putricide, Phase 1** | 20 | 17 | 299 | Debater-se +12 2d12+6 ×2 | **Gerar Gosma Volátil** · 12d12 · save DES CD 20 · em 3 · metade quem resiste · *a cada 2 rodadas* | livro ICC |
| **Ragnaros** | 23 | 20 | 296 | Esmagamento de Sulfuras +15 4d6+8+4d6 + efeito (save DES CD 23) ×2 | **Explosão de Magma** · 12d6 · save DES CD 23 · em 3 · metade quem resiste · *rec. 4+, sai na rodada 1* | livro WoW |
| **Rendelith** | 18 | 20 | 294 | Martelo de Pedra +13 4d6+7 ×2 | — | livro AUD |
| **Sammaster (Dracolich Form)** | 22 | 20 | 276 | Dilacerar +14 2d10+7+4d8 ×3 | **Sopro Corrosivo** · 8d12 · save CON CD 20 · em 3 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Sammaster (Lich Form)** | 22 | 18 | 322 | Rajada Corrosiva +13 5d12+6 ×3 | — | livro FRAiF |
| **Sarrukh Reerguido** *(Arisen Sarrukh)* | 18 | 18 | 273 | Tridente +12 6d8+6 ×3 | **Teleporte Venenoso** · 4d10 · save CON CD 20 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro AUD |
| **Scarlet Champion Herod** | 18 | 17 | 209 | Machado Grande +11 2d12+5+4d6 ×3 | — | livro WoW |
| **Senhor do Abismo** *(Pit Lord)* | 20 | 20 | 362 | Glaive de Guerra Vil +14 3d10+8+3d8 ×3 | **Chuva de Fogo Vil** · 8d6+8d6 · save DES CD 21 · em 3 · metade quem resiste · *a cada 2 rodadas* | livro WoW |
| **Senhor dos Animais** *(Animal Lord)* | 20 | 19 | 323 | Dilacerar +13 2d6+7+2d6 ×2 | **Espírito Animal** · 4d10+6 · save DES CD 20 · metade quem resiste · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Sindragosa** | 23 | 20 | 367 | Dilacerar +14 2d10+7+1d8 ×3 | **Sopro Congelante** · 8d12 · save CON CD 22 · em 3 · atordoa 1 · metade quem resiste · *rec. 5+, sai na rodada 1* | livro ICC |
| **Solar** | 21 | 21 | 297 | Espada Voadora +15 4d6+8+8d8 ×2 | **Arco da Matança** · 4d8+6+8d8 · save DES CD 21 · *a cada 2 rodadas* | boss, solo · livro XMM |
| **Sylvanas Windrunner** | 23 | 20 | 475 | Adaga Sombria +14 2d4+7+4d8 ×3 | **Lamento da Banshee** · 10d8 · save CON CD 22 · em 3 · *rec. 6+, sai na rodada 1* | livro WoW |
| **Szass Tam** | 23 | 20 | 397 | Toque Paralisante +13 3d6+6 + efeito (save CON CD 25) ×3 | — | livro AUD |
| **Tarrasque** | 30 | 25 | 697 | Mordida +19 4d12+10 + efeito (save CON CD 31) · Garra +19 4d8+10 ×3 | **Bramido Trovejante** · 12d12 · save CON CD 27 · em 3 · deixa medo · metade quem resiste · *rec. 5+, sai na rodada 1* | boss, solo · livro XMM |
| **Thrall** | 22 | 19 | 475 | Dra'gora +13 2d10+6 ×3 | **Corrente de Relâmpagos** · 8d8 · save DES CD 21 · *rec. 4+, sai na rodada 1* | livro WoW |
| **Valindra Shadowmantle** | 21 | 20 | 315 | Rajada Mística +12 4d12+5 ×3 | **Agarrão Mortal** · 6d12+6d12 · save DES CD 20 · em 3 · atordoa 2 · *rec. 5+, sai na rodada 1* | livro FRAiF |
| **Zlan** | 18 | 18 | 199 | Pancada +11 3d4+5+4d10 ×3 | — | livro FRAiF |

---

Gerado por `tools/gerar_criaturas_md.py` a partir de `data/bestiario.json`
e de `data/criaturas/`.
Não edite à mão: rode o gerador.
