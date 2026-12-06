# Rascunho de respostas — Partes 2 a 5

**Status:** rascunho para revisar antes de incorporar ao relatório.  
**Dados usados:** repetição feita em 06/12/2026, com as configurações do enunciado
(`--duration 200`, Reno, RTT de propagação de 20 ms, gargalo de 1,5 Mb/s). Os dados
anteriores foram preservados.

## Resultados da repetição

| Buffer | RTT médio ± desvio padrão | Ping (amostras) | Fila média¹ | Pico/vale da cwnd² | Vazão recebida | Descartes |
|---:|---:|---:|---:|---:|---:|---:|
| q=20 | 133,3 ± 28,7 ms | 1969 | 14,60 pacotes | 22/11 pacotes | 1,415 Mb/s | 232 |
| q=100 | 593,2 ± 128,4 ms | 1998 | 76,33 pacotes | 96/48 pacotes | 1,416 Mb/s | 122 |

¹ Média de `backlog_pkts` para 10 s < t < 190 s.  
² Medianas dos picos e vales locais observados após t=20 s; os valores são aproximados,
pois a janela é amostrada e inteira.

## 2.1 — Interfaces da fila e do atraso

Na configuração registrada em `metadata.json`, a fila do gargalo fica na interface
`s1-eth2`: nela é aplicada uma fila `pfifo` com limite de q pacotes. O atraso de
propagação de 20 ms é aplicado na saída do emissor, `h1-eth0`.

O atraso é colocado no emissor porque, em kernels recentes, o TCP Small Queues pode
limitar a quantidade de pacotes que chega à fila do gargalo quando os pacotes continuam
contabilizados como pertencentes à fila do socket emissor. O `netem` no enlace de acesso
libera essa contabilização, permitindo que a fila do gargalo se comporte de forma mais
parecida com a fila de um roteador separado.

## 2.2 — RTT e ocupação da fila

O atraso de fila é aproximadamente a quantidade de dados enfileirados dividida pela
taxa de serviço. Para pacotes de 1500 bytes e um gargalo de 1,5 Mb/s, cada pacote na
fila acrescenta aproximadamente 8 ms. Assim:

| Buffer | RTT estimado pela fila média | RTT médio medido |
|---:|---:|---:|
| q=20 | 20 ms + 14,60 × 8 ms ≈ 136,8 ms | 133,3 ms |
| q=100 | 20 ms + 76,33 × 8 ms ≈ 630,6 ms | 593,2 ms |

Os resultados mostram a tendência esperada: com q=100, a fila e o RTT médios são
substancialmente maiores. A conta é aproximada: a média da fila acima usa somente
10 < t < 190 s, enquanto o RTT médio inclui as amostras de ping da rodada inteira, e os
dois monitores não amostram exatamente nos mesmos instantes.

Nesta repetição, o maior RTT observado foi 266 ms para q=20 e 803 ms para q=100. O
máximo de q=100 fica próximo do limite aproximado de 820 ms indicado no enunciado; o
pico de q=20 ultrapassa a estimativa de 180 ms. Esse valor merece ser conferido em
outras repetições, em vez de ser tratado como comportamento típico da configuração.

## 2.3 — Pico e vale da janela de congestionamento

O RTT mínimo medido antes da carga foi aproximadamente 20 ms. Com 1,5 Mb/s, isso
corresponde a um BDP de:

```text
1,5 Mb/s × 0,020 s = 30.000 bits = 2,5 pacotes de 1500 bytes
```

Portanto, `BDP + q` é aproximadamente 22,5 pacotes para q=20 e 102,5 pacotes para
q=100. Depois da fase inicial, os picos observados foram aproximadamente 22 pacotes
(q=20) e 96 pacotes (q=100). O primeiro é próximo de `BDP + q`; o segundo fica cerca
de 6,5 pacotes abaixo da estimativa.

Os vales foram aproximadamente 11 pacotes e 48 pacotes, respectivamente. Em ambos os
casos, a razão vale/pico é cerca de 0,5, compatível com o fator multiplicativo
`β = 1/2` do Reno. Os picos globais durante a inicialização não foram usados nessa
comparação.

## 2.4 — Buffer, atraso e vazão

Um buffer maior permite que mais pacotes aguardem transmissão, mas não aumenta a taxa
de serviço do gargalo, que continua sendo 1,5 Mb/s. Por isso, quando o enlace já está
ocupado, o buffer adicional aumenta o atraso sem produzir aumento relevante de vazão.
Nesta repetição, a vazão recebida foi aproximadamente 1,415 Mb/s para q=20 e
1,416 Mb/s para q=100, enquanto o RTT médio subiu de 133,3 ms para 593,2 ms.

Pela regra `B = RTT × C`, usando o RTT de propagação de 20 ms:

```text
B = 0,020 s × 1,5 Mb/s = 30.000 bits = 2,5 pacotes
```

Isso sugere um buffer teórico mínimo de aproximadamente 3 pacotes, arredondando para
um número inteiro. As rodadas realizadas usaram apenas q=20 e q=100; portanto, elas
não verificam experimentalmente se q≈3 mantém o gargalo ocupado. Para afirmar isso
com base nos dados, seria necessária uma rodada adicional com buffer menor.

## Parte 3 — Aquecimento teórico e computacional

### 3.1 — Invariância por escala

Com `c=10` e `μ=(1,1)`, para `x=(8,2)`, a média aritmética é 5 e a geométrica é 4:

```text
U(8,2) = 2 ln(5/4) = 0,446287
I(8,2) = 0
D_IS((8,2) || (5,5)) = U + I = 0,446287
```

Para `x=(4,1)`, a janela foi reduzida pela metade. As médias também caem pela metade,
então a razão AM/GM — e, portanto, a injustiça — não muda:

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
`U=-ln(1-u²)`. Os valores calculados com `ig_metrics.py` são:

| u | U calculado | u² | U/u² |
|---:|---:|---:|---:|
| 0,20 | 0,0408220 | 0,0400000 | 1,02055 |
| 0,10 | 0,0100503 | 0,0100000 | 1,00503 |
| 0,05 | 0,0025031 | 0,0025000 | 1,00125 |

Quando `u` é pequeno, `-ln(1-u²) ≈ u²`. Se o desvio passa de `u` para `βu` a cada
ciclo, então `U(βu)/U(u) → β²` quando `u → 0`. Para Reno, `β=1/2`, então a razão
tende a `1/4`, e não a `1/2`. A simulação `simula_aimd.py` também mostra essa
convergência: a razão por ciclo se aproxima de 0,25 (0,250005 no último ciclo
reportado).

## Parte 4 — primeiros resultados

Foram feitas três rodadas com n=2, Reno, RTT de 40 ms, gargalo de 10 Mb/s, B=100,
inícios separados por 15 s e 120 s de duração após o início do segundo fluxo.
O tempo total de cada rodada fica em torno de 135 s por causa do escalonamento.

### 4.1 e 4.2 — Janelas e decomposição

Os gráficos estão em `resultados/p4/`. Para `c`, o BDP é
`10 Mb/s × 0,040 s / (1500 × 8) ≈ 33,33` pacotes, logo `c=BDP+B≈133,33` pacotes.
A soma média das janelas imediatamente antes dos eventos detectados foi:

| Repetição | Soma média de cwnd antes da perda |
|---:|---:|
| 1 | 127,89 pacotes |
| 2 | 127,93 pacotes |
| 3 | 126,59 pacotes |

A média entre as rodadas é 127,47 pacotes, cerca de 4,4% abaixo de `c`. Na série da
repetição 1, a maior diferença numérica entre `D` e `U+I` foi `2,442×10⁻¹⁵`, consistente
com erro de arredondamento.

### 4.3 — Eventos de perda

`detect_backoffs` usa mudanças de `ssthresh` e, como alternativa, quedas abruptas de
`cwnd`; também separa os timeouts. Como `ss -tin` deixa `ssthresh` vazio antes de o
limiar ser informado, a primeira amostra válida após esse vazio também é tratada como
um evento. Os eventos entre fluxos foram agrupados numa janela de 50 ms (40 ms de RTT
mais um intervalo de amostragem). O estado “depois” foi medido um RTT após o último
sinal do evento, para dar tempo à redução gradual do PRR.

| Repetição | Eventos: um fluxo atingido | Eventos: dois fluxos atingidos |
|---:|---:|---:|
| 1 | 42 | 4 |
| 2 | 40 | 4 |
| 3 | 41 | 3 |

No total, 123 de 134 eventos agrupados atingiram somente um fluxo; apenas 11 atingiram
ambos. A injustiça `U` diminuiu após 39/123 eventos de um fluxo e 3/11 eventos de dois
fluxos. Nos 11 eventos que atingiram ambos, `U` não ficou inalterada dentro do piso de
ruído estimado. Portanto, a previsão de invariância não aparece claramente nesta
medição; os eventos nem sempre são simultâneos e a janela de observação inclui a
recuperação PRR.

### 4.4 — Razão entre ciclos

O cálculo usa os valores de `U` antes de eventos consecutivos, depois que cada fluxo
teve sua primeira redução e enquanto ambos os valores de `U` estão acima de dez vezes o
piso estimado `(2 w̄)⁻²`. Isso deixa 40, 36 e 24 razões limpas nas três rodadas. Como a
razão é multiplicativa, o resumo geométrico entre rodadas é 0,893, com IC de 95% de
0,588 a 1,357. A média aritmética das médias por rodada é 6,526, com IC de 95% de
4,037 a 9,015. Ambos diferem da previsão `β²=0,25`; os resultados são muito variáveis
e a maioria dos eventos atinge apenas um dos fluxos, então ainda não isolam ciclos de
perda sincronizada.

## Parte 5 — Lei de escala janela × perda

Foram feitas três rodadas para cada probabilidade de perda, com Reno, um fluxo,
RTT de 100 ms, gargalo de 50 Mb/s, buffer de 2000 pacotes e 200 s por rodada.
A janela média foi calculada descartando os primeiros 20 s, conforme o enunciado.
O ajuste foi feito sobre as 12 médias individuais em escala log-log; as barras do
gráfico mostram o desvio padrão entre as três repetições. Na tabela, `±` também indica
desvio padrão amostral; a coluna de timeouts é o total nas três repetições.

| Probabilidade de perda p | Janela média (pacotes) | Backoffs detectados após 20 s por rodada | Timeouts após 20 s (total) |
|---:|---:|---:|---:|
| 2×10⁻⁴ | 93,529 ± 8,454 | 41,0 ± 6,2 | 0 |
| 10⁻³ | 39,778 ± 2,257 | 127,3 ± 10,2 | 0 |
| 5×10⁻³ | 17,279 ± 1,819 | 274,0 ± 29,2 | 1 |
| 2×10⁻² | 8,321 ± 0,340 | 442,7 ± 5,5 | 67 |

O ajuste resultou em inclinação `−0,52437` (IC 95%: `−0,55032` a `−0,49843`),
portanto `α̂ = 1,9070` (IC 95%: `1,8171` a `2,0063`). O valor teórico de Reno é
`α=2`, correspondente à inclinação `−1/2`; ele está dentro do intervalo estimado.
As médias medidas também ficam próximas da curva de Mathis
`w̄ ≈ 1,22/√p`: as previsões para os quatro pontos são aproximadamente 86,3, 38,6,
17,3 e 8,6 pacotes, respectivamente. A contagem de eventos após os primeiros 20 s
aumenta com p, e os 67 timeouts no ponto `p=0,02` indicam que essa configuração já
inclui recuperações por timeout, não apenas reduções rápidas de janela.

O enunciado menciona `2×10⁵` RTTs na simulação de AIMD. Com RTT de 100 ms, isso
equivale a `20.000 s`, ou aproximadamente 5,56 horas por ponto; cada rodada deste
experimento durou 200 s, cerca de 2.000 RTTs. Repetir três vezes cada ponto permitiu
estimar a variabilidade experimental em cerca de 40 minutos de tempo de execução,
mas a comparação com a simulação deve considerar essa diferença de duração.

## Arquivos e reprodução

Os dados e gráficos da Parte 2 estão em:

- `repeticao-20261206/q20/` e `repeticao-20261206/q100/`
- `repeticao-20261206/p2-q20.png` e `repeticao-20261206/p2-q100.png`

Os dados e gráficos da Parte 4 estão em:

- `resultados/p4/reno-n2-B100/rep1/`, `rep2/` e `rep3/`
- `resultados/p4/p4-cwnd-reno-n2-B100.png` e
  `resultados/p4/p4-decomp-reno-n2-B100.png`

Os dados e o gráfico da Parte 5 estão em:

- `resultados/p5/reno-p2e-4/`, `reno-p1e-3/`, `reno-p5e-3/` e `reno-p2e-2/`,
  cada uma com `rep1/`, `rep2/` e `rep3/`
- `resultados/p5/p5-scaling.png`

Comandos usados, a partir de `trabalho-redes-ig/ig_starter/`:

```bash
sudo modprobe sch_netem
sudo sysctl -w net.ipv4.tcp_no_metrics_save=1

sudo python3 dumbbell.py --n 1 --cc reno --rtt-ms 20 --bw 1.5 \
     --buffer 100 --duration 200 --qmon --ping \
     --out ../../resultados/p2/repeticao-20261206/q100
python3 plot_cwnd.py ../../resultados/p2/repeticao-20261206/q100 \
     -o ../../resultados/p2/repeticao-20261206/p2-q100.png

sudo python3 dumbbell.py --n 1 --cc reno --rtt-ms 20 --bw 1.5 \
     --buffer 20 --duration 200 --qmon --ping \
     --out ../../resultados/p2/repeticao-20261206/q20
python3 plot_cwnd.py ../../resultados/p2/repeticao-20261206/q20 \
     -o ../../resultados/p2/repeticao-20261206/p2-q20.png

for rep in 1 2 3; do
  sudo python3 dumbbell.py --n 2 --cc reno --rtt-ms 40 --bw 10 --buffer 100 \
       --stagger 15 --duration 120 --qmon \
       --out ../../resultados/p4/reno-n2-B100/rep${rep}
done
python3 plot_cwnd.py ../../resultados/p4/reno-n2-B100/rep1 \
     -o ../../resultados/p4/p4-cwnd-reno-n2-B100.png
python3 analisa_p4.py ../../resultados/p4/reno-n2-B100/rep1 \
     ../../resultados/p4/reno-n2-B100/rep2 ../../resultados/p4/reno-n2-B100/rep3 \
     -o ../../resultados/p4/p4-decomp-reno-n2-B100.png

for spec in "0.02 p2e-4" "0.1 p1e-3" "0.5 p5e-3" "2 p2e-2"; do
  read -r loss tag <<< "$spec"
  for rep in 1 2 3; do
    sudo python3 dumbbell.py --n 1 --cc reno --rtt-ms 100 --bw 50 --buffer 2000 \
         --loss "$loss" --duration 200 \
         --out "../../resultados/p5/reno-${tag}/rep${rep}"
  done
done
python3 analisa_p5.py ../../resultados/p5 -o ../../resultados/p5/p5-scaling.png
```
