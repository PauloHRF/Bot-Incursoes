# Simulação e comparação de classes

Os dois comandos usam `tools/simulacao/execucao.py`, que chama os resolvedores
de `src.cogs.incursao`. Iniciativa, ameaça, passivas, reações, usos, condições,
invocações e custo de levantar são os do jogo. A ferramenta escolhe ações;
quem decide seus efeitos continua sendo o bot.

As lutas usam SQLite em memória, não exigem token do Discord nem abrem o
banco de produção. A interface assíncrona do banco é atendida por consultas locais,
sem criar uma thread de banco por luta. As sementes são locais ao contexto;
duas requisições simultâneas do Estúdio não substituem funções globais.

A execução completa custa mais CPU que o modelo anterior de habilidades.
Comece com amostras pequenas; a página e o sugeridor pulam a coleta de
estatísticas detalhadas, mantendo os mesmos combates e resultados de vitória.

## Medir uma sala

```bash
python tools/simular_combate.py data/incursoes/vortice_cripta.json --nivel 6 --repeticoes 240 --semente 42
```

**As formações são fixas.** A bancada, o sugeridor e a calibração usam os
mesmos sete grupos de referência. A semente altera as rolagens do combate,
sem sortear as classes. Nenhuma formação repete classe.

| Formação | Grupo de 5 | A sexta vaga |
| --- | --- | --- |
| Clássica | Guerreiro, Clérigo, Mago, Ladino, Patrulheiro | Bardo |
| Selvagem | Bárbaro, Xamã, Feiticeiro, Monge, Druida | Patrulheiro |
| Arcana | Paladino, Clérigo, Bruxo, Artífice, Bardo | Mago |
| Exploração | Druida, Xamã, Patrulheiro, Monge, Artífice | Ladino |
| Muralha | Paladino, Clérigo, Guerreiro, Bárbaro, Monge | Bardo |
| Mercenária | Guerreiro, Bardo, Ladino, Patrulheiro, Monge | Artífice |
| Primal pesada | Druida, Xamã, Bárbaro, Patrulheiro, Monge | Bruxo |

**A medição é de cinco ou seis.** Cinco é o grupo do jogo
(`config.TAMANHO_GRUPO`) e seis é a mesa cheia; pedir quatro, três ou dois dá
erro em vez de medida. As formações têm seis classes cada, então "as duas
primeiras" mediria uma dupla que nunca entra numa incursão — e a resposta
saía junto, no mesmo relatório, como se respondesse alguma pergunta. Quem
compara CLASSES (`--comparar`) continua podendo usar grupos pequenos: ali o
grupo pequeno é o instrumento, porque com quatro companheiros fixos a
contribuição do candidato fica diluída em um quinto do dano.

A primeira vaga é da frente e a segunda é da cura, e isso é conferido ao
carregar o catálogo: uma formação que comece por mago não carrega. O catálogo
está em `tools/simulacao/grupos.json`, com escolhas explícitas para as funções
de frente e cura. Elas só entram
no nível que as libera: Guerreiro defensivo, Druida-Urso, Clérigo curandeiro
com magias de cura de grupo e Xamã com Cântico. As demais escolhas seguem a
política automática do simulador.

As repetições são divididas igualmente: no padrão de 240 lutas, cada uma das
sete formações faz 34. `--composicoes` limita quantas formações do catálogo
medir; pedir mais de sete não duplica grupos. Com poucas lutas, o piso de 15
por formação reduz o conjunto medido, sempre na mesma ordem — 60 lutas medem
quatro formações, não as sete, porque uma taxa vinda de oito combates é ruído
com três dígitos.
Cada formação tem uma sequência própria de rolagens derivada da semente;
mudar a quantidade de formações não altera a sequência das demais.

A saída traz a média, os extremos e as classes/escolhas de cada formação.
Esses números descrevem **os grupos de referência**, não todas as combinações
possíveis das catorze classes. Resultados anteriores com mesas aleatórias
não são diretamente comparáveis. O catálogo também entra no hash do modelo,
para uma alteração de formação invalidar a procedência das medições antigas.
Reinicie o Estúdio depois de editar o catálogo.

`--classe` permanece disponível como diagnóstico de uma classe isolada, e
`--escolha` personaliza essa ficha. Esse não é o modo padrão da ferramenta.

```bash
python tools/simular_combate.py ... --classe druida --escolha forma_t1=lobo
```

O comando e a função `simular(monstros, tamanho, args, rng)` conservam a
interface usada pelo Estúdio e pelo sugeridor; a resposta ganhou
`composicoes`, com a taxa de cada mesa. As medidas agora incluem as
passivas antes ausentes da execução independente. Resultados antigos podem
mudar mesmo sem alterar o balanceamento do jogo.

O comando de auditoria original também continua disponível:

```bash
python tools/simular_balanceamento.py --classe guerreiro --tier 3 --simulacoes 100 --seed 42 --csv resultado.csv
```

Nesse modo são cinco personagens da mesma classe contra uma criatura sorteada
da faixa de CR. Cada classe recebe o mesmo conjunto de encontros e sementes;
o número de ações de uma luta não muda o inimigo da próxima.

## Comparar contribuição ao grupo

```bash
python tools/simular_balanceamento.py --comparar --simulacoes 10 --seed 20261111 --relatorio resultados
python tools/simular_balanceamento.py --comparar --tier 3 --grupos 3 5 --classes guerreiro xama druida --simulacoes 20 --relatorio resultados_t3
```

O candidato ocupa somente a última vaga. Por padrão, os grupos de cinco usam
Guerreiro/Patrulheiro/Mago/Clérigo e Bárbaro/Ladino/Feiticeiro/Xamã nas outras
quatro posições. Os trios usam Guerreiro/Clérigo e Bárbaro/Mago nas duas
primeiras posições. Uma classe pode aparecer mais de uma vez no grupo.

São quatro encontros por tier, com as fichas reais do bestiário e quantidades
explícitas em `tools/simulacao/cenarios.json`. Eles são uma bateria de teste
com pesos iguais; não representam a frequência das salas em produção. Os
níveis são 1, 3, 5, 7, 9 e 11, o primeiro nível de cada tier.

`--simulacoes` é o número **por candidato, grupo-base e encontro**. Uma
comparação completa de 14 classes, seis tiers, dois grupos-base, quatro
encontros e dez repetições executa 6.720 lutas. Use poucas repetições para
conferir uma configuração e aumente para confirmar diferenças pequenas.

Para definir uma composição específica:

```bash
python tools/simular_balanceamento.py --comparar --grupos 3 --base guerreiro,clerigo --tier 3 --simulacoes 20
```

`--base` pode repetir para testar várias composições do mesmo tamanho. O
candidato não entra na semente; filtrar ou reordenar as classes não altera
os confrontos de quem permanece na comparação.

## Builds e encontros próprios

Um arquivo de builds permite comparar duas escolhas da mesma classe:

```json
{
  "urso": {"classe": "druida", "escolhas": {"forma_t1": "urso"}},
  "lobo": {"classe": "druida", "escolhas": {"forma_t1": "lobo"}}
}
```

```bash
python tools/simular_balanceamento.py --comparar --builds builds.json --simulacoes 20 --relatorio formas
```

As escolhas declaradas substituem as automáticas. Escolhas de tiers futuros
passam a valer quando o tier é alcançado; IDs e opções inexistentes são
recusados antes da primeira luta. O restante da build e a prioridade das
ações vêm de `tools/simulacao/politica.py`. Essa política é determinística,
simples e não representa jogadas ótimas de todos os arquétipos.

Um arquivo de cenários usa as mesmas entradas de criaturas de uma sala:

```json
{
  "3": [
    {"id": "gigantes", "monstros": [{"nome": "Gigante da Pedra", "quantidade": 2}]},
    {"id": "dragao", "monstros": [{"nome": "Dragão Verde Jovem"}]}
  ]
}
```

```bash
python tools/simular_balanceamento.py --comparar --tier 3 --cenarios cenarios.json --simulacoes 20 --relatorio meus_encontros
```

## Calibrar a emboscada do Mímico

```bash
python tools/calibrar_emboscada.py                      # mede o que está escrito
python tools/calibrar_emboscada.py --tier 3 --varrer    # a curva, de 1 criatura ao teto
python tools/calibrar_emboscada.py --tier 4 --bando "Mímico:1,Naga Guardiã:3"
```

`consequencias.A_EMBOSCADA` é conteúdo **medido**, não escolhido no olho: ela
é o que acorda quando se falha num Tesouro, e o alvo é cobrar sem matar —
vitória ≥ 95%, HP restante entre 55% e 75%, e a pior formação do catálogo não
podendo ser dizimada.

**Hoje ela está fora do alvo no T3 e no T5**, e o cabeçalho de
`src/consequencias.py` tem a medição com data e o motivo: a formação Arcana
(paladino, clérigo, bruxo, artífice, bardo) soma 60 de dano por rodada no T5
contra 80 da Clássica, e é ela que derruba a média. O conteúdo não foi mexido
junto: trocar a emboscada é decisão de conteúdo, não arrumação de ferramenta.

Três coisas que este comando aprendeu na marra, e que valem para qualquer
número que vá para o jogo:

- **amostra anunciada tem de ser a amostra medida.** Quando as mesas eram
  sorteadas, a média de uma dúzia carregava uns dez pontos de erro, e toda
  escolha feita com doze caiu quando remedida com quarenta. Pior: o calibrador
  pedia quarenta, o piso de lutas por mesa mordia, ele media vinte e anunciava
  quarenta — e reprovou conteúdo que estava certo. Hoje o catálogo é fixo, e o
  banner imprime quantas formações entraram de verdade;
- **comparar candidatos exige as mesmas mesas.** `--bando` semeia o sorteio
  pelo tier, não pelo elenco, senão a diferença entre dois candidatos fica
  menor que a diferença entre duas amostras;
- **com catálogo fixo, o veredito olha o mínimo — e era percentil.** Enquanto
  as mesas eram sorteadas, o mínimo afundava conforme a amostra crescia (ele
  estima o pior de uma população que não tem fundo), e o percentil era o certo.
  Com sete formações sempre as mesmas não há amostragem de mesas: a pior delas
  é um número que algum grupo tirou, e é comparável entre duas medições. O
  percentil, nessa posição, passou a extrapolar para FORA dos dados — quatro
  formações em 100/100/100/0% davam taxa negativa. Ver
  `tools/simulacao/estatisticas.mesa_azarada`.

## Quem está forte demais: a incursão inteira

```bash
python tools/medir_classes.py --tier 3
python tools/medir_classes.py --saida docs/FORCA_DAS_CLASSES.md
```

As lutas dos outros comandos começam com tudo cheio. Este joga as incursões de
`data/incursoes` do começo ao fim: as salas sorteadas do banco, os descansos e o
combate final, com as criaturas como estão no jogo. Perder uma sala de teste
cobra o que o bot cobra: HP, debuff ou a emboscada dos Mímicos. HP, caídos,
condições e usos passam de uma sala para a outra.

- **O grupo foge do combate.** Entre as três portas, abre a sala de teste em que
  é melhor. Com a porta ao acaso, as lutas eram quase o dobro e a vitória caía
  pela metade.
- **As criaturas não são reforçadas.** Dar mais HP a elas alonga a luta, e isso
  prejudica quem tem habilidade "1x por combate".
- **Tier sem incursão não é medido.** Hoje é o caso do 6.
- **Os grupos são sorteados**, cinco classes sem repetir. Cada masmorra informa
  sobre cinco classes, e nenhuma é julgada por um grupo-base escolhido a dedo.
- **O número de uma classe é a vitória dos grupos com ela menos a dos grupos sem
  ela.**
- **As classes são comparadas com as melhores escolhas delas**, medidas antes em
  outro conjunto de masmorras.
- **O valor de uma habilidade é o que o grupo perde sem ela.** Só as ativas que
  o jogador clica entram; reação e passiva ficam de fora.
- **⬆️ e ⬇️ exigem 10 pontos E três erros padrão.** São mais de cem comparações
  por tier: com menos rigor, algumas apareceriam só por sorte.

Quem joga é uma política, e ela pode jogar mal uma habilidade. Antes de mexer
no jogo, repita com `--politica simples`: achado que só aparece numa das duas é
sobre a política. Ficam de fora itens e poções.

O padrão, 3000 incursões por passo, leva alguns minutos por tier.

## Resultados e interpretação

`--relatorio PASTA` grava:

- `por_cenario.csv`: resultados por build, tier, composição e encontro,
  incluindo escolhas, sementes, vitórias, HP restante, cura, THP e recursos;
- `resumo.csv`: taxa reunida por build e tamanho de grupo;
- `experimento.json`: configuração, escolhas, hash do código e medidas completas;
- `relatorio.md`: resumo e limites da comparação.

`--csv ARQUIVO` exporta somente a tabela detalhada. Para gerar um gráfico:

```bash
python -m pip install -r requirements-simulacao.txt
python tools/simular_balanceamento.py --comparar --tier 3 --simulacoes 10 --grafico comparacao.png --relatorio resultados
```

As vitórias têm intervalo aproximado de 95% pelo método de Wilson. Esse
intervalo mede variação dos sorteios, não incerteza sobre encontros, builds
ou decisões dos jogadores. Diferenças pequenas pedem mais amostras e outros
grupos-base. O CSV por cenário ajuda a distinguir uma vantagem constante de
um encontro particularmente favorável.

Todos começam com HP e recursos completos, sem equipamento ou poções na
comparação de classes. As medidas são do grupo inteiro. HP restante usa o
HP máximo inicial como referência, inclusive se alguém for ejetado ou
perder HP máximo por condições. Dano é HP efetivamente removido por ação;
overkill fica de fora. Cura e THP medem as variações efetivas por resolução;
não são uma pontuação individual da classe candidata.

Combates sem vencedor no limite de 50 rodadas são contabilizados como não
vitórias e aparecem em `limites`. A auditoria original mantém seu limite de
40 rodadas. Não há rodada extra de ataques ou regeneração depois do limite.

Perícias, equipamentos e desgaste ao atravessar várias salas exigem
experimentos próprios. O medidor do Anel do Mestre reutiliza a mesma
execução, com o anel equipado pelo sistema de inventário real.
