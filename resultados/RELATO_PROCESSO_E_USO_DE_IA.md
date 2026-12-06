# Relato do processo e do uso de inteligência artificial

## 1. Objetivo e escopo

Este documento descreve, em ordem, o trabalho realizado até aqui nas Partes 2 a 5
do projeto de Redes sobre bufferbloat, AIMD e geometria da informação. Registra
como os experimentos foram configurados, quais dados e análises foram produzidos,
como reproduzi-los e em quais etapas houve apoio de uma ferramenta de inteligência
artificial (IA).

Este relato complementa, mas não substitui, o enunciado em
[`main.tex`](trabalho-redes-ig/enunciado/main.tex) nem o rascunho das respostas em
[`rascunho-respostas-parte2.md`](resultados/p2/rascunho-respostas-parte2.md).
As conclusões ainda são preliminares e devem ser revisadas pelo grupo antes de
serem usadas no relatório final.

## 2. Ambiente e ponto de partida

O trabalho foi executado em uma máquina virtual Ubuntu já preparada para os
experimentos. As informações registradas para o ambiente são:

- Ubuntu 24.04.5 LTS, kernel 7.0.0-44-generic;
- Mininet 2.3.0, iperf3 3.16 e Python 3.12.3;
- máquina virtual com 4 CPUs, 4096 MB de memória e 40 GB de disco;
- código inicial do trabalho em `trabalho-redes-ig/ig_starter/`.

A configuração da máquina virtual e a instalação inicial das ferramentas
precederam este relato. O estado do ambiente e as observações de reprodutibilidade
estão também em [`status_trabalho_redes.md`](status_trabalho_redes.md).

Antes das rodadas, foram carregados os módulos e aplicado o parâmetro de kernel
necessários:

```bash
sudo modprobe sch_netem
sudo sysctl -w net.ipv4.tcp_no_metrics_save=1
```

O `sch_netem` permite aplicar atraso e perdas configurados. O parâmetro
`tcp_no_metrics_save=1` evita reutilizar métricas TCP salvas entre execuções.
Esses comandos precisam ser repetidos após reiniciar a VM, conforme o registro
do ambiente.

O script `dumbbell.py` fornecido no projeto cria a topologia, configura os
emissores e o gargalo e salva arquivos CSV, JSON e, quando solicitados, dados da
fila e do ping. O script `plot_cwnd.py` produz gráficos das janelas e das
medições auxiliares. Os novos scripts e alterações usados nas análises são
descritos nas seções seguintes.

## 3. Parte 2 — Bufferbloat

### 3.1 Rodadas

Foram feitas rodadas de 200 segundos com um fluxo TCP Reno, RTT de propagação de
20 ms e gargalo de 1,5 Mb/s. Os dois limites de fila avaliados foram 20 e 100
pacotes. Para conservar os dados anteriores, uma repetição adicional foi salva
em `resultados/p2/repeticao-20261206/`.

Exemplo de execução, a partir de `trabalho-redes-ig/ig_starter/`:

```bash
sudo python3 dumbbell.py --n 1 --cc reno --rtt-ms 20 --bw 1.5 \
     --buffer 20 --duration 200 --qmon --ping \
     --out ../../resultados/p2/repeticao-20261206/q20
python3 plot_cwnd.py ../../resultados/p2/repeticao-20261206/q20 \
     -o ../../resultados/p2/repeticao-20261206/p2-q20.png
```

Para a outra configuração, `--buffer 20` e os nomes `q20` foram substituídos
por `--buffer 100` e `q100`. `--qmon` registra a ocupação da fila e `--ping`
registra o RTT observado durante a rodada. Os dados brutos e os gráficos ficaram
junto com essas pastas.

### 3.2 Interpretação feita

O gargalo usa uma fila `pfifo` limitada pelo parâmetro `--buffer`, aplicada à
interface `s1-eth2`; o atraso de propagação é aplicado à saída do emissor
`h1-eth0`. Essa separação também evita que o TCP Small Queues do kernel limite
prematuramente os pacotes que chegam à fila do gargalo.

Para relacionar fila e RTT, foi usado o tempo de serialização de um pacote de
1500 bytes no enlace de 1,5 Mb/s: aproximadamente 8 ms por pacote. Com RTT de
propagação de 20 ms e fila média de 14,60 pacotes para q=20, a estimativa é
136,8 ms; a medição média foi 133,3 ms. Para q=100, a fila média de 76,33
pacotes implica estimativa de 630,6 ms; a medição foi 593,2 ms. A aproximação
não coincide exatamente com a medição porque a fila e o ping são amostrados
separadamente e em períodos diferentes.

Na repetição, o RTT médio foi 133,3 ± 28,7 ms para q=20 e 593,2 ± 128,4 ms
para q=100. As vazões recebidas ficaram praticamente iguais (1,415 e
1,416 Mb/s), apesar do aumento expressivo do RTT com a fila maior. O resultado
ilustra que aumentar o buffer pode aumentar o atraso sem elevar a capacidade
do gargalo.

Também foi calculado o BDP para RTT de propagação de 20 ms:
`1,5 Mb/s × 0,020 s = 30.000 bits`, equivalente a cerca de 2,5 pacotes de
1500 bytes. A regra sugere aproximadamente 3 pacotes como estimativa de buffer
mínimo, mas as rodadas realizadas com q=20 e q=100 não testam diretamente se
um buffer tão pequeno mantém o enlace ocupado.

Os resultados completos e as ressalvas das respostas 2.1–2.4 estão no
rascunho citado na seção 1. Em particular, o maior RTT observado em q=20 foi
266 ms, acima da estimativa simplificada de 180 ms; esse ponto foi registrado
como algo que merece novas repetições, e não como um valor típico já explicado.

## 4. Parte 3 — Verificações teóricas e computacionais

As expressões de injustiça, ineficiência e distância de Itakura–Saito foram
conferidas com os cálculos descritos no enunciado e com as funções de
[`ig_metrics.py`](trabalho-redes-ig/ig_starter/ig_metrics.py). Para
`x=(8,2)`, `c=10` e `μ=(1,1)`, foram obtidos `U=0,446287`, `I=0` e
`D_IS=0,446287`. Ao reduzir as janelas pela metade, para `x=(4,1)`, a injustiça
permaneceu igual (`U=0,446287`), enquanto a ineficiência passou a `0,386294`.
Isso verifica que a injustiça é invariante a uma escala comum das janelas.

Para `x=(1+u,1-u)`, foi usada a expressão `U=-ln(1-u²)` e foram comparados os
valores para `u=0,20`, `0,10` e `0,05` com `u²`. Para desvios pequenos,
`U` se aproxima de `u²`. Portanto, se Reno contrai o desvio por
`β=1/2` a cada ciclo, a razão de injustiças tende a `β²=0,25`, não a `β`.
Essa previsão também foi confrontada com `simula_aimd.py`, que reportou
0,250005 no último ciclo apresentado.

## 5. Parte 4 — Decomposição e eventos de perda

### 5.1 Código e experimentos

Foi implementada a função `detect_backoffs` em
[`ig_metrics.py`](trabalho-redes-ig/ig_starter/ig_metrics.py), que identifica
reduções de janela de um fluxo a partir de mudanças de `ssthresh` e, como
alternativa, de quedas abruptas de `cwnd`. Ela também classifica como timeout
uma redução cuja janela chega a dois pacotes ou menos. A implementação trata o
caso observado nos dados em que `ss -tin` deixa `ssthresh` vazio antes de
apresentar seu primeiro valor finito. Foram adicionados quatro testes focados
para esses comportamentos.

Foram feitas três repetições com dois fluxos Reno, RTT de 40 ms, gargalo de
10 Mb/s, buffer de 100 pacotes e inícios separados por 15 s. Cada execução
usou 120 s de duração após o início do segundo fluxo:

```bash
for rep in 1 2 3; do
  sudo python3 dumbbell.py --n 2 --cc reno --rtt-ms 40 --bw 10 --buffer 100 \
       --stagger 15 --duration 120 --qmon \
       --out "../../resultados/p4/reno-n2-B100/rep${rep}"
done
```

O BDP é aproximadamente 33,33 pacotes; somando o buffer, foi usada a capacidade
de referência `c ≈ 133,33` pacotes. A decomposição e as estatísticas foram
calculadas por [`analisa_p4.py`](trabalho-redes-ig/ig_starter/analisa_p4.py).
Os eventos próximos foram agrupados em uma janela de 50 ms (RTT de 40 ms mais
um intervalo de amostragem), e a janela posterior foi observada um RTT depois
do último sinal detectado.

### 5.2 Resultados e limitações

A soma média das janelas antes das perdas detectadas foi 127,89, 127,93 e
126,59 pacotes nas três repetições, próxima, mas inferior, à referência
`c≈133,33`. O maior erro numérico da identidade `D=U+I` na série analisada foi
`2,442×10⁻¹⁵`, consistente com arredondamento.

Foram agrupados 134 eventos válidos: 123 atingiram um fluxo e 11 atingiram
ambos. A razão geométrica estimada entre ciclos foi 0,893, com IC de 95% de
0,588 a 1,357, distante da previsão `β²=0,25`. A média aritmética das médias
por repetição foi 6,526, também com grande variabilidade. Como a maioria dos
eventos atingiu apenas um fluxo e a medição posterior inclui a recuperação
gradual PRR, esses resultados não isolam adequadamente ciclos de perda
sincronizada. Essa limitação está explicitada no rascunho e deve acompanhar
qualquer interpretação desses números.

Os resultados e gráficos estão em `resultados/p4/`; o gráfico de cwnd foi
produzido com `plot_cwnd.py` e a decomposição com:

```bash
python3 analisa_p4.py \
     ../../resultados/p4/reno-n2-B100/rep1 \
     ../../resultados/p4/reno-n2-B100/rep2 \
     ../../resultados/p4/reno-n2-B100/rep3 \
     -o ../../resultados/p4/p4-decomp-reno-n2-B100.png
```

## 6. Parte 5 — Lei de escala janela × perda

### 6.1 Rodadas e análise

Foram feitas três rodadas para cada uma de quatro probabilidades de perda, com
um fluxo Reno, RTT de 100 ms, gargalo de 50 Mb/s, buffer de 2000 pacotes e
200 s por rodada. O argumento `--loss` é expresso em porcentagem; assim, os
valores passados ao programa foram 0,02%, 0,1%, 0,5% e 2%, correspondentes às
probabilidades `p=2×10⁻⁴`, `10⁻³`, `5×10⁻³` e `2×10⁻²`.

Exemplo do padrão de execução para os quatro pontos e três repetições:

```bash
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

O analisador [`analisa_p5.py`](trabalho-redes-ig/ig_starter/analisa_p5.py)
calcula a média de `cwnd_pkts` depois de descartar os primeiros 20 s, conta
backoffs e timeouts e ajusta uma reta às 12 médias individuais em escala
log-log. O gráfico mostra as médias por ponto com desvio padrão entre
repetições, o ajuste experimental e a curva teórica de Mathis.

### 6.2 Resultados

| Probabilidade `p` | Janela média (pacotes) | Backoffs detectados após 20 s, média por rodada | Timeouts após 20 s, total |
|---:|---:|---:|---:|
| 2×10⁻⁴ | 93,529 ± 8,454 | 41,0 ± 6,2 | 0 |
| 10⁻³ | 39,778 ± 2,257 | 127,3 ± 10,2 | 0 |
| 5×10⁻³ | 17,279 ± 1,819 | 274,0 ± 29,2 | 1 |
| 2×10⁻² | 8,321 ± 0,340 | 442,7 ± 5,5 | 67 |

O ajuste estimou inclinação `−0,52437` (IC 95%: `−0,55032` a `−0,49843`) e
expoente `α̂=1,9070` (IC 95%: `1,8171` a `2,0063`). O valor previsto para Reno,
`α=2`, está dentro do intervalo. As janelas medidas também são próximas às
previsões de `1,22/√p`: aproximadamente 86,3, 38,6, 17,3 e 8,6 pacotes para os
quatro pontos. No ponto de perda de 2%, os 67 timeouts após 20 s indicam que
uma parcela das recuperações ocorreu por timeout.

O enunciado compara com uma simulação de `2×10⁵` RTTs. Para RTT de 100 ms,
isso equivale a 20.000 s, ou cerca de 5,56 horas por ponto. Cada rodada deste
experimento durou 200 s (aproximadamente 2.000 RTTs); as 12 rodadas somam cerca
de 40 minutos de execução, sem contar processamento e preparação.

## 7. Como a IA foi utilizada

Um assistente de IA integrado ao Copilot SDK no VS Code foi usado como apoio ao
trabalho. A utilização registrada incluiu:

1. **Leitura e organização do enunciado e do estado do projeto:** ajudou a
   transformar as tarefas pendentes em etapas e a localizar os dados, scripts
   e respostas já existentes.
2. **Apoio às respostas teóricas:** auxiliou a conferir as expressões e
   organizar os cálculos das Partes 2 e 3 em texto explicativo.
3. **Implementação e análise de código:** auxiliou na implementação de
   `detect_backoffs`, nos analisadores das Partes 4 e 5 e nos testes do detector.
   As decisões e a interpretação dos resultados foram confrontadas com o
   enunciado, o código, os dados gravados e as execuções dos programas.
4. **Execução e reprodução:** apoiou a preparação e execução dos comandos das
   rodadas, preservando as saídas em pastas de resultados; depois executou os
   analisadores para obter tabelas, estatísticas e gráficos.
5. **Documentação:** ajudou a redigir o rascunho de respostas, atualizar o
   status do trabalho e produzir este relato do processo.
6. **Verificação:** auxiliou a executar os quatro testes focados do detector e
   verificações de sintaxe/alterações. Os resultados numéricos foram lidos das
   saídas dos scripts e dos arquivos experimentais, e não inventados para
   preencher o relatório.

A IA não substitui a revisão do grupo nem deve ser apresentada como autora das
decisões experimentais ou como garantia de que os resultados estão corretos.
O grupo deve revisar o código, os dados brutos, os cálculos, as limitações e a
redação final; deve também ajustar esta declaração às regras de divulgação de
uso de IA estabelecidas pela disciplina. A configuração inicial da VM e o
código-base foram fornecidos/preparados antes das alterações documentadas aqui.

## 8. Arquivos e validações

Principais arquivos produzidos ou usados:

- respostas preliminares: [`resultados/p2/rascunho-respostas-parte2.md`](resultados/p2/rascunho-respostas-parte2.md);
- andamento: [`status_trabalho_redes.md`](status_trabalho_redes.md);
- métricas e detector: [`ig_metrics.py`](trabalho-redes-ig/ig_starter/ig_metrics.py);
- analisadores: [`analisa_p4.py`](trabalho-redes-ig/ig_starter/analisa_p4.py) e
  [`analisa_p5.py`](trabalho-redes-ig/ig_starter/analisa_p5.py);
- dados e gráficos da Parte 2: `resultados/p2/`;
- dados e gráficos da Parte 4: `resultados/p4/`;
- dados e gráfico da Parte 5: `resultados/p5/`, incluindo
  [`p5-scaling.png`](resultados/p5/p5-scaling.png).

Os quatro testes do detector passaram. Também foram feitas verificações de
sintaxe dos arquivos Python alterados e `git diff --check`, sem erros
reportados. As Partes 6 e 7 (bônus), a revisão final das respostas, a
incorporação ao relatório acadêmico e os demais itens de entrega ainda ficam
sob responsabilidade do grupo.
