# Incursões 2.0 — Bot de Discord

Bot de dungeon crawl assíncrono para as Incursões de Sheidrost. Grupos fixos de 5 jogadores
avançam sala a sala votando por botões, resolvendo testes com o modificador real da ficha.
O caminho é sorteado a cada run, de um banco de salas por Organização.

O desenho original, de antes da primeira linha de código, está em
[docs-design.md](docs-design.md). As regras de hoje estão em
[docs/mecanicas/](docs/mecanicas/README.md) e as classes em
[docs/FICHAS.md](docs/FICHAS.md) — os dois são **gerados do código**, e um teste
recusa a versão que ficar para trás.

## Estado atual

- [x] **Fase 1** — fichas digitais (vários personagens por jogador, classe, tier, perícias)
- [x] **Fase 2a** — conteúdo: banco de salas por Organização, incursões com lore, importadores
- [x] **Fase 2b** — runs, salas, votação por botões, testes de perícia
- [x] **Fase 3** — combate por rodadas (CA / ataque / HP)
- [x] **Fase 4** — pontuação de Organização
- [x] **Fase 5** — hospedagem 24/7, numa instância da Oracle sob `systemd`
  ([deploy/README.md](deploy/README.md))

## Rodando localmente

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
cp .env.example .env    # preencha DISCORD_TOKEN e GUILD_IDS
.venv/Scripts/python.exe -m src.main
```

O `requirements.txt` diz o que o bot precisa, e puxa o
[constraints.txt](constraints.txt), que trava as versões **exatas** em que a suíte
passou: o servidor instala as mesmas, e não a mais nova do dia. Para subir uma versão,
troque o número lá, rode a suíte e só então commite.

Testes, sem precisar conectar no Discord (regras, banco, schema das incursões e
uma run inteira simulada com dublês do Discord):

```bash
.venv/Scripts/python.exe -m pip install -r requirements-testes.txt
.venv/Scripts/python.exe -m playwright install chromium
.venv/Scripts/python.exe tests/todos.py
```

O `requirements-testes.txt` traz o que só a suíte usa — o `openpyxl` dos importadores e o
`playwright` das provas do estúdio. Sem o playwright as provas do estúdio são **puladas**, e
o runner diz isso no fim em vez de contar como verde.

O runner **acha as suítes sozinho**: toda `tests/test_*.py` entra, e a suíte nova começa a
rodar no dia em que o arquivo nasce. A lista era escrita à mão, e uma suíte inteira — as 20
provas do estúdio — ficou de fora dela sem ninguém ver.

O **CI** ([.github/workflows/testes.yml](.github/workflows/testes.yml)) roda a suíte inteira
a cada push, em Linux e Python 3.10, que é o que o servidor roda — a suíte até então só
rodava em Windows. Lá ele usa `tests/todos.py --sem-pular`: com tudo instalado, uma suíte
pulada é instalação que faltou, e fica vermelho.

A **referência de combate** (`tests/test_referencia_combate.py`) joga seis combates de
verdade com o sorteio preso numa semente e compara tudo o que sai — o que cada jogador leu,
o que mudou no canal e cada linha do banco — com o que está gravado em `tests/referencia/`.
Ela existe para mexer no cog sem mudar o jogo: qualquer desvio fica vermelho e diz em qual
ação e em qual campo. Quando o comportamento muda **de propósito**, grava-se de novo, e o
diff do arquivo mostra o que a mudança fez:

```bash
.venv/Scripts/python.exe tests/test_referencia_combate.py --regravar
```

## Criando a aplicação no Discord

1. https://discord.com/developers/applications → **New Application**
2. Aba **Bot** → **Reset Token** → copie para `DISCORD_TOKEN` no `.env` (o token some da tela; se perder, é só resetar de novo)
3. Opcional, para que só você possa adicionar o bot — **nesta ordem**, senão o portal recusa:
   aba **Installation** → *Install Context*: apenas **Guild Install**, *Install Link*: **None** → salvar;
   só então aba **Bot** → desligue **Public Bot** → salvar
4. Aba **OAuth2** → **URL Generator** → scopes `bot` + `applications.commands` → permissões:
   *Send Messages*, *Embed Links*, *Attach Files*, *Read Message History*, *Use Slash Commands*
5. Abra a URL gerada e adicione o bot ao seu servidor de testes
6. No Discord, com o Modo Desenvolvedor ligado, clique com o botão direito no servidor → **Copiar ID do servidor** → `GUILD_IDS` no `.env`

`GUILD_IDS` aceita vários servidores separados por vírgula
(`GUILD_IDS=111,222`), e é só onde os comandos de barra ficam **registrados** —
preenchido, eles aparecem na hora em cada um; vazio, o registro é global e vale
em qualquer servidor onde o bot entre, mas a primeira propagação leva até ~1h.

Isso **não** separa os dados: o banco separa por servidor pela coluna
`guild_id` das tabelas, então um bot em três servidores usa um banco só — e um
backup só cobre todos. Se o canal do backup fica num servidor e você não quer
que ele receba as fichas dos outros, `BACKUP_GUILDA` no `.env` filtra o arquivo
enviado (a cópia local segue inteira). Veja [deploy/README.md](deploy/README.md).

Não são necessários *privileged intents* (o bot não lê o conteúdo das mensagens).

## Escrever conteúdo

O formato que o bot lê está em
[docs/formato-das-incursoes.md](docs/formato-das-incursoes.md) — é o documento
para dar a quem vai escrever dungeon. Antes de o arquivo entrar em `data/`:

```bash
python tools/validar_conteudo.py minha_dungeon.json
```

Não é formalidade: o bot pula o arquivo inválido e segue com o resto, então a
dungeon do autor é a que **não existe** — e o aviso sai no log e na resposta do
`/incursao recarregar`, longe de quem escreveu.

Para escrever a dungeon com o Estúdio aberto — a lore, o chefe com a
simulação no tier dela, e o arquivo pronto para enviar:

```bash
python tools/estudio.py
```

Ele sobe em `127.0.0.1` e usa o validador e o motor de combate do próprio bot,
então passar ali é passar no bot. Não escreve em `data/`: devolve o arquivo
para você mandar.

A página segue **Escolher → A dungeon → O chefe → O caminho → Revisar e
baixar**, uma etapa por vez. O chefe é simulado no tier da dungeon, contra
sete formações fixas com frente, cura e dano. Os rascunhos ficam no
navegador; **Baixar arquivo** gera o arquivo da dungeon, conferido pela
mesma régua que o bot usa (`src/pacotes.py`). Salas novas para o banco se
escrevem na parte **Salas**, à parte, e saem num arquivo delas, que vai antes
de qualquer dungeon que conte com elas. O
porquê de cada escolha está na seção 11 de
[`docs/temas-e-estudio.md`](docs/temas-e-estudio.md).

Para entregar a ferramenta pronta a outra pessoa, gere o
[Estúdio portátil para Windows](docs/estudio-portatil.md) com
`python tools/empacotar_estudio.py`. O ZIP já inclui Python e dependências;
quem recebe só extrai e abre **Abrir Estudio.cmd**.

Para um bando de criaturas numa dificuldade dada — a dificuldade é **medida**
por simulação, não declarada:

```bash
python tools/sugestor.py --tier 3 --ambiente forest --dificuldade media
```

Para comparar classes trocando somente a última vaga de grupos mistos:

```bash
python tools/simular_balanceamento.py --comparar --simulacoes 10 --relatorio resultados
```

O [guia de simulação](docs/simulacao.md) explica grupos de três ou cinco,
builds alternativas, encontros personalizados, sementes e relatórios com
intervalos de incerteza. O medidor de sala, o sugeridor e o Estúdio usam a
mesma execução das regras de combate do bot.

A incursão pode escolher quais salas do banco ela sorteia, por tema ou por
lista. Para ver onde falta conteúdo antes de escrever a próxima sala:

```bash
python tools/relatorio_de_pool.py
```

O desenho de tudo isso, e do que ainda falta, está em
[docs/temas-e-estudio.md](docs/temas-e-estudio.md).

## Comandos

| Comando | Função |
| --- | --- |
| `/help [comando]` | Lista todos os comandos, com descrição; 🔒 marca os de admin |
| `/ficha registrar <nome> <classe> [imagem]` | Cria um personagem no tier 1; as proficiências vêm num menu depois |
| `/ficha listar` | Lista os **seus** personagens |
| `/ficha ver [personagem]` | Mostra a **sua** ficha, com todos os modificadores calculados |
| `/ficha upar [personagem]` | Sobe um tier, e conduz na hora a decisão que o tier trouxer |
| `/ficha voltar [personagem]` | Desce um tier e esquece a decisão daquele tier, para refazer |
| `/ficha alterar [personagem]` | Refaz as decisões e as proficiências do tier atual, enquanto o personagem não jogou nele |
| `/ficha imagem <personagem> [link]` | Associa um retrato ao personagem (sem link, remove) |
| `/ficha remover <personagem>` | (admin) Apaga a ficha de qualquer jogador, menos a de quem está numa run viva |
| `/ficha conferir <membro> [personagem]` | (admin) Vê a ficha de outro jogador, em privado |
| `/ficha personagens <membro>` | (admin) Lista os personagens de outro jogador |
| `/incursao listar [tier]` | Mostra as incursões disponíveis, filtráveis por tier |
| `/incursao entrar <tier> <incursao_id> [personagem]` | Abre o recrutamento no canal; o tier se autocompleta com o que existe e filtra a lista de incursões |
| `/incursao status` | Estado da run: linha, sala, quem já rolou |
| `/incursao buffs` | A legenda dos emoji que o grupo tem **agora**: o que cada um faz e em quem está |
| `/incursao substituir <jogador> [acao] [alvo]` | Age no lugar de quem travou o combate, com o acordo da maioria dos outros |
| `/incursao desistir` | Propõe abandonar a run (precisa de maioria) |
| `/incursao encerrar <pagar> <devolver_vaga>` | (admin) Encerra a run do canal, pagando ou não as salas vencidas |
| `/incursao recarregar` | (admin) Relê os JSON de incursão do disco |
| `/incursao enviar <arquivo>` | (autores) Publica uma dungeon ou salas feitas no Estúdio; vale na hora, em todos os servidores do bot |
| `/mercado vitrine [personagem]` | A prateleira da semana: 6 equipamentos e 3 poções |
| `/mercado bolsa [personagem]` | Ouro, o que está vestido e o que está guardado |
| `/mercado comprar <item> [personagem]` | Leva um item da sua vitrine da semana |
| `/mercado equipar <personagem> <item>` | Escolha o personagem e depois um item da bolsa dele |
| `/mercado anel_do_mestre [personagem] [tirar]` | (admin) Põe ou tira o **Anel do Mestre**, para atravessar uma incursão sozinho |
| `/organizacao placar` | Pontos das quatro Organizações no servidor |
| `/organizacao extrato [organizacao] [quantidade]` | (admin) Últimos lançamentos, com o motivo de cada um |
| `/organizacao ajustar <organizacao> <pontos> <motivo>` | (admin) Lança pontos na mão, para correções |
| `/config intervalo <semanas>` | (admin) Semanas entre incursões do mesmo jogador; 0 libera geral |
| `/config autores [cargo]` | (admin) O cargo que pode usar o `/incursao enviar`; sem cargo, só quem administra |

Rolar o teste, atacar e usar habilidade são **botões** do cartão da sala e do painel do
combate, e não comandos: os comandos que só repetiam botão saíram. A tabela acima é
conferida por teste contra os comandos que o bot registra de verdade — comando novo sem
linha aqui, ou linha de comando que saiu, fica vermelho.

## Como uma run acontece

1. `/incursao entrar <tier> <incursão>` abre o recrutamento no canal, com o gancho da lore. Quem clica em **Entrar** precisa
   ter ao menos um personagem, não estar em outra run e ter cumprido o intervalo desde a
   última incursão.
2. Quem tem mais de um personagem escolhe num menu com qual entra; quem só tem um entra
   direto. O personagem fica preso àquela run: é a ficha dele que rola os testes, ataca e
   leva dano.
3. Ao chegar a 5 jogadores a run começa sozinha; quem abriu pode começar antes com **Começar**.
   Aí o bot posta a **lore de abertura** junto com o grupo — uma linha por personagem com
   tier, CA, ataque e HP, e os retratos lado a lado numa faixa só.
4. O caminho é feito de **paradas**, e nem toda parada é sala: a Média para uma vez para
   descansar e a Longa duas, sempre nos mesmos lugares (ver *O descanso*). **Descanso é
   parada a mais, não sala a menos** — a Média tem 5 salas e 6 paradas, a Longa 7 e 9.
   Cada parada de sala sorteia 3 salas do banco da Organização na hora em que abre,
   deixando de fora as que o grupo já atravessou e a de Descanso, que não é mais sorteada. Todos votam pelos botões, e a votação fecha
   assim que uma sala junta a **maioria do grupo** (3 de 5) — quem ainda não votou não
   segura o grupo. Enquanto ninguém tem maioria, a votação continua aberta, **sem prazo**:
   a run espera o tempo que precisar. Se todos votarem e der empate (2×2×1), ninguém avança
   até alguém trocar o voto.
5. Na sala, cada jogador rola uma vez pelo botão **Rolar teste**, com a melhor perícia que
   tiver entre as listadas. Quem passa contribui a margem (rolagem + mod − CD) como
   progresso; quem falha contribui 0 e sofre a consequência do tipo da sala
   (dano, debuff ou Exaustão — ver *O que a sala deixa no grupo*).
   A sala encerra quando o alvo é atingido ou quando todos rolaram.
   O cartão se reescreve a cada rolagem e **nomeia quem já rolou e quem falta** — pelo nome
   do personagem, não pelo apelido de Discord. Quem está caído sai das duas listas e da
   conta: a sala fecha quando os de pé rolarem. **O dado de cada um só aparece no fecho da
   sala**, de uma vez; durante a rolagem o cartão diz quem, não quanto.
6. Depois de todas as paradas (3, 5 ou 7 salas conforme o tamanho, mais os descansos do
   caminho), o grupo enfrenta o Objetivo,
   que é sempre um combate. O desfecho vem em dois embeds: um com a vitória, como o grupo
   saiu, os MEs e os pontos de Organização, e outro com a **lore de fecho** — o epílogo só
   existe se o grupo voltar vivo.

Em sala de **Combate**, cada personagem de pé ataca uma vez por rodada (d20 + bônus de
ataque contra a CA do alvo; acertou, rola o dano da arma), e **cada inimigo de pé** ataca
um alvo sorteado entre os personagens em pé. Quem chega a 0 HP fica fora do resto daquele
combate.

**Iniciativa.** Quando o combate começa, todo mundo rola **1d20 + modificador de Destreza**
— personagens e criaturas. Como a ficha não tem atributos, o modificador de Destreza é o
**save de DES**: o do personagem sai da classe (maior se DES for um dos saves fortes dela),
o da criatura vem da coluna `saves` da planilha (sem ele, o padrão provisório de ataque − 3).
Empate vai para o maior modificador, e depois para a sorte. A ordem vale o combate inteiro e
fica gravada: um restart não rola de novo.

As ações saem **uma de cada vez, na ordem da iniciativa**. O painel chama todo mundo, e cada
um escolhe ataque ou habilidade quando quiser: se ainda não é a vez dele, a ação **fica
guardada** e sai sozinha quando a vez chegar (se o alvo escolhido tiver caído até lá, vai no
próximo inimigo de pé). A criatura age sozinha quando chega a vez dela. A fila só para em
quem ainda não escolheu nada; passando do último, a rodada vira e recomeça do topo — então
uma criatura com iniciativa maior que a do grupo age antes de alguém clicar. O painel mostra
a ordem com ▶️ na vez atual, ✅ em quem já passou e ⏳ em quem já deixou a ação guardada.

Quem tem **Multiattack** (tier 3 de Bárbaro, Guerreiro, Monge, Patrulheiro e Paladino) bate duas
vezes por clique: o turno inteiro sai de uma vez, e se o alvo cair no meio o segundo golpe
vai para o próximo inimigo de pé. O painel mostra os dois na mesma linha de log.

Uma sala pode ter **até 6 criaturas**. Com mais de uma de pé, o botão **Atacar** vira um
menu de alvos com o HP de cada uma; sobrando só uma, o botão volta. Cada criatura tem HP
próprio, e a sala só é superada quando a última cai — derrubar uma não encerra nada. Bater
em quem já caiu não gasta o turno: o bot avisa e você escolhe outro alvo. É aqui que um
bando pesa de verdade: cinco lobos batem cinco vezes por rodada.

Cada personagem age **uma vez por rodada: ou ataca, ou usa uma habilidade, ou bebe uma
poção**, nunca dois. Quem já escolheu recebe o aviso dizendo com o que gastou o turno, e o
menu ✨ Habilidade nem abre. Reações (*Relentless*, os socorros de teste) não contam: disparam
sozinhas, fora do turno.

### As poções

O painel tem um terceiro botão, **⚗️ Poção**, que abre em privado o que a bolsa daquele
personagem tem. Comprar é no mercado, fora da incursão; beber é aqui, no combate.

A prateleira de poções tem **3 vagas**: a **Poção de Vida Menor** (30% do HP máximo) e a
**Poção de Vida** (50%) estão sempre em cartaz, e a terceira é sorteada por semana e por
personagem, entre 48 — Aceleração, Resistência, Dano, Mana e uma para cada um dos 12 buffs
da tabela, todas em três níveis. Cabem **3 de cada tipo** na bolsa, e o que sobra de uma
incursão fica para a próxima.

**Beber gasta a ação da rodada**, com uma exceção: a **Poção da Aceleração** não custa a
ação — bebe e ataca no mesmo turno, e ganha +X golpes por rodada por 3 turnos. É disso que
ela vive, e é por isso que o menu dela continua aberto para quem já atacou.

Duas regras que a mesa vai sentir: beber a segunda poção da mesma família **renova** a
primeira em vez de somar (três Acelerações de graça no mesmo turno dariam +6 golpes), e a
poção escolhida **sai da bolsa na hora da escolha e volta se você perder a vez** — cair ou
ser atordoado antes do seu turno não queima o item.

A **Poção de Resistência X** corta `2X` de cada golpe recebido, **depois** da redução por
fração (a do *Rage*) — e esse corte pode zerar o golpe, que é o que a faz valer contra sala
de muitas mordidas pequenas. A **Poção de Mana X** devolve um uso **já gasto** de uma
habilidade daquele tier, escolhida por quem bebe; sem nada gasto, ela não é bebida.

Detalhe de preço e catálogo em [docs/mecanicas/mercado.md](docs/mecanicas/mercado.md).

### O Anel do Mestre

Ferramenta de mesa, e não conteúdo: serve para **atravessar uma incursão sozinho** e ver as
telas, as salas e o chefe funcionando sem juntar cinco pessoas. Chega por
`/mercado anel_do_mestre`, que é admin, e sai por `tirar:True` — essa é a única porta dele.

**Ele não está à venda, e não é uma checagem que garante isso.** O bolo do sorteio da
vitrine sai de `itens.CATALOGO` e `esta_na_vitrine` é quem autoriza a compra; o anel vive em
`itens.SEM_VITRINE`, fora do catálogo, e isso fecha as duas portas sozinho. Um teste varre
6.000 vagas de prateleira conferindo que ele não aparece em nenhuma.

Depois de vestido ele é equipamento como qualquer outro — a ficha, o painel e o combate não
sabem que ele é especial. Por isso ele também **fura o domínio dos slots** de propósito (CA,
acerto e teste de perícia no mesmo anel), o que nenhuma peça comprável pode fazer: a
contenção de slot existe para a economia do mercado, e o que não é vendido não disputa nada.

Os números são escandalosos porque a pergunta que ele responde é *"o fluxo funciona?"*, e
não *"o combate é justo?"*: +10 de CA, +10 de acerto, 4 golpes por rodada, +15 de dano,
crítico em 15, **+35 em teste de perícia**, +15 em todo save, e vida temporária de 20 por
tier ao abrir cada combate. O +35 não é ao acaso — sozinho não há com quem dividir o
progresso, e a sala mais dura pede 10 contra CD 26 no tier 6, então até o 1 natural tem de
passar.

Não há chave de HP no vocabulário de efeitos (o HP sai da tabela da classe), então a
sobrevivência vem por outro caminho: CA alta para quase não ser acertado, e vida temporária
para abrir cada combate e repor a cada inimigo derrubado.

`tools/medir_anel_do_gm.py` mede se isso basta, com o motor de verdade e o grupo de um:
**100% das salas de teste** em todo tier (com +13 de folga no 1 natural) e **100% de vitória
em todos os nove chefes escritos**, em 1,5 a 5,9 rodadas, na medição anterior.
O comando atual usa os resolvedores do cog, incluindo a vida temporária por
inimigo derrubado; execute-o novamente para medir a versão atual.
Quem está caído ou atordoado quando a vez chega perde a vez; se tinha guardado uma
habilidade, ela não sai e **o uso volta**.

Mas **a vez perdida no chão não é gasta**: se alguém levantar o personagem ainda na mesma
rodada, ele age — na hora, fora da ordem, porque a fila já passou por ele e devolver o
ponteiro faria a criatura entre os dois agir duas vezes. Antes a cura o devolvia ao
combate sem devolver a rodada: ele clicava, lia *"sai quando a iniciativa chegar em você"*
— uma promessa que a fila não podia mais cumprir — e a ação era descartada na virada,
levando dentro dela o uso da habilidade ou a poção.

O cartão que fica depois do descanso leva a **Recuperação** com ele: o texto da sala e o
aviso de que as habilidades *por descanso* voltaram a ter uso. Esse campo só existia no
cartão com botões, que sai do canal quando o passo seguinte abre — então o que o descanso
devolveu sumia junto com os botões, e os usos recarregados nunca eram ditos em lugar nenhum.

**Cura levanta quem está caído** — a apontada em alguém, a que cai no grupo e a que vem
por turno —, e **voltar do chão custa 1 ponto de Exaustão**. O preço é de sair do zero,
não da cura: curar quem está de pé não cobra nada. Como a Exaustão não decai com o
combate e 5 pontos tiram o personagem da incursão, cair e voltar várias vezes é o caminho
mais rápido para ficar fora dela — segurar o aliado de pé vale mais que levantá-lo depois.

O canal fica com **um cartão só, o do momento**: a votação some quando o grupo entra na
sala — junto com o "voto registrado" que cada um recebeu —, a sala some quando a próxima
votação abre, e o resumo privado de cada golpe e a marcação da rodada somem quando a rodada
seguinte começa. O resumo privado da **rolagem de sala** — o que diz quanto você tirou e,
na armadilha, quanto de dano custou — sai junto com a sala, quando o grupo anda. O caminho inteiro volta no fim,
no campo **Caminho** do desfecho — é lá que se vê por onde o grupo passou.

O bot **marca os jogadores** na hora de agir — quando a votação abre, quando a sala pede
rolagem, quando o combate começa e a cada rodada nova. A chamada da rodada vai numa linha
de texto própria, porque o painel é editado no lugar e edição não notifica ninguém.

O combate inteiro acontece **numa mensagem só**: o painel mostra o HP de cada inimigo, o HP
de cada personagem, a ordem da iniciativa, o log da rodada em andamento e o da que acabou, e
o botão (ou menu) de atacar, e é reescrito a cada ação em vez de empilhar mensagens novas.
O log fica em memória: um restart no meio do combate perde o log, não o combate. Sala de combate também não posta descrição
antes do painel — ele já traz tudo. Um confronto de dez rodadas ocupa o mesmo espaço no
canal que um de duas.

O **20 natural** acerta por mais alta que seja a CA e é crítico: os dados de dano são
rolados em dobro, com o modificador entrando uma vez só (2d6+3 vira 4d6+3). O **1 natural**
erra por maior que seja o bônus. Os dois aparecem marcados no log da rodada — 💥 no crítico
e 💢 no erro crítico — e valem tanto para o grupo quanto para os inimigos. A última criatura
cair supera a sala; o grupo inteiro cair encerra a run em fracasso. A sala de **Descanso** cura
metade do HP máximo de quem está machucado, devolve os caídos com metade e deixa o grupo
limpar uma condição.

A run é assíncrona: o estado vive no banco, então o grupo pode levar dias e o bot pode
reiniciar no meio — os botões das mensagens abertas voltam a funcionar sozinhos.

Isso vale também para o **fecho de um combate que parou no meio**: o bot reiniciou entre o
último golpe e a parada seguinte, ou o Discord recusou o cartão da votação. A run ficava em
`em_sala` com o inimigo no chão e o painel sem botões, e nem um restart a soltava. Agora, ao
subir, o bot procura combate decidido em run que não andou e termina o fecho; sem restart, o
próximo clique no combate faz o mesmo. Refazer o fecho é seguro: pontos e ouro têm chave, e o
decaimento das condições é reivindicado por combate, então ninguém perde dois stacks por um.
Os cartões que só avisam (o resumo do combate, as condições que passaram, quem saiu da
incursão) também deixaram de poder parar a run: recusado, o aviso vai para o log e o grupo
segue.

Quando o bot quebra no meio de um clique, o jogador fica sabendo: comando ou botão, a
interação fecha com um aviso privado, em vez de "o aplicativo não respondeu" ou de um
"pensando…" pendurado para sempre. O erro inteiro continua indo para o log.

**Para testar à vontade**, rode `/config intervalo 0` uma vez: sem isso, quem entra numa run
fica bloqueado até a virada da semana assim que ela começa. Para recomeçar, encerre a run
atual com `/incursao desistir` (precisa da maioria do grupo) e abra outra com `/incursao entrar`.

## Quando alguém trava o combate

O combate anda por iniciativa, e a fila **para** no primeiro jogador que ainda
não escolheu. Quem fecha o Discord no meio de um combate parava o grupo inteiro,
sem saída.

Passados **15 minutos** sem ele agir, outro jogador propõe uma ação no lugar
dele com `/incursao substituir`, e a **maioria dos outros** fecha — o grupo de
pé menos o ausente, que não vota sobre a própria vez. Com cinco de pé e um
sumido, são três dos quatro restantes. O comando é o voto: quem chama primeiro
propõe e já concorda, e os outros chamam de novo, só com o `jogador`, para
concordar.

Três regras que vale saber de cor:

- **Poção não entra.** O grupo pode atacar e pode usar uma habilidade do
  ausente. A poção foi comprada com o ouro dele e sai da bolsa para nunca
  voltar; uso de habilidade volta no descanso.
- **A espera é por ausência, não por rodada.** Quem sumiu custa 15 minutos ao
  grupo uma vez. Da segunda rodada em diante, enquanto continuar sumido, a
  proposta sai na hora. Ele aparecer e agir devolve a espera: a próxima
  ausência custa os 15 minutos de novo.
- **O clique dele cancela tudo.** Enquanto a votação corre, o ausente pode agir
  pelo painel; a ação dele vale e a proposta morre. Quem voltou voltou ao
  controle.

## Encerrar uma incursão na mão

O `/incursao desistir` é do grupo e precisa de maioria. Quando não há grupo para
votar — a sessão morreu, a run ficou presa, ela foi aberta por engano — quem
administra usa `/incursao encerrar`, e responde duas perguntas obrigatórias:

- **`pagar`** — `sim` deixa o ouro das salas vencidas e os pontos de
  participação; `não` encerra sem nada, e a run sai como se não tivesse
  acontecido.
- **`devolver_vaga`** — `sim` devolve a semana ao grupo, que pode entrar em
  outra incursão hoje; `não` mantém a semana gasta, porque valeu como incursão
  jogada.

As duas não andam juntas de propósito: pagar o que o grupo jogou e ainda assim
não cobrar a semana é o caso de uma run que travou por culpa do bot. Nenhuma
tem padrão — a ação não tem volta, e cada uma move ouro ou a semana de cinco
pessoas.

## O que a sala deixa no grupo

Passar ou falhar num teste não muda só o progresso: cada tipo de sala cobra e paga de um
jeito diferente. O catálogo é transcrição direta da planilha *Incursões — Buffs/Debuffs*:
cada linha dela é um **par espelhado** (Benção/Perdição, Coragem/Medo, Vigor/Debilidade…).
Ele vive em `src/condicoes.py`, e quem decide o que cada sala faz é
`src/consequencias.py` — os dois são módulos puros, sem Discord nem banco. A planilha de
origem (*Incursões — Buffs/Debuffs*) nunca foi importada: o catálogo é código, e os 25
valores dela estão transcritos em `src/condicoes.py` com a nota de onde cada um saiu.
`test_condicoes.py` confere essa transcrição linha por linha, então a planilha não precisa
viver no repositório para a conta ficar presa.

| Sala | O grupo venceu | O grupo perdeu |
| --- | --- | --- |
| **Armadilha** | desarmada, ninguém se machuca | **Dano** (-20% do HP) + um debuff de Armadilha |
| **Evento** | um **prêmio** para o grupo | um debuff de Evento ou um ponto de **Exaustão** |
| **Tesouro** | o texto de recompensa da sala | nada — e os **Mímicos** acordam |
| **Descanso** | cura metade do HP e cada um tira **uma** condição; não é sorteado nem votado | — |
| **Combate** | **o dobro do ouro** de uma sala, no fecho da run | o combate perdido encerra a run |

A sala de **Combate** paga dobrado porque é a única que cobra HP, e o HP não volta entre
salas: enquanto ela pagava igual à de Tesouro, desviar do combate era sempre a jogada
certa — e era isso que a mesa fazia, de propósito, para chegar inteira ao objetivo.

**A sala é do grupo, nos dois sentidos.** O que decide é o desfecho dela, não a rolagem de
cada um: vencida, não castiga ninguém — nem quem rolou mal; perdida, castiga **todos que a
encararam** — inclusive quem rolou bem. O dado de cada um decide o **progresso** da sala; o
desfecho é do grupo. E é **um sorteio só** para todos: é uma armadilha que disparou, não
cinco. O dano continua por cabeça, porque é porcentagem do máximo de cada um.

Quem encarou a sala é quem **rolou** nela. Uma sala só se perde quando todos os de pé
rolaram — é a única forma de uma sala perdida fechar —, e quem está caído não encarou nada.

**A CD da Armadilha sai 3 mais fácil** do que a escrita na planilha. Passar nela não dá
nada — só evita o dano e o debuff —, então sem desconto ela nunca competiria na votação.
A planilha de conteúdo continua guardando a CD como foi escrita; o desconto é regra do bot.

### Os debuffs

Os valores são **o que um stack faz**, e são fixos: não escalam por tier.

| Debuff | O que faz | Vem de |
| --- | --- | --- |
| 🩸 **Deterioração** | -10% do HP máximo | Armadilha |
| 💀 **Perdição** | -1 em ataques e saves | Armadilha |
| 💫 **Perturbação** | -1 nos testes de perícia | Armadilha |
| 😨 **Medo** | -2 em todo save | Armadilha |
| 🤢 **Envenenado** | -1 nos ataques e nos testes | Armadilha |
| 💔 **Debilidade** | -10% de tudo que recebe de cura | Armadilha |
| 🐌 **Letargia** | -2 de iniciativa | Armadilha |
| 🥀 **Fraqueza** | -2 em Atletismo | Evento |
| 🤡 **Tolice** | -2 em Arcanismo, História, Investigação, Natureza e Religião | Evento |
| 🦥 **Moleza** | -2 em Acrobacia, Prestidigitação e Furtividade | Evento |
| 🙃 **Introversão** | -2 em Enganação, Intimidação, Atuação e Persuasão | Evento |
| 🌫️ **Insensatez** | -2 em Intuição, Medicina, Percepção e Sobrevivência | Evento |
| 🫩 **Exaustão** | -2 nos ataques, -2 nos testes e -5 de iniciativa | Evento, Armadilha, criatura, **e voltar do chão** |

### Os buffs

Um para cada debuff, com o sinal trocado. O Evento vencido sorteia entre eles.

| Buff | O que faz | Espelha |
| --- | --- | --- |
| 💚 **Sustento** | +10% do HP máximo | Deterioração |
| ✨ **Benção** | +1 em ataques e saves | Perdição |
| 🧭 **Orientação** | +1 nos testes de perícia | Perturbação |
| 🦁 **Coragem** | +2 em todo save | Medo |
| 💧 **Purificado** | +1 nos ataques e nos testes | Envenenado |
| 🌿 **Vigor** | +10% de tudo que recebe de cura | Debilidade |
| ⚡ **Rapidez** | +2 de iniciativa | Letargia |
| 💪 **Potência** | +2 em Atletismo | Fraqueza |
| 📖 **Esperteza** | +2 no grupo de Arcanismo | Tolice |
| 💨 **Pressa** | +2 no grupo de Acrobacia | Moleza |
| 💬 **Sociável** | +2 no grupo de Enganação | Introversão |
| 👀 **Prudência** | +2 no grupo de Intuição | Insensatez |

Os cinco grupos de perícia cobrem 17 das 18 perícias — só *Adestrar Animais* fica fora.

### Prazo: decai 1 stack por combate

**Tudo empilha e tudo decai**: cada condição perde 1 stack quando um combate acaba, e sai
quando chega a zero. Pegar Medo três vezes dá -6 em saves, e são três combates para passar.

A **Exaustão é a exceção**: ela não decai. Fica até o fim da incursão, e só sai no
**descanso** (ou por uma habilidade que diga isso).

### Quem sai da incursão

Só duas condições tiram o personagem, e cada uma no teto dela:

| Condição | Teto | Por quê |
| --- | --- | --- |
| 🩸 **Deterioração** | 10 stacks | 10 × -10% = **-100% do HP máximo** |
| 🫩 **Exaustão** | 5 pontos | é a regra escrita da Exaustão |

As outras **não têm teto** — empilham livremente, porque decaem sozinhas e não disparam
nada. Buff nunca tira ninguém. Esvaziando o grupo, a run termina em fracasso.

### Como as penalidades entram na conta

**São camada própria**, aplicada por cima do que a classe já deu. Não passam por
`habilidades.juntar`, que consolida com `max()` porque duas passivas da mesma classe nunca
somam — um `-2` seria engolido por esse `max`.

Buff e debuff do mesmo par **se cancelam no mesmo número**: Medo ×3 com Coragem ×2 fecha
em -2 de save. O HP máximo e a cura recebida somam os percentuais dos dois lados, e a cura
nunca fica negativa.

**O debuff de perícia muda qual perícia a sala usa**: com Tolice valendo em Arcanismo, a
sala que aceita Arcanismo ou Percepção passa a sair em Percepção. O desconto entra na
escolha, não só na conta — e a Esperteza reverte isso.

### Onde o grupo vê isso

Em toda frase que fala de efeito, quem é nomeado é o **personagem**, e não o apelido do
Discord: a condição é da ficha, e quem joga com duas não se reconhece pela conta. O apelido
serve para **marcar** alguém na hora de agir, que é outra coisa.

No **resultado da sala**, a benção ou a maldição que acabou de entrar ganha **campo
próprio**, com o ícone e o nome no título e, dentro:

- o que **um stack** faz, que é como a planilha escreve;
- **quem ficou com quanto** — o stack é por cabeça, e quem já carregava a mesma condição
  sai com mais que os outros;
- o **total já multiplicado** de quem empilhou (`Em ×2 isso vale -4 em saves`), para
  ninguém fazer a conta de cabeça no meio da sala;
- o **prazo** (decai 1 stack por combate), que é a regra que o jogador não tem como
  adivinhar — a Exaustão não leva essa linha porque o texto dela já diz que só sai no
  descanso;
- um ⚠️ nomeando quem está a **um ponto do teto**, que é quem vai ser tirado da incursão
  na próxima.

Depois disso, no **painel de combate**, ao lado do HP de cada um, só com os ícones
(`😨×2`). Em **`/incursao status`**, com o nome e a contagem de cada condição. E na hora em
que a condição decai, numa linha no canal — penalidade invisível é penalidade que a mesa
não entende.

E quando o ícone sozinho não basta, **`/incursao buffs`** é a legenda do que está aceso
naquele momento: cada emoji, o que ele cobra e quem o tem. Agrupado por **emoji**, e não
por pessoa, porque é essa a pergunta — procurar por pessoa obriga a achar primeiro de quem
é a linha, que é justamente o que quem pergunta não sabe. Só entra o que está na tela: o
catálogo inteiro não responde nada.

### As marcas do combate, e por que não repetem condição

Ao lado do HP, o painel acende o que está **ligado** naquele personagem: `🛡️` o dano que
chega está sendo cortado, `🎯` os ataques dele saem com vantagem, `💠` CA a mais ou cura a
cada turno, `❗` alguma habilidade ligada está puxando a atenção dos inimigos. E os dois
estados: `⚰️` caído (`☠️` quando é criatura, que não volta) e `😵` atordoado.

Nenhuma dessas marcas pode repetir ícone de condição, porque as duas famílias dividem a
**mesma linha**. Três repetiam — `✨` era Benção e era Abençoado, `🩸` era Deterioração e
era ameaça, `💫` era Perturbação e era atordoado — e o jogador lia a coisa errada sem ter
como saber: um `✨` prometia +1 em ataques quando era CA. Quem cedeu foram as **marcas**,
não as condições: as condições são o vocabulário da planilha, que a mesa já decorou. Há
teste guardando a regra.

### O prêmio do Evento

Sorteado entre os **12 buffs**, mais duas linhas que não viram condição porque acontecem na
hora. Só entram no sorteio as que fazem diferença: o bot não oferece Graça a um grupo limpo
nem Cura a um grupo inteiro.

- **Cura** — +20% do HP máximo no personagem com menos vida do grupo
- **Graça** — tira um debuff de alguém do grupo, sorteado entre todos (cada stack dela pode
  tirar de outro personagem ou outro debuff, então o sorteio é sem reposição)
- **qualquer um dos 12 buffs** — 1 stack para o **grupo inteiro**; é o piso do Evento

### O descanso

O descanso é **parada fixa do caminho**, pelo tamanho da incursão, e não sala sorteada:

| Tamanho | Paradas | Onde o grupo descansa |
|---|---|---|
| Curta | 3 | em lugar nenhum |
| Média | 6 | a 4ª parada — depois da terceira sala |
| Longa | 9 | a 4ª parada, e a 8ª — depois da sexta sala, a **Última Vigília** |

Ele chega **sem votação**. Era sala como qualquer outra, com três opções para o grupo
escolher; só que as três eram a mesma coisa, e escolher entre três cópias de uma coisa não
é escolher. Agora a parada abre direto no descanso.

Cura metade do HP máximo (não mais tudo) e deixa **cada personagem** limpar **uma** coisa
sua: 1 stack de um debuff, ou 1 ponto de Exaustão. É uma limpeza por pessoa, não uma para
o grupo — e é a única saída da Exaustão.

Os botões são a união do que o grupo carrega, porque a mensagem é uma só — cada clique age
sobre as condições de **quem clicou**. Clicar numa categoria que você não carrega não gasta
a sua escolha: o bot avisa e você escolhe outra. **Seguir** existe para quem carrega algo e
prefere não gastar.

A sala fecha quando todos escolheram, do mesmo jeito que a sala de teste fecha quando todos
rolaram — e **quem não carrega nada entra já marcado**, então um grupo limpo atravessa o
descanso sem clique nenhum. Quem caiu continua voltando com metade do HP. O estado vive em
`run_descansos`, então um restart devolve os botões a quem ainda falta.

### A Última Vigília

A segunda parada de descanso da Longa, depois da sexta sala, não é o descanso de sempre.
Falta uma sala para o objetivo, e aqui há o que decidir: o grupo escolhe entre **3 trocas**
sorteadas de um catálogo de 6, e a **maioria vale para todos** — essa é votada, como uma
sala, porque as três opções fazem coisas diferentes.

| Troca | Cura | O preço |
|---|---|---|
| Recuperar o fôlego | 30% do HP máximo | nada |
| Forçar a marcha | 40% | 1 ponto de Exaustão em cada um |
| Queimar as reservas | 50% | 2 pontos de Exaustão em cada um |
| Lavar as feridas | 10% | — e tira **todo debuff** do grupo |
| Revirar o lugar | 15% | — e o grupo leva o ouro de **uma sala** |
| Velar os mortos | não cura ninguém | — e o grupo inteiro sai com **um buff** |

A moeda cara é a **Exaustão**: ela não decai com o combate, só sai no descanso normal — e o
normal já passou, lá na quarta parada. Quem chega à vigília com três pontos e vota em
*queimar as reservas* sai da incursão ali mesmo, com o objetivo a uma sala de distância. O
ouro da run continua dele: ele jogou até aqui.

A vigília **conta como descanso** para as habilidades *por descanso*, e **não** conta como
sala superada — descansar não é vencer nada, e o ouro das salas é por sala vencida. As três
trocas da mesa saem de uma semente `run:parada`, então reabrir o cartão mostra as mesmas
três: a mesa não muda debaixo de quem está decidindo.

### O Mímico do baú

Falhar num Tesouro **sempre** acorda o que fingia ser um baú — já foi um sorteio de 35%, e
saiu porque era a única falha do caminho que podia não custar nada —, e aí a sala vira
combate no mesmo passo em vez de devolver o grupo à votação. Os números vêm do bestiário e
ficam gravados em `run_inimigos`, então a emboscada se remonta sozinha depois de um
restart — ela não precisa existir no banco de salas.

**A emboscada tem uma linha por tier** (`consequencias.A_EMBOSCADA`): 2 Mímicos no tier 1, e
do tier 2 para cima eles vêm acompanhados, porque o Mímico é CR 2 e satura. Quem dá o peso é
quem morava com o baú: a Armadura Animada e o Horror Elmado, que estavam no canto; o Xorn, que
come metal e pedra preciosa; e o Golem de Argila, guardião de câmara. O Tesouro que virou emboscada continua pagando como Tesouro:
a emboscada é castigo por falhar, e pagar dobrado por ela seria pagar pelo erro.

**Os itens não entram no bot.** Tesouro vencido anuncia o que caiu no texto da sala; quem
guarda poções, itens de carga e material de craft é a planilha do grupo, como já acontece
com os MEs.

### O caminho, no fecho de qualquer run

O resumo marca cada sala com **✅ ou ❌** — se o grupo passou nela ou não. Mostrava a
*dificuldade*, que é a CD escrita no banco: número de quem monta a sala, não de quem a
jogou. Quem lê o fecho quer saber **onde o grupo se deu mal**.

### O cartão da desistência

O fecho de uma run abandonada diz o preço **na descrição**, e não num campo próprio:
*"Sai sem os 15 MEs por participante e sem os 200 de ouro do fecho, que dependiam de
concluir. O que as salas pagaram, o grupo leva."*

Não diz **quantos votaram**: desistir precisa da maioria, e o cartão é o desfecho, não a
ata — o número do voto interessava enquanto a votação estava aberta.

E o rodapé cita a Organização com o artigo certo, pela tabela
`incursoes.ARTIGO_DA_ORGANIZACAO`: *"a Aliança"*, *"as Sentinelas"*, *"o Vórtice"*. Ela
entra como **complemento** (`A notícia chega até...`) e não como sujeito, porque assim uma
chamada resolve o artigo e some a concordância do verbo — *"as Sentinelas ficam"* contra
*"a Guilda fica"*.

## Avisos no canal

Mexer numa ficha aparece para o grupo: registrar um personagem posta a ficha no canal, e
subir de tier, voltar de tier ou trocar as proficiências posta uma linha dizendo o
que mudou. Apagar um personagem também avisa. Só a consulta é privada — `/ficha ver` e
`/ficha listar` continuam visíveis apenas para quem pediu.

`/help` monta a lista a partir da própria árvore de comandos do bot, então nunca fica
desatualizada. `/help ficha` filtra por grupo ou por comando.

## Personagens

O personagem é **a classe**: ninguém digita atributo nem número de combate. `/ficha registrar
<nome> <classe>` cria no **tier 1**, abre o menu de proficiências que aquela classe concede
e pronto — HP, CA, acerto, dano e os bônus de perícia saem da tabela da classe no tier atual
(`src/classes.py`).

`/ficha ver` é **só da sua ficha** — conferir a de outro jogador é `/ficha conferir`, que é
admin e responde em privado: é ferramenta de conferência, não de publicação. Ela mostra na
linha de **Combate** o HP, a CA, o acerto, o dano e a **iniciativa**,
que é o save de DES mais o que o equipamento e as passivas somam — a mesma conta que o
combate vai rolar. Ela ficava invisível: dá para comprar botas de `+5 de iniciativa` no
mercado e nunca ver o número mudar.

A ficha anda **de tier em tier**: dentro de um tier nada muda, então não existe meio passo.
`/ficha upar` sobe um tier, até o **6**, dizendo o que mudou e abrindo na hora a decisão que
o tier novo trouxer. `/ficha voltar` desce um, para quem upou sem querer — e esquece as
decisões do tier perdido, que o jogador refaz ao subir de novo.

Por isso nada disso fica gravado na ficha: o bot guarda classe, tier, proficiências,
expertises e retrato, e deriva o resto na leitura. Uma ficha nunca fica desatualizada em
relação à tabela — mudar um número em `classes.py` muda todo mundo daquela classe.

**A ficha que está em jogo não muda.** É o outro lado de derivar na leitura: o combate lê a
ficha a cada golpe, então um `/ficha upar` no meio da incursão valeria na mesma hora — e o
tier só é conferido na entrada. `upar`, `voltar` e `alterar` recusam o personagem que está
numa run viva, do recrutamento ao fim, e a recusa vale também no menu que já estava aberto
quando ele entrou. A trava é do **personagem**, não do jogador: a ficha que ficou em casa
sobe quando ele quiser. O mercado já fechava durante a incursão pelo mesmo motivo.

**As 14 classes têm tabela e jogam**: Artífice, Bárbaro, Bardo, Bruxo, Clérigo, Druida,
Feiticeiro, Guerreiro, Ladino, Mago, Monge, Paladino, Patrulheiro e Xamã. Os números e as
habilidades de cada uma, tier por tier, estão em [docs/FICHAS.md](docs/FICHAS.md), que é
gerado de `src/classes.py` e `src/habilidades.py` — é ele, e não este README, a lista
que acompanha o código.

### Habilidades

Cada tier traz uma ou duas habilidades (`src/habilidades.py`), listadas em `/ficha ver` com
um ícone que diz o que o bot faz com elas:

| Ícone | Tipo | Estado |
| --- | --- | --- |
| ⚙️ | passiva | já vale sozinha, sem ninguém pedir — inclusive a opção escolhida num tier |
| ⚡ | ativa | o jogador aciona pelo botão ✨ Habilidade do painel |

A **escolha** de um tier não aparece como item próprio: ela não é habilidade, é a
pergunta. O que entra na lista é o que foi escolhido — a magia, a metamagia, o estilo.

**Todas as habilidades do catálogo já valem.** As passivas entram como número na ficha
e no combate; quando duas versões da mesma passiva coexistem, vale a mais forte — o
Reliable Talent do tier 5 substitui o do tier 1, não soma.

**As ativas** têm botão: no painel de combate aparece **✨ Habilidade** ao lado de Atacar.
O menu mostra só o que o personagem pode usar naquele momento, com quantos usos restam;
quem precisa de alvo (um inimigo, três inimigos, um aliado) recebe um segundo menu antes
de gastar o uso. Usar uma delas em combate **é o turno** daquela rodada, no lugar do
ataque. O que cada uma faz está em [docs/FICHAS.md](docs/FICHAS.md); as regras de cada
família — cura, golpe, efeito com prazo, vida temporária, reação, condição no alvo — em
[docs/mecanicas/habilidades.md](docs/mecanicas/habilidades.md).

**O que vale "ao abrir o combate"** — a cura do bichinho do Druida e o Escudo Arcano do
Mago — acontece **uma vez, quando o combate abre**, e é gravado no banco. As duas moravam
no remontador de estado, que roda a cada clique e a cada redesenho do painel: a cura era
recolocada em cima do HP gravado toda vez (o druida tinha +9 permanente que voltava depois
de cada golpe recebido) e o THP do Mago somava a cada leitura, porque `ganhar_thp` soma em
vez de substituir. E a cura do bichinho é do **grupo**, não só de quem tem a habilidade.

**Vida temporária (THP)** absorve o dano antes do HP e não empilha — vale sempre a maior,
como em 5e. Some quando um combate novo começa, e aparece no painel como `30/40 +7 THP`.
A *Convocação totêmica* do Xamã se apoia nela: com 18+ no d20 ele ganha 2 THP, e **enquanto
ele tiver THP o grupo inteiro leva +1 em acerto e dano** (+2 e +3 no tier 5). *Relentless*
é uma **reação**: quando o Bárbaro cairia a 0 HP, ele fica com 1 e ganha 1d12+7 de THP,
uma vez por combate.

**Reações não aparecem no menu** — disparam sozinhas no gatilho, porque acontecem no turno do
inimigo, quando ninguém está clicando. O *Relentless* do Bárbaro segura a queda; os
socorros de teste (*Sobrevivente*, *Líder Sagrado*, *Flash of Genius*, *Dark One's Own
Luck*, *Presságio* e a *Inspiração Bárdica*) entram quando alguém falha a rolagem da sala,
e só disparam se o bônus fizer passar — não se queima o uso para encurtar uma falha.

O *Uncanny Dodge*, que cortava pela metade o golpe pesado, continua escrito no catálogo
mas **não é de ninguém**: o rework do Ladino o tirou do tier 3 para abrir lugar para a
Furtividade. Ele e o *Reliable Talent +* ficam em `habilidades.SEM_DONO`, prontos para
voltar num tier novo ou em outra classe.

*Stunning Strike* é a primeira **condição**: o Monge escolhe a habilidade na hora de bater e,
se acertar, o inimigo perde a próxima vez dele — ainda nesta rodada, se ele vem depois na
iniciativa, ou na seguinte, se já agiu. Se errar, **o uso volta** — o documento
pede exatamente isso. E *Martial Arts* soma +1 de acerto a cada golpe certeiro, até +2, já
valendo dentro do próprio turno: com multiataque, o segundo golpe usa o bônus que o primeiro
acabou de render. Errar zera a sequência.

**Efeito com prazo** dura N turnos e conta sozinho: o bot guarda até que rodada ele vale e o
apaga quando a rodada vira. Dá para reduzir dano recebido (Rage), rolar com **vantagem** —
dois d20, fica o melhor —, somar CA e dano, curar uma fração por turno (Avatar da Luz) ou
marcar **um inimigo específico** para levar dano extra só dele (Marca do Caçador, Caçador
Supremo). No painel, quem está sob efeito aparece com 🛡️ (dano reduzido), 🎯 (vantagem) ou
💠 (CA a mais ou cura por turno), e o inimigo marcado leva 🎯 no nome.

Golpe de habilidade toma o turno, no lugar do ataque. A cura levanta quem caiu, e voltar do
chão custa 1 ponto de Exaustão — a regra inteira está em *Cura levanta quem está caído*, mais
acima.

**Ligar um efeito com prazo não custa mais a rodada** quando a ação declara `acoes`: a
habilidade liga o efeito e **ataca na mesma rodada, já com ele valendo**. É o caso da
*Rage* e das duas marcas do Patrulheiro — antes era um turno inteiro parado para ligar um
buff de 3 turnos, e na prática o buff rendia dois. O `acoes` dá o turno INTEIRO de golpes de
quem usa, e não um golpe: com Multiataque, um golpe só faria a habilidade sair pior que
atacar, que é como ela deixa de ser usada. As outras ativas com prazo (como *Haste*,
*Avatar da Luz*, *Invisibility* e *Fly*) continuam custando o turno.

**A Marca Fatal do Ladino é uma chave, e não um prazo.** Ela era passiva — ele marcava
desde o primeiro golpe, sem decidir nada. Agora é **ativa, 1x por combate**: dá um ataque
que já marca e, dali em diante, **todo acerto dele marca**. A terceira marca explode na
hora, sem rolar acerto, por 3× o dado do tier dele (1d6 no tier 2, 3d6 no 5, 4d6 no 6) — e **a
marcação se fecha com a explosão**: ela sai uma vez por combate, o ciclo não recomeça, e as
marcas que sobraram em outro inimigo saem junto, porque sem marcação aberta elas nunca
chegariam à terceira. Passar 3 turnos sem marcar o mesmo inimigo perde as marcas dele, e
marcar de novo devolve o prazo inteiro.

Quem liga a torneira é o **registro do uso**, e quem a fecha é um efeito no próprio ladino
com o prazo do combate — nenhum dos dois é número na ficha, e os dois morrem na troca de
sala. Vale olhar na mesa: em três rodadas o ladino acerta **1,8 golpe** em média, e a
explosão quer três marcas — então ela frequentemente não sai, e a janela só fecha de
verdade nos combates longos. No tier 5, a *Marca Fatal +* continua fazendo as duas coisas — o dado maior e
passar as marcas para outro inimigo quando o marcado cai antes da explosão.

**Os usos recarregam** conforme o escopo declarado: *por combate* zera a cada sala de
combate, *por descanso* zera quando o grupo passa por uma sala de Descanso, e *por incursão*
vale uma vez na run inteira. O contador vive no banco, então sobrevive a reinício do bot.

### Escolhas de tier

Boa parte dos tiers pede uma decisão do jogador, e o bot conduz: o **Fighting Style**, a
**Expertise** do Ladino, o **Primal Knowledge**, as magias e as metamagias das classes que
conjuram, o caminho do Xamã — a lista inteira, com as opções de cada uma, está em
[docs/FICHAS.md](docs/FICHAS.md).

A decisão do tier 1 é tomada **no `/ficha registrar`**, e a dos outros **no próprio
`/ficha upar`**: ele anuncia a subida no canal e abre, só para o dono, o menu da escolha. Se
houver mais de uma pendente, uma puxa a próxima até acabarem, e o tier só sobe depois da
última — fechar o menu no meio deixa o personagem no tier antigo, sem nada pela metade.
`/ficha alterar` refaz as decisões e as proficiências do tier atual, enquanto o personagem
não tiver jogado nele. A ficha mostra o que já foi decidido, e o efeito vale na hora: escolher Defensivo muda a CA que aparece no `/ficha ver` e a que o
monstro enfrenta. Expertise só oferece perícias em que o personagem tem proficiência; Primal
Knowledge só oferece as que ele ainda não tem.

Cada jogador pode ter vários personagens (até 25) e escolhe qual leva para cada incursão.
Cada um pode ter um **retrato**: `/ficha imagem <link>` guarda a URL, que aparece como
miniatura em `/ficha ver` e, na abertura da run, numa faixa com o grupo inteiro lado a lado.
Só `http://` e `https://` são aceitos — o bot guarda o link, não a imagem, então hospede
onde quiser (inclusive num anexo do próprio Discord, copiando o link da imagem).

A faixa é montada pelo bot com Pillow (`pip install -r requirements.txt`): ele baixa os
retratos na hora de começar, recorta cada um em quadrado e escreve o nome embaixo. Quem não
tem retrato entra com a inicial. Sem Pillow instalada, ou se nenhum link carregar, a run abre
igual — só sem a faixa.

**A ficha e a faixa buscam a imagem por caminhos diferentes**, e é por isso que um link pode
funcionar numa e não na outra: em `/ficha ver` quem busca é o Discord, e na faixa é o próprio
bot. Por isso o download manda User-Agent de navegador (sem ele muito site responde 403),
aceita `application/octet-stream` (quem valida de verdade é a Pillow, abrindo os bytes) e
segue redirecionamento na mão, checando cada salto — um link público não pode saltar para a
rede interna de quem hospeda. `/ficha imagem` testa o link logo depois de responder e acrescenta
o aviso, com o motivo, se o bot não conseguir baixá-lo — antes ele testava primeiro, e um site
lento estourava os 3 segundos que o Discord dá para a resposta.

O teto do retrato é de **pixels**, e não só de bytes: um PNG de uma cor só com 20.000 × 20.000
cabe em poucos KB e abre em mais de 1 GB, que é a memória inteira do servidor. Acima de
16 milhões de pixels a imagem é recusada pelo tamanho, e `/ficha imagem` diz qual era. A foto de
celular em JPEG passa por baixo do teto mesmo com 48 MP, porque o JPEG abre já encolhido. E
abrir e montar a faixa roda numa thread: no loop de eventos, isso parava o bot inteiro.
Os comandos de ficha aceitam o nome no campo `personagem`, com autocompletar; quem só tem
um personagem pode omitir. Dois personagens do mesmo jogador não podem ter o mesmo nome.

### Tier

O tier é o degrau do personagem, de **1 a 6** — é o que a ficha mostra e o que `/ficha upar`
sobe. Por baixo o bot ainda guarda um nível (1, 3, 5, 7, 9, 11), porque as tabelas de classe são
indexadas por ele, mas ninguém precisa pensar nisso. O teto é o tier 6 porque é até onde vão
as tabelas de classe; para subir o teto basta acrescentar tiers em `src/classes.py`. Cada incursão declara o tier dela na
planilha, e a regra de entrada é de mão única: **quem está no tier da incursão ou abaixo
entra; quem está acima, não**. Um personagem de tier 2 pode encarar uma incursão de tier 5 a
reboque do grupo, mas um de tier 5 não volta para varrer uma de tier 2. Incursão sem tier na
planilha fica aberta a qualquer personagem.

A regra vale nos três caminhos de entrada: `/incursao entrar`, o botão **Entrar** e o menu de
escolha de personagem — que passa a oferecer só quem cabe. Quem não tem nenhum personagem
elegível recebe o tier da incursão na recusa, e o recrutamento mostra a exigência
antes de alguém clicar.

**Os limites continuam sendo do jogador, não do personagem**: o intervalo entre incursões
vale para a pessoa (ter três personagens não dá direito a três incursões por semana), e
ninguém participa de duas runs ao mesmo tempo, nem com personagens diferentes.

### Intervalo entre incursões

A vaga é semanal e **vira na segunda-feira**, não sete dias depois da última run: quem
entrou no sábado joga de novo na segunda, e a semana do grupo inteiro começa junto.
`/config intervalo <semanas>` muda quantas semanas cada jogador espera (1 é o padrão, 0
libera geral para o playtest). A segunda-feira é contada no horário de Brasília; se o grupo
for de outro fuso, ajuste `FUSO_UTC` no `.env`. Bancos que guardavam o intervalo em dias são
convertidos sozinhos na primeira subida — 7 dias viram 1 semana.

## Perícias e expertise

O modificador de uma perícia sai da **classe**: um bônus fixo do tier, dobrado quando o
personagem tem proficiência naquela perícia (o Ladino no tier 1 tem +3, ou +5 com
proficiência), mais o bônus avulso.
**Expertise** não é mais comando: é a escolha de tier de quem a tem (Ladino nos tiers 2 e
4), e dobra o bônus de proficiência das perícias escolhidas. O bônus avulso por perícia
continua no banco (`definir_bonus_pericia`), para quando houver item mágico — hoje nenhum
comando o define.

Esse bônus entra em tudo que usa a perícia, inclusive na escolha automática de qual perícia
o personagem usa no teste da sala — um bônus alto pode fazer outra perícia virar a melhor.

## Pontos de Organização

O placar é **do servidor como um todo**, não de cada jogador: cada incursão credita a
Organização a que pertence. Uma run rende pontos em três momentos:

| Quando | Quanto | Onde se configura |
| --- | --- | --- |
| Sala secundária superada | o valor da sala | coluna `pontos_organizacao`, aba Salas |
| Objetivo cumprido | o maior bônus | campo `pontos_conclusao`, aba Incursao |
| Run levada até o fim | `PONTOS_PARTICIPACAO` (padrão 2) | `.env` |

A participação conta mesmo em derrota — o grupo tentou. Desistir não rende participação,
mas os pontos das salas já superadas ficam. Cada motivo entra no placar uma vez só: a run
guarda o lançamento, então reprocessar uma sala não infla o total.

O balanço (de onde vieram os pontos e quanto a Organização tem agora) vem junto do embed
de desfecho da run, não como mensagem separada. `/organizacao extrato` mostra o histórico,
e `/organizacao ajustar` serve para lançar na mão o que aconteceu na mesa, fora do bot.

**MEs ficam fora do bot.** O embed final mostra quanto cada participante ganhou
(`recompensa_mes` da planilha, 10 por padrão), mas quem registra isso é você, na sua
planilha do Google Sheets — o bot não guarda saldo por jogador.

## Conteúdo: bancos de sala e incursões

O conteúdo vive em dois lugares, e cada um tem sua planilha.

**O banco de salas**, um por Organização, alimenta o sorteio. As salas do meio da
dungeon saem daqui:

```bash
.venv/Scripts/python.exe tools/gerar_modelo_banco.py "Vórtice Oculto"
```

O gerador escreve em `data/planilhas/`, criando a pasta se ela não existir. Preencha o
`.xlsx` e importe:

```bash
.venv/Scripts/python.exe tools/importar_banco.py data/planilhas/banco_vortice_oculto.xlsx
```

**A pasta não é versionada**, e as planilhas são descartáveis: o que vale é o JSON que a
importação deixa em `data/bancos/` e `data/incursoes/`. Depois de importado, o conteúdo é
editado no JSON — reimportar uma planilha antiga desfaria o que mudou desde ela.

**A incursão** guarda a lore de abertura, a lore de fecho, o tamanho, o tier e a sala
final — nenhuma sala do meio:

```bash
.venv/Scripts/python.exe tools/gerar_modelo_planilha.py minha_incursao.xlsx
.venv/Scripts/python.exe tools/importar_planilha.py minha_incursao.xlsx
```

Os dois modelos já vêm preenchidos com um exemplo jogável: o banco do Vórtice Oculto
(12 salas) e *A Cripta do Vórtice*. Depois de importar, `/incursao recarregar` faz o bot
reler tudo sem reiniciar.

### O que já está escrito

As quatro Organizações têm banco, com **120 salas sorteáveis** cada um — 30 de Combate, 30 de
Armadilha, 30 de Evento e 30 de Tesouro —, mais a de Descanso. Há **15 incursões**, do tier 1 ao 5. O tier 1 tem três
entradas e o tier 2 tem quatro, uma por Organização — personagem novo não fica preso a
uma só. O tier 3 tem duas, o 4 tem quatro e o 5 tem duas. Um teste confere esta tabela
contra `data/incursoes/`: a incursão nova sem linha aqui fica vermelho.

| Incursão | Tier | Tamanho | Organização | Objetivo |
| --- | --- | --- | --- | --- |
| *O Posto de Vigia Calado* | 1 | Curta | Sentinelas do Alvorecer | Senhor da Matilha Gnoll + 2 Crias de Gnoll |
| *O Contrato Rasgado* | 1 | Média | Aliança das Sombras | Doppelganger + Brutamontes |
| *A Agulha de Vidro* | 1 | Média | Vórtice Oculto | Gárgula + 2 Aranhas de Fase |
| *A Sala dos Nomes* | 2 | Média | Sentinelas do Alvorecer | Demônio das Sombras + Fanático + 2 Gárgulas + Horror Elmado |
| *A Cobrança de Terça* | 2 | Média | Aliança das Sombras | Homem-Tigre + 4 Homens-Rato |
| *O Ossuário de Vael* | 2 | Média | Guilda dos Mortos | Múmia + 2 Ogros Zumbi + Carniçal |
| *O Poço dos Olhos* | 2 | Média | Vórtice Oculto | 2 Nothics + Devorador de Intelecto + *o que estava na água* |
| *O Segundo Enterro* | 3 | Média | Guilda dos Mortos | Revenante do Cemitério + Revenante + 2 Aparições |
| *Ninho do Behir* | 3 | Média | Guilda dos Mortos | Behir + 2 Rastejantes da Carniça |
| *A Cripta do Vórtice* | 4 | Média | Vórtice Oculto | Observador + 2 Nothics |
| *A Brecha de Fogo Pálido* | 4 | Longa | Sentinelas do Alvorecer | Diabo Ósseo + Vrock + 2 Diabos Barbados |
| *A Maré Sonhadora* | 4 | Longa | Vórtice Oculto | Aboleth |
| *O Sino de Ferro* | 4 | Longa | Sentinelas do Alvorecer | Golem de Ferro + 2 Armaduras Animadas |
| *A Coroa em Chamas* | 5 | Longa | Sentinelas do Alvorecer | Balor + 2 Hezrous |
| *O Último Trovão* | 5 | Longa | Vórtice Oculto | Dracolich + 4 Elementais do Ar |

**Os dez primeiros objetivos medidos** — as cinco incursões mais novas, do *Ninho do
Behir* em diante, ainda não passaram por esta medição —, com `tools/simular_combate.py`
contra um grupo misto de 5
no nível do tier e **sem nenhuma habilidade ativa** — é um piso, não um prognóstico: a
mesa de verdade tem cura, buff e magia de dano por cima disto. As duas colunas são as duas
maneiras de chegar: intacto (desviando dos combates) e gasto, com os 65% de HP que o
caminho calibrado cobra.

| Objetivo | Tier | Chegando intacto | Chegando com 65% do HP |
| --- | --- | --- | --- |
| *O Posto de Vigia Calado* | 1 | 78% | 53% |
| *A Agulha de Vidro* | 1 | 92% | 59% |
| *O Contrato Rasgado* | 1 | 94% | 62% |
| *O Ossuário de Vael* | 2 | 96% | 57% |
| *O Poço dos Olhos* | 2 | 97% | 67% |
| *A Sala dos Nomes* | 2 | 97% | 74% |
| *A Cobrança de Terça* | 2 | 99% | 75% |
| *O Segundo Enterro* | 3 | **50%** | 10% |
| *A Brecha de Fogo Pálido* | 4 | 96% | 62% |
| *A Cripta do Vórtice* | 4 | 97% | 61% |

**Estes números são de antes do Monster Manual 2025.** Com as fichas novas, os cinco objetivos do
*Segundo Enterro*, *Ninho do Behir*, *Sino de Ferro*, *Coroa em Chamas* e *Último Trovão*
foram refeitos para a dificuldade Média do Estúdio (65–80% de vitória, grupo de 5).

Naquela medição, *O Segundo Enterro* é a única **feita para ser 50%**, e por isso ela é o contraexemplo da
régua: as outras nove são de 78% a 99% chegando intactas. Ela também é a prova de que a
coluna da esquerda é a que importa — chegando com 65% do HP ela cai para 10%, porque num
objetivo apertado o HP de entrada decide mais que a formação. Quem for jogá-la precisa
chegar inteiro, e isso significa votar Descanso e desviar de combate no caminho.

**E o número depende mais da MESA que da sala.** Medindo o mesmo objetivo com cinco cópias
da mesma classe (`tools/simular_combate.py --classe`), a vitória vai de **85% com cinco
bárbaros a 0% com cinco magos, clérigos ou xamãs** — cinco patrulheiros ficam em 54%. Os
50% da tabela são de mesa mista, que é o que um grupo de verdade monta; eles não são
promessa para nenhuma composição em particular.

Os números saíram da **composição**, e não de estatística inventada: as criaturas são as
do bestiário, com os golpes e as habilidades que elas têm lá. Para endurecer ou abrandar
uma sala, os levers são **quantas** entram nela — o teto do motor é 6 — e **quais**, que é
o que o tier escolhe.

**O que decide a sala é o número de atacantes, não o HP somado.** No nível 1, duas crias de
Gnoll a mais levam a vitória de 94% para 47%; no nível 3, tirar uma criatura de seis pula
de 27% para 85% com o grupo gasto. É por isso que a sala do caminho é calibrada por
contagem (`vitória ≥ 95%`, `55–75% do HP restante`) e o objetivo por formação.

*O Posto de Vigia Calado* é o único abaixo da faixa, e de propósito: a descrição dele fixa
o elenco em três — o lorde e "os dois menores" —, e no nível 1 um terceiro atacante custa
15 pontos de vitória naquela medição. Esses números históricos devem ser refeitos
com o simulador atual, que também aplica a cura e as passivas do grupo.

As incursões tiram **todas** as criaturas do bestiário — nas planilhas delas só o nome
está preenchido. Entre elas, cada mecânica que o importador do Monster Manual gera
aparece ao menos uma vez:

| Mecânica | Onde ver |
| --- | --- |
| Táticas de Matilha | os 4 Lobos do *Corredor dos Cães* no tier 1, os Lobos Atrozes dele no 2, os Cães Infernais do *Canil da Brecha* |
| Multiataque do livro | Espiões e Brutamontes da Aliança, Trolls e Gárgulas do Alvorecer |
| Teste imposto pelo golpe | a garra do Carniçal, no chefe da Guilda |
| Regeneração | o Troll da *Despensa* (três deles no tier 4), 10 por rodada cada um |
| Recharge 5–6 + metade no sucesso | o sopro dos Cães Infernais |
| Recharge 6 | os Esporos do Vrock, no chefe do Alvorecer |
| Ação especial em ritmo fixo | o Olhar Aterrador da Múmia, a cada 2 rodadas |
| Dano somado | a mordida do Basilisco (`2d6+3+2d6`) e o punho da Múmia |

**Como pôr mais de uma criatura numa sala**: a coluna `monstro_quantidade` repete a mesma
criatura (3 = "Lobo 1", "Lobo 2", "Lobo 3"). Para um bando misto, preencha a aba
**Monstros** — no banco ela tem `sala_id` e é somada à criatura da linha da sala; na
planilha da incursão ela é a escolta do chefe. O limite é 6 criaturas por sala, contando as
duas fontes. Os dois modelos já vêm com exemplos: as Sentinelas de Basalto são duas, o
Guardião Adormecido vem com três Larvas no tier 1, e o Olho do Vórtice tem dois Acólitos.

**Como mudar a criatura por tier**: preencha a coluna `tier` na aba **Monstros**, e a
mesma sala aparece lá uma vez por tier. **Nada é multiplicado por tier** — a ficha vale
como está escrita, e o que muda entre os tiers é quem mora na sala. Sem tier preenchido, a
criatura vale para todos, que é como todo banco escrito antes disso continua valendo. O bot
usa o tier da incursão, ou o maior tier escrito abaixo dele, e por isso conteúdo de tier
baixo continua jogável por grupo alto.

**O que uma criatura pode ter** (colunas da aba Monstros, todas opcionais): `ataques` para
multiataque, `saves` (`FOR +5, CON +5`) e `saves_vantagem` para as resistências dela, e um
bloco `habilidade_*` para a ação especial — nome, texto, `save`, `cd`, `dano`, `alvos` e
`atordoa`. A ação toma o turno: na rodada em que a criatura usa, ela não ataca.

Quando ela sai é `habilidade_cada` (2 = rodadas 2, 4, 6…) **ou** `habilidade_recarga`, que é
o *Recharge* da 5e: `5` significa "Recharge 5–6" — sai na primeira rodada e, depois de
gasta, volta quando o d6 da criatura tirar 5 ou mais. A carga fica gravada, então um restart
no meio do combate não devolve a habilidade de graça.

`habilidade_save_repete` marcado com `x` é o "e refaz o save no fim do turno": em vez de
durar um número fixo de rodadas, o atordoamento só acaba quando o alvo passar no teste — e
ele sempre perde ao menos uma vez antes da primeira chance. Quem é preso **perde a próxima
vez que teria**: a desta rodada, se ainda não agiu, ou a da seguinte. Quem já está preso não
é preso de novo por cima, e se o grupo inteiro estiver preso a rodada corre sozinha em vez de
travar.

O dano aceita **soma de parcelas**: `3d8+3+2d6` é o golpe que corta e envenena no mesmo
ataque. Num crítico todos os dados dobram, e os números soltos entram uma vez só.
`habilidade_metade` marcado com `x` é o "ou metade do dano num sucesso": quem resiste ao
sopro do dragão ainda leva metade.

### Bestiário

Uma sala não precisa escrever os números da criatura: **com só o nome e as colunas de
número vazias** (`ca`, `ataque`, `dano`, `hp`), o importador busca a criatura no
bestiário — `Lobo` e quantidade 3 viram três lobos do livro. O nome vale em
português ou em inglês, com ou sem acento, e a criatura entra com o nome em português.
Preenchendo os números, a criatura é a da planilha, feita à mão, mesmo que o nome coincida.

O bestiário junta duas fontes (a lista inteira está em [docs/CRIATURAS.md](docs/CRIATURAS.md)):

- **`data/bestiario.json`, as 501 criaturas do Monster Manual 2025**, de CR 0 a 30. Elas
  saem de `tools/importar_livro.py bestiary-xmm.json`, com as regras de "Livros de 2024"
  abaixo. As de 2014 saíram. **Não rode os importadores antigos** (`importar_bestiario.py`,
  `importar_fichas.py`, `importar_ambientes.py`): eles são da edição de 2014 e escrevem por
  cima deste arquivo.
- **`data/criaturas/<livro>.json`, um arquivo por livro de 2024 do 5etools** (veja
  "Livros de 2024" abaixo).

A conversão original, da edição de 2014, padronizou assim o que o livro tem a mais do que
o bot joga:

| No livro | No bot |
| --- | --- |
| CA com várias formas | a primeira (a forma base) |
| HP em dados | a média |
| Saves | os declarados; os que faltam saem do modificador do atributo — inclusive o de DES, que é a iniciativa |
| Multiattack com armas diferentes | uma **lista de golpes**, cada um com acerto e dano próprios (o dragão morde e arranha duas vezes) |
| Multiattack com alternativas | a primeira sequência descrita |
| Sem Multiattack | um golpe: o que mais pesa, contando o teste que ele impõe |
| Golpe que exige alvo caído ou agarrado | fica de fora, se a criatura tiver outro |
| "Mais 1d6 de fogo" | soma no dano do golpe |
| Golpe que força save ao acertar | o teste sai só quando o golpe acerta: dano e/ou "perde a vez" |
| Várias ações especiais | só a principal: a de recarga, senão a de mais dano |
| Ação em área (cone, linha, raio) | atinge até 3 personagens |
| 1/Dia | Recharge 6: sai na primeira rodada e quase nunca volta |
| "Metade do dano num sucesso" | metade para quem resiste |
| Paralisado, petrificado, inconsciente, incapacitado, atordoado | perde a vez |
| Outras condições (caído, agarrado, envenenado, amedrontado…) | sem efeito |
| Táticas de Matilha | vantagem enquanto outra criatura da sala estiver de pé |
| Regeneração | recupera o valor no começo da vez, se estiver de pé e não atordoada |
| Conjuração, ações lendárias, reações e os outros traits | ficam de fora, anotados no campo `fora` da criatura |

Duas criaturas não entram por não terem nenhum ataque que o bot jogue (Cavalo-Marinho e
Guinchador). Os nomes em português seguem a edição
brasileira da 5e e ficam em `tools/bestiario_traducao.py`; o texto das regras não entra.

#### Livros de 2024

Os livros novos do 5etools (formato 2024, `{@atkr m}` e `{@actSave}`) entram um por vez,
cada um no seu arquivo, pelo `tools/importar_livro.py`. Primeiro a prévia, que não grava
nada; depois a gravação, que recusa nome repetido e criatura que a sala recusaria:

```bash
.venv/Scripts/python.exe -I tools/importar_livro.py bestiary-abh.json --previa
.venv/Scripts/python.exe -I tools/importar_livro.py bestiary-abh.json
.venv/Scripts/python.exe tools/gerar_criaturas_md.py
```

As regras são as do Monster Manual, com o que mudou (decidido em 26/11/2026):

| No livro | No bot |
| --- | --- |
| Amedrontado · Envenenado · Cego · Exaustão | `medo` · `envenenado` · `perdicao` · `exaustao` |
| HP máximo reduzido | `deterioracao` |
| Paralisado, atordoado, incapacitado, impedido, inconsciente, petrificado, enfeitiçado | perde a vez: 1 rodada, ou 2 com novo teste no fim do turno se o livro manda refazer |
| Derrubado, agarrado, velocidade, sem reação, desvantagem | sem efeito |
| Condição imposta pelo golpe **sem teste** | ganha um teste de CD **12 + o bônus do golpe**, com o atributo vindo do debuff |
| "Faz dois golpes e usa X" | os golpes, e X vira a habilidade (no ritmo dela, tomando a vez) |
| Ataque com recarga | habilidade que rola ataque (`ATK`) |
| Ação bônus | vira a habilidade só se não houver ação especial |
| Dano extra "se estiver Sangrando" | fica de fora |
| Reimpressão, sem CR, invocação, sem ataque | não entra |

Os nomes das criaturas genéricas e dos golpes são traduzidos em `tools/livros_traducao.py`;
personagem com nome (Strahd, Szass Tam) fica como o livro escreve. As criaturas dos livros
**entram na criatura típica** que o `BALANCO.md` usa para medir as classes.

**Quantas salas escrever no banco**: o caminho é sorteado passo a passo, quando o passo
abre, e **nenhuma sala que o grupo já atravessou volta a ser oferecida**. Uma sala recusada
na votação pode reaparecer mais à frente; a que o grupo entrou, não. Por isso o banco precisa
de pelo menos 3 salas além das que o caminho consome: 9 salas cobrem uma dungeon longa (7
passos) com folga. Se as salas novas acabarem, o passo sai com duas opções em vez de três —
melhor escolher entre duas portas do que voltar para a mesma câmara.

Os importadores validam antes de gravar e, se algo estiver errado, listam **todos** os
problemas sem escrever nada. Eles exigem:

- incursão com lore de abertura, tamanho válido (Curta/Média/Longa) e Organização conhecida
- `tier` de 1 a 6, ou em branco para deixar a incursão aberta a qualquer personagem
- Objetivo sempre do tipo **Combate**, com nome, CA, ataque, dano e HP de cada criatura
- banco com ao menos 3 salas e `sala_id` único
- salas de Armadilha / Evento / Tesouro com dificuldade, CD, alvo e ao menos uma perícia
- salas de Combate com 1 a 6 criaturas, e sem CD nem perícia (mecânica própria)
- perícias existentes (com ou sem acento) e pontos não negativos

Serve tanto Excel quanto Google Sheets — neste, baixe em *Arquivo → Fazer download →
Microsoft Excel (.xlsx)* antes de importar.

## Backup e a conta da Oracle

O bot roda numa instância **Always Free** da Oracle, sob `systemd`. O backup do
banco e o passo a passo do **Pay As You Go** estão em
[deploy/README.md](deploy/README.md); o resumo:

`tools/backup.py` tira uma cópia do banco **sem parar o bot** — pela API de
backup online do SQLite, e não por um `cp`, que pode pegar uma escrita no meio
—, comprime e manda para um canal privado do Discord por webhook. O `systemd`
dispara todo dia às 4h **no fuso do grupo**, e as 14 cópias mais novas também
ficam no disco.

A hora vai escrita como `07:00 UTC` na unidade, que é 4h em São Paulo. Sem
isso, as "4h" disparavam à 1h de quem joga — com o arquivo saindo marcado
`01:0x`, porque o nome usa o `FUSO` do projeto. Está em UTC, e não com o nome
do fuso, porque o sufixo de fuso no `OnCalendar` exige systemd 252 e a
instância roda o 249; ver `deploy/README.md`.

Webhook e não o próprio bot por três razões: funciona com o bot **parado**,
que é exatamente quando se quer um backup (antes de uma atualização); dá para
rodar na mão e ver o resultado na hora; e o webhook só sabe escrever num canal.

**O tamanho não é problema, e isso foi medido**: dá cerca de **1 KB
comprimido por incursão** (o banco com 31 runs tem 256 KB e comprime para 35
KB). Um grupo que joga toda semana faz ~50 runs por ano, então 10.000 runs —
dois séculos de jogo — ainda caberiam num upload do Discord.

## Estrutura

```
src/
  main.py       ponto de entrada, carrega cogs e sincroniza comandos
  config.py     leitura do .env
  rules.py      tiers, bônus de perícia, tabela de perícias
  classes.py    as classes jogáveis e os números de cada tier
  habilidades.py  o catálogo de habilidades por classe e tier
  database.py   SQLite (aiosqlite) — schema e acesso
  ameaca.py     quem as criaturas miram: a ameaça de cada um e o que a move
  itens.py      o equipamento, os slots e o que cada peça soma
  consumiveis.py  as poções: catálogo, vitrine e o que cada uma faz
  mercado.py    a vitrine da semana e o ouro por tier
  retratos.py   a faixa de retratos da abertura: download seguro e montagem
  aleatorio.py  a fonte de sorteio, que a bancada troca por uma semeada
  falhas.py     o aviso ao jogador quando um comando ou botão quebra
  cogs/ajuda.py o /help, montado da própria árvore de comandos
  cogs/ficha.py comandos de ficha
  cogs/mercado.py  vitrine, bolsa, compra e equipamento
  incursoes.py  schema das incursões: salas, monstros, validação, carregamento
  bestiario.py  busca das criaturas prontas pelo nome
  condicoes.py  catalogo de debuff, maldicao, exaustao e buff, e as contas
  consequencias.py  o que cada tipo de sala faz ao passar ou falhar
  motor.py      regras da run (rolagens, margem, progresso) sem nada de Discord
  combate/      as regras do combate, sem Discord — o cog e a simulação herdam o `Combate`
    mesa.py     onde a run está, quem joga, o menu de habilidades e alvos, a fila
    acoes.py    os botões de ação: atacar, usar habilidade, a magia rápida
    fluxo.py    o estado do combate, a vez de cada um, a criatura, reações e efeitos
    resolvedores.py  o que cada habilidade faz quando sai
  embeds.py     montagem das mensagens da run
  cogs/incursao/  runs, um assunto por arquivo: cog.py (os comandos de /incursao),
                recrutamento, votacao, salas, descanso, tela_do_combate,
                substituicao, canal e views
  cogs/organizacao.py  placar, extrato e ajuste de pontos
tools/
  gerar_modelo_banco.py      cria a planilha do banco de salas de uma Organização
  importar_banco.py          banco -> JSON, com validação
  gerar_modelo_planilha.py   cria a planilha modelo da incursão
  importar_planilha.py       incursão -> JSON, com validação
  validar_conteudo.py        confere incursão e banco com o validador do bot
  estudio.py                 a bancada local de quem escreve: sala, filtro e medição
  estudio/                   a interface do estúdio (HTML, CSS e JavaScript)
  sugestor.py                sugere um bando medindo a dificuldade, em vez de declará-la
  relatorio_de_pool.py       quantas salas cada tema tem, e que tamanhos aguenta
  importar_ambientes.py      acrescenta meta.ambientes ao bestiário, do 5etools
  simular_combate.py         calibra os números de um combate fora do Discord
  simular_balanceamento.py   compara classes e builds em grupos mistos
  medir_classes.py           aponta classe, escolha ou habilidade forte demais nas incursões do bot
  simulacao/                execucao compartilhada dos resolvedores do bot
  importar_bestiario.py      bestiário do 5etools -> data/bestiario.json
  bestiario_traducao.py      os nomes das criaturas e dos golpes em português
  gerar_mecanicas_md.py      docs/mecanicas/ — as regras, uma por arquivo
  gerar_fichas_md.py         docs/FICHAS.md — o conteúdo das 14 classes
  gerar_criaturas_md.py      docs/CRIATURAS.md — as fichas do bestiário
  balanco.py                 docs/BALANCO.md — mede o jogo e aponta desequilíbrio
  importar_fichas.py         a tabela de fichas do grupo -> data/bestiario.json
  calibrar_emboscada.py      mede a emboscada do Mímico tier por tier
  medir_ameaca.py            mede o HP que uma ação move, para calibrar a ameaça
  medir_anel_do_gm.py        mede se o Anel do Mestre basta para ir sozinho
  backup.py                  cópia do banco, comprimida e mandada ao Discord
docs/
  formato-das-incursoes.md  o formato que quem escreve dungeon precisa saber
  temas-e-estudio.md        o desenho do tema, do filtro, do estúdio e do sugeridor
  simulacao.md              como os simuladores compartilham o combate do bot
  mecanicas/    as regras do jogo, um arquivo por mecânica
  FICHAS.md     os números e as habilidades de cada classe, tier por tier
  CRIATURAS.md  as fichas das criaturas do bestiário, agrupadas por faixa de CR
  BALANCO.md    dano, durabilidade, cura e o valor de cada habilidade
data/
  planilhas/    não versionada: onde os geradores soltam os modelos .xlsx
  backups/      não versionada: as 14 cópias mais novas do banco
  incursoes/    incursões em JSON — lore, tamanho, tier e sala final
  bancos/       bancos de salas por Organização — o que alimenta o sorteio
  bestiario.json  as criaturas prontas do Monster Manual, já no formato do bot
deploy/         a unidade do bot, o atualizar.sh, as do backup e o passo a passo da Oracle
.github/        o CI: a suíte inteira a cada push, em Linux
requirements.txt  o que o bot precisa; puxa o constraints.txt
constraints.txt   as versões exatas em que a suíte passou
requirements-testes.txt  o que só a suíte usa (openpyxl, playwright)
docs-design.md  o desenho original do bot, de antes da primeira linha de código
assets/         imagens das salas
tests/
  todos.py      roda todas as suítes — acha sozinho toda test_*.py
  smoke.py      regras, persistência, schema de incursão, carga dos cogs
  test_*.py     uma suíte por assunto: o nome diz qual (test_combate, test_mercado…)
  fakes.py      dublês do Discord usados pelos testes
  referencia/   os combates gravados que test_referencia_combate compara
```

## Pontos a calibrar no playtest

Valores em `src/rules.py` que o documento de design deixou em aberto ou marcou como
ponto de partida:

- `NIVEIS_POR_TIER` e `NIVEL_MAXIMO` — hoje 2 níveis por tier e teto no nível 12 (6 tiers)
- as tabelas de `src/classes.py` — HP, CA, acerto, dano e perícias de cada classe por tier
- `PESO_TIER` — peso de cada tier no alvo do objetivo principal (hoje o próprio tier)
- `CONSTANTE_OBJETIVO` — o `C` da fórmula do objetivo (design sugere +9 a +10)
- `FRACAO_DESCANSO_CAIDO` em `src/motor.py` — quanto do HP máximo um caído recupera (hoje 1/2)

**Os monstros de exemplo ficaram fracos para as tabelas de classe.** O objetivo é o Guardião
do Selo (CA 16, +7, 2d8+4, 58 HP) mais dois Acólitos (CA 13, +4, 1d8+2, 18 HP). Contra cinco
Guerreiros de nível 8 (CA 20, +9, 1d10+8, 75 HP, que é o que a tabela dá): **100% de vitória,
2,6 rodadas, nenhum caído** — e continua 100% com só dois personagens. Os números do chefe
foram escritos para fichas montadas à mão, mais fracas que as de classe. Recalibrar isso é
tarefa do playtest; o simulador aceita `--classe` e `--nivel` para comparar:

```bash
.venv/Scripts/python.exe tools/simular_combate.py data/incursoes/vortice_cripta.json
```
