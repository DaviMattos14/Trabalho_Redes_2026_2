# Trabalho de Redes 2026/2: resumo de andamento

**Tema:** Mininet, bufferbloat e geometria da informação do AIMD
**Atualizado em:** 06/12/2026
---

## 1. Onde estou (resumo)

- [x] **Parte 1 - Configuração do ambiente:** concluída
- [x] **Parte 2 - Bufferbloat:** experimentos feitos; rascunho das respostas 2.1 a 2.4 em `resultados/p2/rascunho-respostas-parte2.md`
- [x] **Parte 3 - Aquecimento teórico e computacional:** cálculos conferidos com `ig_metrics.py` e `simula_aimd.py`; respostas em rascunho
- [x] **Parte 4 - Decomposição pitagórica:** três rodadas, gráficos, detector e estimativa inicial concluídos; interpretação ainda precisa ser revisada
- [x] **Parte 5 - Leis de escala janela × perda:** 12 rodadas concluídas; análise e gráfico gerados
- [ ] **Partes 6 e 7 - Bônus:** opcionais, não iniciadas

As Partes 2 a 5 já têm dados e respostas preliminares. A análise da Parte 4 indica muitas perdas não sincronizadas, o que limita a comparação direta com a previsão $\beta^2$. Na Parte 5, o ajuste estimou $\hat\alpha=1{,}907$ (IC 95%: 1,817–2,006), compatível com a previsão de Reno, $\alpha=2$.

---

## 2. Ambiente usado (para a seção de reprodutibilidade do relatório)

- **Máquina física:** Windows 10, AMD Ryzen 7 5700G (8 núcleos, 16 threads), 16 GB de RAM
- **Virtualização:** VirtualBox 7.2.22, VM com 4 CPUs, 4096 MB de RAM e 40 GB de disco
- **Sistema na VM:** Ubuntu 24.04.5 LTS, kernel 7.0.0-44-generic (registrado no `metadata.json` das rodadas)
- **Ferramentas:** Mininet 2.3.0, iperf3 3.16, Python 3.12.3
- **Acesso à VM:** SSH pelo Windows (redirecionamento de porta 2222 → 22 no VirtualBox); o git leva os arquivos entre a VM e o Windows

> **Observação:** a versão do kernel (7.0) é mais nova que a do lançamento original do Ubuntu 24.04. Isso deve ser declarado no relatório.

### Configuração do kernel a repetir sempre que a VM for religada

Não persiste após reiniciar.

```bash
sudo modprobe sch_netem
sudo modprobe sch_red
sudo modprobe tcp_scalable
sudo sysctl -w net.ipv4.tcp_no_metrics_save=1
```

- **Confirmado:** `sch_netem` carregado (`lsmod`); algoritmos disponíveis `reno cubic`; `tcp_no_metrics_save = 1`.
- **Não confirmado:** `sch_red` e `tcp_scalable` (o `sch_red` só é necessário com `--red`, usado nos bônus).

---

## 3. O que já foi feito

### Parte 1 (ambiente)

- Instalada a VM com Ubuntu 24.04.5 em modo manual.
- Instalados: mininet, openvswitch, iperf, iperf3, ethtool, git, numpy, pandas, matplotlib.
- Teste do Mininet: `sudo mn --test pingall` com 0% de perda.
- Código base (`ig_starter`) presente no repositório, em `trabalho-redes-ig/ig_starter/`.

### Organização do repositório

- **Código base:** `trabalho-redes-ig/ig_starter/`; a alteração em `ig_metrics.py` implementa o TODO exigido na Parte 4, e `analisa_p4.py` gera a análise reprodutível.
- **Tudo que é gerado** (dados e gráficos) fica em `resultados/`, na raiz.

### Parte 2 (experimentos)

Comandos usados, a partir de `ig_starter/`:

```bash
sudo python3 dumbbell.py --n 1 --cc reno --rtt-ms 20 --bw 1.5 \
     --buffer 100 --duration 200 --qmon --ping \
     --out ../../resultados/p2/q100

python3 plot_cwnd.py ../../resultados/p2/q100 \
     -o ../../resultados/p2/p2-q100.png
```

O mesmo vale para `q20`, trocando `--buffer 100` por `--buffer 20` e os nomes de saída.

Arquivos gerados e versionados:

- `resultados/p2/p2-q100.png` e `resultados/p2/p2-q20.png`
- `resultados/p2/q100/` e `resultados/p2/q20/`, cada uma com `flow1.csv`, `queue.csv`, `ping.txt`, `iperf_flow1.json` e `metadata.json`

**Valores medidos:**

| | q=100 | q=20 |
|---|---|---|
| RTT médio do ping | 607,5 ms | 135,4 ms |
| Desvio padrão do RTT | 133,9 ms | 33,3 ms |
| Amostras de ping | 1958 | 1959 |
| Fila média (pacotes)\* | 76,7 | 14,6 |

\* Média de `backlog_pkts` em `queue.csv`, com 10 s < t < 190 s.

Pacotes descartados no gargalo com q=20 (do `metadata.json`): 223.

Uma repetição adicional de q=20 e q=100 foi feita em 06/12/2026 e está em
`resultados/p2/repeticao-20261206/`. As respostas preliminares, usando essa repetição,
estão em `resultados/p2/rascunho-respostas-parte2.md`.

**Leituras aproximadas feitas visualmente nos gráficos (a confirmar):**

| | q=100 | q=20 |
|---|---|---|
| cwnd no pico (pacotes) | ~96 a 97 | ~22 a 23 |
| cwnd no vale (pacotes) | ~47 a 48 | ~11 |
| Máximo da fila | 100 | 20 |
| Duração de um dente | ~30 s | ~1,5 s |

**Cálculos à mão já feitos:**

- Tempo de transmissão de um pacote de 1500 B a 1,5 Mb/s: 8 ms.
- BDP (RTT mínimo de 20 ms): 30.000 bits = 2,5 pacotes.

---

## 4. Problemas encontrados e soluções

- **Instalação desassistida do VirtualBox:** falhou com o usuário `admin` (nome reservado pelo Ubuntu) e depois travou em "Preparing Ubuntu...". Solução: criar a VM de novo marcando "Pular instalação desassistida" e instalar de forma manual, com usuário que não seja `admin` nem `root`.
- **ISO errada:** foi instalada por engano uma ISO do Ubuntu 26.04. O enunciado garante apenas o 24.04, então a VM foi refeita com a ISO correta.
- **Copiar e colar do VirtualBox:** não funcionou (faltam os Guest Additions). Solução adotada: acessar a VM por SSH pelo Windows.
- **Blocos longos colados no terminal:** colar blocos com comentários embaralhou comandos (um `sysctl` chegou cortado). Solução: colar um comando por vez e conferir o resultado (por exemplo, `sysctl net.ipv4.tcp_no_metrics_save`).
- **Pasta duplicada na Parte 2:** apareceu `resultados/p2/q100/q100`, de uma rodada anterior (arquivos diferentes dos da pasta externa). Foi removida do projeto (commit `6814bc2`) e continua no histórico do git (commit `3490fbc`). Os parâmetros dessa rodada não foram comparados com os da rodada usada.

---

## 5. O que falta fazer

### Parte 2 (2,5 pontos): respostas escritas

- [x] **2.1–2.4** Respostas preliminares no rascunho; falta revisar e incorporar ao relatório final.

**Pontos a discutir no relatório:**

- RTT com q=100 acima de ~820 ms em alguns picos (até ~1000 ms, e um valor próximo de 1900 ms no início da rodada); causa ainda não investigada (ver `ping.txt`).
- Pico da cwnd com q=100 um pouco abaixo de BDP+q; causa não investigada.
- Na repetição de 06/12, o RTT máximo de q=20 foi 266 ms, acima da estimativa de 180 ms; conferir em novas rodadas.
- A repetição adicional reduz, mas não elimina, a limitação de poucas amostras por configuração.

### Parte 3 (1,0 ponto)

- [x] **3.1–3.2** Cálculos verificados numericamente e respostas preliminares adicionadas ao rascunho.

### Parte 4 (4,0 pontos)

- [x] Três repetições de n=2 Reno, C=10 Mb/s, RTT 40 ms, B=100 e stagger de 15 s, em `resultados/p4/reno-n2-B100/`.
- [x] Gráficos `p4-cwnd-reno-n2-B100.png` e `p4-decomp-reno-n2-B100.png` gerados em `resultados/p4/`.
- [x] `detect_backoffs` implementado e testado em `ig_metrics.py`.
- [x] Estimativa preliminar da razão por ciclo com IC 95% adicionada ao rascunho; maioria das perdas detectadas atingiu apenas um fluxo, então a comparação com β² exige discussão.

### Parte 5 (2,5 pontos)

- [x] Rodar n=1, RTT 100 ms, 50 Mb/s, buffer 2000, 200 s, com perda p = 2e-4, 1e-3, 5e-3 e 2e-2 (3 repetições cada; cerca de 40 min de máquina). Atenção: `--loss` é em porcento.
- [x] Gráfico `p5-scaling.png` (log-log, reta teórica e barras de erro) e estimativa do expoente α; comparar com a lei de Mathis.
- [x] Respostas preliminares 5.1 e 5.2 no rascunho; a contagem de timeouts para p=0,02 e a diferença entre 200 s e 2×10⁵ RTTs estão discutidas.

### Partes 6 e 7

Bônus de até 2,0 pontos no total (opcionais).

### Entrega e organização

- [ ] `README.md` no repositório explicando como reproduzir cada gráfico, e licenças para código e dados.
- [ ] Link do repositório na primeira página do relatório (e testá-lo).
- [ ] Relatório em PDF, com as respostas numeradas (2.1, 3.2, 5.1...).
- [ ] Gráficos também enviados como arquivos separados no Google Classroom; código em um ZIP.
- [ ] Slides da apresentação preliminar (16 ou 18/12).
- [ ] Declaração de contribuição de cada membro do grupo.
- [ ] Declarar no relatório o uso de ferramentas de IA (obrigatório).

---
