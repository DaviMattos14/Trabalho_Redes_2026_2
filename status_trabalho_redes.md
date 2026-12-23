# Trabalho de Redes 2026/2: resumo de andamento

**Tema:** Mininet, bufferbloat e geometria da informação do AIMD
**Atualizado em 22/12/2026**
---

## 1. Andamento

O [relatório](relatório/relatorio.pdf) identifica os cinco integrantes e seus DREs e reúne as respostas 2.1 a 5.2. O [pacote de fontes](relatório/relatorio-fonte.zip) contém o LaTeX, a classe e as seis imagens usadas no PDF.

- **Parte 2.** As duas rodadas de 200 s por configuração mostram o mesmo efeito. Na repetição de 06/12, o RTT médio passou de 133,3 a 593,2 ms, com vazão praticamente constante. Os testes de 19/12 e 22/12 comparam quatro limites de fila.
- **Parte 3.** A questão 3.1 demonstra a invariância por escala. A questão 3.2 relaciona o desvio quadrático à previsão de 0,25 por ciclo.
- **Parte 4.** Repetimos a análise principal e a de sensibilidade em duas séries independentes, com três e cinco rodadas. A estimativa depende do agrupamento e a comparação com o modelo sincronizado segue inconclusiva.
- **Parte 5.** As 12 rodadas produziram um expoente de 1,907, com intervalo de 95% de 1,817 a 2,006. O relatório detalha as contagens e a precisão por nível de perda.
- **Apresentação.** O PDF está em `apresentacao/`. O grupo informou que não houve observações dos professores.
- **Partes 6 e 7.** Bônus opcionais sem resultados registrados.

## 2. Ambiente das rodadas originais

- **Máquina física:** Windows 10, AMD Ryzen 7 5700G (8 núcleos, 16 threads), 16 GB de RAM
- **Virtualização:** VirtualBox 7.2.22, VM com 4 CPUs, 4096 MB de RAM e 40 GB de disco
- **Sistema na VM:** Ubuntu 24.04.5 LTS, kernel 7.0.0-44-generic (registrado no `metadata.json` das rodadas)
- **Ferramentas:** Mininet 2.3.0, iperf3 3.16, Python 3.12.3
- **Acesso à VM:** SSH pelo Windows (redirecionamento de porta 2222 → 22 no VirtualBox); o git leva os arquivos entre a VM e o Windows

O relatório identifica separadamente o kernel das rodadas originais e o do teste complementar.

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

## 5. Verificações de 19/12

### Fila e pico de RTT

Na repetição de 06/12 com fila de 20 pacotes, 22 de 1969 respostas passaram de 180 ms. Os pings 670 e 671 registraram 266 e 257 ms. O pico coincidiu com lacunas de 123,1 ms na fila e 129,8 ms na janela TCP. Os registros permitem localizar a anomalia, mas não identificar sua causa.

### Teste complementar da questão 2.4

Os 24 arquivos de `resultados/p2/complemento-20261219/` vieram de uma VM temporária QEMU com aceleração WHPX, Ubuntu 24.04.5, kernel 6.8.0-155-generic, 4 vCPUs e 3 GiB de RAM. Cada diretório contém os cinco registros habituais e `cpu.txt`, gerado com `vmstat -w 1`. A primeira linha de valores do vmstat resume o período desde o boot e foi excluída da avaliação por segundo.

A VM recebeu cópias de `dumbbell.py` e `cwnd_monitor.py` da revisão `726ecca9f6e2fed05a2e73f9474ab5b7e662feea`. Os hashes SHA-256 dos dois arquivos foram conferidos com os originais. Como a pasta na VM estava fora do Git, os metadados registram a revisão como desconhecida. A saída `complemento/` da VM foi copiada para a pasta datada acima.

Para repetir a partir de `ig_starter/`, use uma pasta nova de saída e mantenha a ordem das rodadas.

```bash
sudo modprobe sch_netem
sudo sysctl -w net.ipv4.tcp_no_metrics_save=1
saida=$(mktemp -d)
for q in 3 2 20 1; do
  pasta="$saida/q$q"
  mkdir -p "$pasta"
  vmstat -w 1 > "$pasta/cpu.txt" &
  monitor=$!
  sudo python3 dumbbell.py --n 1 --cc reno --rtt-ms 20 --bw 1.5 --buffer "$q" --duration 60 --qmon --ping --out "$pasta"
  kill "$monitor"
done
```

Uma rodada por limite indicou vazões de 1,275, 1,380, 1,415 e 1,412 Mb/s para 1, 2, 3 e 20 pacotes, respectivamente. Três pacotes atingiram vazão próxima à referência de 20, sem comprovar ocupação contínua.

### Reanálise da Parte 4

O comando do README para `analisa_p4.py` mantém o agrupamento de 50 ms e a leitura posterior de 40 ms. Acrescente `--detail resultados/p4/p4-detalhe.png` na raiz para gerar o trecho anotado da primeira rodada. Acrescente `--group-ms 160 --after-ms 160` para repetir a análise exploratória.

| Agrupamento | Eventos com dois fluxos | Ciclos válidos | Razão geométrica | IC de 95% |
|---|---:|---:|---:|---:|
| 50 ms | 11 de 134 | 100 | 0,893 | 0,588 a 1,357 |
| 160 ms | 50 de 91 | 64 | 0,577 | 0,184 a 1,814 |

## 6. Revisão e coletas de 22/12

### Ambiente e rastreabilidade

Repetimos o teste de 60 s por limite de fila e executamos mais cinco rodadas da Parte 4 com as mesmas configurações de rede da série original. A nova VM QEMU usou aceleração WHPX, quatro CPUs virtuais, 3 GiB de RAM, Ubuntu 24.04.5 e kernel 6.8.0-155-generic. As pastas seguem a data de Brasília. Os novos metadados registram o relógio da VM em UTC.

Para as duas séries curtas e as cinco rodadas da Parte 4, a VM recebeu os arquivos de coleta da revisão `7557af0`. O procedimento de exportação registrou a revisão e a repetição no `metadata.json`, pois o diretório na VM não tinha o histórico Git. Os arquivos de fila, janela, RTT, vazão e CPU foram preservados.

### Questões 2.2 a 2.4

- A primeira resposta de 1880 ms de 05/12 coincidiu com uma lacuna na coleta da fila. A configuração usa ARP estático e dez pings prévios. A causa do pico segue em aberto.
- Nas amostras de fila cheia de 06/12 após 20 s, os volumes de bytes mais frequentes foram 27.448 e 140.072. O script `analisa_p2.py` cruza esses registros com a janela mais próxima, com tolerância de 10 ms.
- O registro de tempo em `resultados/p2/complemento-20261222/rep1/q3` recuou de 28,2427 s para 25,7658 s na fila. A mesma anomalia apareceu em `flow1.csv`. Essa tentativa foi preservada e excluída da comparação. A medição de substituição ficou em `substituicao/q3` no mesmo diretório datado. Usamos o script da entrega, com a repetição identificada diretamente pelo programa e a saída de ping gravada pelo próprio processo. A cópia da VM estava fora do Git.
- O critério de comparação é uma diferença de vazão média inferior a 1% em relação ao limite de 20 pacotes. Isso não comprova que o enlace esteve ocupado a cada instante.

| Fila | Vazão média em Mb/s | RTT médio em ms |
|---|---:|---:|
| 1 | 1,2695 | 23,0 |
| 2 | 1,3841 | 27,5 |
| 3 | 1,4146 | 33,1 |
| 20 | 1,4127 | 130,1 |

### Parte 4

A série de `resultados/p4/complemento-20261222/` é analisada separadamente. O ambiente mudou em relação às três rodadas de 06/12. A estimativa em cada ambiente dá o mesmo peso a cada rodada, usa a média dos logaritmos e calcula o IC de 95% com a distribuição t de Student. A unidade de repetição é a rodada, não cada ciclo.

| Agrupamento | Eventos com dois fluxos | Ciclos válidos | Razão geométrica | IC de 95% |
|---|---:|---:|---:|---:|
| 50 ms | 13 de 136 | 87 | 0,705 | 0,535 a 0,928 |
| 160 ms | 53 de 93 | 55 | 0,440 | 0,312 a 0,620 |

A vazão agregada ficou entre 9,577 e 9,585 Mb/s e a ociosidade de CPU foi de pelo menos 70% nas amostras por segundo.

### Parte 5

A questão 5.2 separa os contadores finais do netem, as retransmissões do iperf3 e os sinais de mudança de janela. Na menor probabilidade, o iperf3 registrou 3257 retransmissões nos 20 primeiros intervalos das três rodadas e 96 nos demais. Os dados posteriores ao aquecimento produziram 123 sinais, incluindo 37 aumentos de limiar. As 12 rodadas originais permanecem no ajuste.

### Testes de funcionamento

Após a coleta, usamos duas execuções curtas para conferir a gravação dos arquivos pelo código atualizado. Na configuração da Parte 4 foram 7 s, incluindo 2 s de intervalo entre fluxos. Na da Parte 5 foram 6 s. Essas execuções serviram apenas para verificar os scripts e ficaram fora das séries experimentais. Na primeira, dividir os bytes por apenas 7 s deu 11,085 Mb/s para um enlace de 10 Mb/s. Essa estimativa ultrapassa a capacidade nominal e mostra a limitação de aplicar a duração programada a uma coleta tão curta. Para as análises usamos as rodadas completas de 135 e 200 s.

## 7. Entrega

- [x] README, licenças, autores, DREs, contribuições e declaração de uso de IA.
- [x] Comandos de reprodução na raiz do projeto e monitoramento de CPU nas novas coletas.
- [x] Relatório em PDF, fontes em ZIP, gráficos avulsos e código com dados em ZIP.
- [ ] Enviar o PDF, o ZIP do código e as imagens separadas ao Classroom e informar o link do repositório até 23/12.
