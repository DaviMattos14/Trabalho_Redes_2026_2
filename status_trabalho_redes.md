# Trabalho de Redes 2026/2: resumo de andamento

**Tema:** Mininet, bufferbloat e geometria da informação do AIMD
**Atualizado em:** 05/12/2026
**Repositório:** <https://github.com/DaviMattos14/Trabalho_Redes_2026_2>

---

## 1. Onde estou (resumo)

- [x] **Parte 1 - Configuração do ambiente:** concluída
- [ ] **Parte 2 - Bufferbloat:** experimentos feitos e enviados ao GitHub; faltam as respostas escritas (2.1 a 2.4)
- [ ] **Parte 3 - Aquecimento teórico e computacional:** não iniciada
- [ ] **Parte 4 - Decomposição pitagórica:** não iniciada
- [ ] **Parte 5 - Leis de escala janela × perda:** não iniciada
- [ ] **Partes 6 e 7 - Bônus:** opcionais, não iniciadas

Em relação ao cronograma sugerido no enunciado (Partes 1 e 2 até 02/12), estou um pouco atrasado: a Parte 2 ainda está sem as respostas.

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

- **Código base:** `trabalho-redes-ig/ig_starter/` (não alterar; nada gerado entra aí).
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

- [ ] **2.1** Em que interface fica o buffer e em qual fica o atraso de propagação (material já coletado no `metadata.json` e no cabeçalho do `dumbbell.py`); resumir com minhas palavras por que o atraso fica no emissor.
- [ ] **2.2** RTT médio e desvio para q=20 e q=100; relação entre RTT e ocupação da fila e conferência com os dados.
- [ ] **2.3** Janela no pico e no vale; comparar o pico com BDP+q e a razão vale/pico com β = 1/2.
- [ ] **2.4** Por que buffer grande aumenta o atraso sem aumentar a vazão; menor buffer que mantém o gargalo ocupado (regra B = RTT × C).

**Pontos a discutir no relatório:**

- RTT com q=100 acima de ~820 ms em alguns picos (até ~1000 ms, e um valor próximo de 1900 ms no início da rodada); causa ainda não investigada (ver `ping.txt`).
- Pico da cwnd com q=100 um pouco abaixo de BDP+q; causa não investigada.
- Conclusões só valem se a diferença for maior que a variação entre repetições; hoje há uma rodada por configuração.

### Parte 3 (1,0 ponto)

- [ ] **3.1** Conferir à mão e com `ig_metrics.py` os exemplos x=(8,2) e x=(4,1) com c=10; mostrar que U(λx) = U(x).
- [ ] **3.2** n=2, x=(1+u, 1−u): calcular U para u = 0,2; 0,1; 0,05 e comparar com u²; explicar por que a razão por ciclo é β² e não β.

### Parte 4 (4,0 pontos)

- [ ] Rodar n=2, Reno, C=10 Mb/s, RTT 40 ms, B=100, fluxos escalonados de 15 s, pelo menos 3 repetições (duração mínima: 120 s depois do início do último fluxo).
- [ ] Gráficos `p4-cwnd-reno-n2-B100.png` e `p4-decomp-reno-n2-B100.png`.
- [ ] Implementar `detect_backoffs` em `ig_metrics.py` (TODO do código base).
- [ ] Estimar a razão U(m+1)/U(m) por ciclo e comparar com β² = 0,25, com IC de 95%.

### Parte 5 (2,5 pontos)

- [ ] Rodar n=1, RTT 100 ms, 50 Mb/s, buffer 2000, 200 s, com perda p = 2e-4, 1e-3, 5e-3 e 2e-2 (3 repetições cada; cerca de 40 min de máquina). Atenção: `--loss` é em porcento.
- [ ] Gráfico `p5-scaling.png` (log-log, reta teórica e barras de erro) e estimativa do expoente α; comparar com a lei de Mathis.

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
