# Anotações das rodadas de 06/12 · Partes 2 a 5

Estas foram as contas que usamos para preparar as primeiras respostas. Depois da apresentação, fizemos outros testes com filas menores e com dois fluxos. Registramos as novas medições no [histórico do trabalho](../../status_trabalho_redes.md).

Na Parte 2, repetimos os testes de 05/12 com um fluxo Reno de 200 s, RTT de propagação de 20 ms e gargalo de 1,5 Mb/s. Guardamos as duas séries para comparar as rodadas.

## Resultados da repetição

| Buffer | RTT médio ± desvio padrão | Ping (amostras) | Fila média¹ | Pico/vale da cwnd² | Vazão recebida | Descartes |
|---:|---:|---:|---:|---:|---:|---:|
| q=20 | 133,3 ± 28,7 ms | 1969 | 14,60 pacotes | 22/11 pacotes | 1,415 Mb/s | 232 |
| q=100 | 593,2 ± 128,4 ms | 1998 | 76,33 pacotes | 96/48 pacotes | 1,416 Mb/s | 122 |

¹ Média de `backlog_pkts` para 10 s < t < 190 s.  
² Lemos os picos e os vales típicos nos gráficos depois dos primeiros 20 s.

## 2.1 — Interfaces da fila e do atraso

Conferimos as interfaces no `metadata.json`. A fila `pfifo` fica em `s1-eth2`, na saída do gargalo. Aplicamos os 20 ms de atraso em `h1-eth0`, na saída do emissor.

No Mininet, o emissor e o roteador compartilham o kernel. Com o `netem` no enlace de acesso, os pacotes deixam de contar na fila do socket do emissor antes de chegar ao gargalo. Assim evitamos que o TCP Small Queues limite o envio cedo demais.

## 2.2 — RTT e ocupação da fila

Para estimar a espera na fila, dividimos o volume de dados à frente do ping pela taxa de transmissão. No nosso enlace, cada pacote de 1500 bytes acrescenta cerca de 8 ms aos 20 ms de propagação.

| Buffer | RTT estimado pela fila média | RTT médio medido |
|---:|---:|---:|
| q=20 | 20 ms + 14,60 × 8 ms ≈ 136,8 ms | 133,3 ms |
| q=100 | 20 ms + 76,33 × 8 ms ≈ 630,6 ms | 593,2 ms |

Com a fila de 100 pacotes, estimamos um RTT cerca de 37 ms acima do que medimos. A conta trata os pacotes como se todos tivessem 1500 bytes. Além disso, usamos a rodada inteira para o RTT e o trecho entre 10 e 190 s para a fila média.

O maior RTT com 100 pacotes foi de 803 ms, perto dos 820 ms que esperávamos com a fila cheia. Com 20 pacotes, o pico de 266 ms passou bem dos 180 ms previstos. Ao voltar aos registros, encontramos uma pausa na coleta dos dois monitores perto desse pico.

## 2.3 — Pico e vale da janela de congestionamento

Antes de começar a transferência, medimos um RTT mínimo de cerca de 20 ms. A conta do produto banda–atraso deu `1,5 Mb/s × 0,020 s = 30.000 bits`, o equivalente a 2,5 pacotes de 1500 bytes.

Somamos a esse valor o limite de cada fila. Para 20 pacotes, a previsão de 22,5 ficou perto do pico de 22 que lemos no gráfico. Para 100, esperávamos 102,5 e observamos 96. Mais tarde, investigamos o espaço ocupado pelos pings na fila para entender essa diferença.

Depois da partida, os vales ficaram em torno de 11 e 48 pacotes. Nos dois casos, a razão vale/pico ficou em 0,5, como esperávamos para o Reno.

## 2.4 — Buffer, atraso e vazão

Ao aumentar a fila, a vazão passou de 1,415 para 1,416 Mb/s e o RTT médio subiu de 133,3 para 593,2 ms. Com o enlace já perto da capacidade, o espaço extra na fila aumentou o tempo que os pacotes passaram esperando.

Pela regra `B = RTT × C`, arredondamos os 2,5 pacotes do BDP para três. Em 06/12 tínhamos medido apenas os limites de 20 e 100 pacotes. Para conferir a previsão, testamos depois as filas de [1, 2, 3 e 20 pacotes](complemento-20261219/).

## Parte 3 — Aquecimento teórico e computacional

### 3.1 — Invariância por escala

Com `c=10` e `μ=(1,1)`, começamos por `x=(8,2)`. A média aritmética é 5 e a geométrica é 4.

```text
U(8,2) = 2 ln(5/4) = 0,446287
I(8,2) = 0
D_IS((8,2) || (5,5)) = U + I = 0,446287
```

Quando passamos de `(8,2)` para `(4,1)`, as duas médias caem pela metade e a razão entre elas permanece em 5/4.

```text
U(4,1) = 0,446287
ρ = (4+1)/10 = 0,5
I(4,1) = 2(0,5 - ln(0,5) - 1) = 0,386294
D_IS((4,1) || (5,5)) = U + I = 0,832581
```

Em geral, para `λ>0`, `AM(λx)=λ AM(x)` e `GM(λx)=λ GM(x)`. Logo,
`U(λx)=n ln(λ AM(x)/(λ GM(x)))=U(x)`. Assim, uma perda sincronizada que multiplica
todas as janelas pelo mesmo fator não altera `U`.

### 3.2 — Injustiça perto do ponto justo

Para `x=(1+u,1-u)`, a média aritmética é 1 e a geométrica é `√(1-u²)`. Portanto,
`U=-ln(1-u²)`. Conferimos os valores da tabela com `ig_metrics.py`.

| u | U calculado | u² | U/u² |
|---:|---:|---:|---:|
| 0,20 | 0,0408220 | 0,0400000 | 1,02055 |
| 0,10 | 0,0100503 | 0,0100000 | 1,00503 |
| 0,05 | 0,0025031 | 0,0025000 | 1,00125 |

À medida que `u` se aproxima de zero, `U/u²` se aproxima de 1. Se em cada ciclo o desvio cai pela metade, o quadrado do desvio cai para um quarto. Na simulação com `simula_aimd.py`, a razão entre os valores de injustiça no último ciclo foi de 0,250005.

## Parte 4 — Primeiros resultados

Fizemos três rodadas de 135 s com dois fluxos Reno. Começamos o segundo 15 s depois do primeiro e mantivemos ambos ativos por mais 120 s. Usamos um enlace de 10 Mb/s, RTT de 40 ms e fila de 100 pacotes.

### 4.1 e 4.2 — Janelas e decomposição

Calculamos o BDP em pacotes, `10 Mb/s × 0,040 s / (1500 × 8) ≈ 33,33`. Somando os 100 pacotes da fila, chegamos a `c ≈ 133,33`. Para comparar com os [gráficos](../p4/), somamos as janelas logo antes de cada evento.

| Repetição | Soma média de cwnd antes da perda |
|---:|---:|
| 1 | 127,89 pacotes |
| 2 | 127,93 pacotes |
| 3 | 126,59 pacotes |

A média simples das três rodadas foi de 127,47 pacotes. Quando demos o mesmo peso a cada um dos 134 eventos, como no relatório, obtivemos 127,48 pacotes. Nos dois casos, ficamos cerca de 4,4% abaixo de `c`. Na primeira rodada, a maior diferença entre `D` e `U+I` foi de `2,442×10⁻¹⁵`.

### 4.3 — Eventos de perda

Programamos `detect_backoffs` para marcar mudanças de `ssthresh` e quedas bruscas de `cwnd`. O primeiro valor de `ssthresh` depois de um campo vazio também conta como mudança. Na análise de 06/12, agrupamos os sinais em intervalos de 50 ms e esperamos 40 ms depois do último sinal para medir a injustiça. Essa espera dá tempo para o Reno reduzir a janela aos poucos durante a recuperação.

| Repetição | Eventos: um fluxo atingido | Eventos: dois fluxos atingidos |
|---:|---:|---:|
| 1 | 42 | 4 |
| 2 | 40 | 4 |
| 3 | 41 | 3 |

Em 123 dos 134 eventos, apenas um fluxo reagiu. A injustiça diminuiu em 39 desses casos. Nos 11 eventos com reação dos dois, a injustiça caiu em três e aumentou em oito. A demonstração da Parte 3 pressupõe que as duas janelas diminuam na mesma proporção. A proximidade entre os sinais, por si só, não basta para identificar esse tipo de corte.

### 4.4 — Razão entre ciclos

Começamos a comparação após a primeira redução de cada fluxo. Para evitar que variações de um pacote dominassem a razão, selecionamos pares de eventos consecutivos em que os dois valores de `U` superavam dez vezes o piso estimado `(2 w̄)⁻²`. Aproveitamos 40, 36 e 24 pares nas três rodadas.

Obtivemos uma razão geométrica de 0,893 (IC de 95% de 0,588 a 1,357). A média aritmética das médias por rodada foi de 6,526 (IC de 4,037 a 9,015). Como a maioria dos eventos envolveu apenas um fluxo, voltamos a esses mesmos arquivos para testar outro intervalo de agrupamento. Registramos a comparação na questão 4.4 do relatório.

## Parte 5 — Janela e perda aleatória

Rodamos três vezes cada configuração com um fluxo Reno, RTT de 100 ms, gargalo de 50 Mb/s e fila de 2000 pacotes. Em cada rodada de 200 s, calculamos a janela média nos últimos 180 s. Ajustamos uma reta às 12 médias em escala log-log.

Na tabela, `±` indica o desvio padrão entre as três rodadas de cada ponto. Somamos os timeouts das três repetições.

| Probabilidade de perda p | Janela média (pacotes) | Backoffs detectados após 20 s por rodada | Timeouts após 20 s (total) |
|---:|---:|---:|---:|
| 2×10⁻⁴ | 93,529 ± 8,454 | 41,0 ± 6,2 | 0 |
| 10⁻³ | 39,778 ± 2,257 | 127,3 ± 10,2 | 0 |
| 5×10⁻³ | 17,279 ± 1,819 | 274,0 ± 29,2 | 1 |
| 2×10⁻² | 8,321 ± 0,340 | 442,7 ± 5,5 | 67 |

A inclinação da reta foi de −0,52437 (IC de 95% de −0,55032 a −0,49843). Com `α̂ = −1/inclinação`, obtivemos 1,9070 (IC de 95% de 1,8171 a 2,0063). Esse intervalo inclui o valor 2 previsto para o Reno. Pela lei de Mathis, `w̄ ≈ 1,22/√p`, esperaríamos janelas de 86,3, 38,6, 17,3 e 8,6 pacotes.

Na configuração com 2% de perda, classificamos 67 sinais como timeout. Na revisão da questão 5.2, comparamos o que o detector marcou com as retransmissões do iperf3 e os descartes da fila.

Com RTT de 100 ms, os 200 mil RTTs da simulação equivalem a 5,56 horas por ponto. Nossas 12 rodadas somaram 40 minutos de tráfego.

## Dados e reprodução

Guardamos as [medições de fila](repeticao-20261206/), as [três primeiras rodadas com dois fluxos](../p4/reno-n2-B100/) e as [rodadas de perda aleatória](../p5/) em pastas separadas. Para refazer os gráficos, basta executar `./plot_all.sh` na raiz do projeto. Os comandos individuais ficam no [README](../../README.md).
