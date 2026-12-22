# Trabalho de Redes 2026/2

Experimentos sobre bufferbloat, controle de congestionamento TCP e geometria da
informação do AIMD, realizados com Mininet. O repositório reúne o código de
experimentos e análise, os dados brutos e os gráficos das Partes 2, 4 e 5.

## Estrutura

- [`trabalho-redes-ig/ig_starter/`](trabalho-redes-ig/ig_starter/): scripts de
  simulação, coleta e análise. O [README do código](trabalho-redes-ig/ig_starter/README.md)
  descreve os requisitos e o uso completo.
- [`trabalho-redes-ig/enunciado/`](trabalho-redes-ig/enunciado/): enunciado do
  trabalho e fontes LaTeX.
- [`resultados/`](resultados/): dados das rodadas, metadados, respostas
  preliminares e gráficos.
- [`status_trabalho_redes.md`](status_trabalho_redes.md): acompanhamento do
  trabalho e notas sobre o ambiente experimental.

## Requisitos

Para regenerar os gráficos a partir dos dados já versionados, use Python 3 com
NumPy, pandas e Matplotlib. Não é necessário executar o Mininet novamente.

Para repetir os experimentos, use Linux (testado em Ubuntu 24.04) com Mininet,
Open vSwitch, iperf/iperf3 e os pacotes Python acima. Os experimentos criam
interfaces de rede e, portanto, precisam ser executados com `sudo`. Consulte
[`ig_starter/README.md`](trabalho-redes-ig/ig_starter/README.md) para a
instalação e os parâmetros dos experimentos.

## Regenerar os gráficos

Execute os comandos abaixo na raiz do repositório. Eles recriam os PNGs usando
os dados CSV/JSON que já estão em `resultados/`.

### Parte 2 — bufferbloat

Gráficos originais:

```bash
python3 trabalho-redes-ig/ig_starter/plot_cwnd.py resultados/p2/q100 \
  -o resultados/p2/p2-q100.png
python3 trabalho-redes-ig/ig_starter/plot_cwnd.py resultados/p2/q20 \
  -o resultados/p2/p2-q20.png
```

Gráficos da repetição de 06/12/2026:

```bash
python3 trabalho-redes-ig/ig_starter/plot_cwnd.py \
  resultados/p2/repeticao-20261206/q100 \
  -o resultados/p2/repeticao-20261206/p2-q100.png
python3 trabalho-redes-ig/ig_starter/plot_cwnd.py \
  resultados/p2/repeticao-20261206/q20 \
  -o resultados/p2/repeticao-20261206/p2-q20.png
```

Os gráficos incluem a janela de congestionamento; quando disponíveis nos dados,
também mostram a fila e o RTT do ping.

Teste complementar do buffer mínimo (questão 2.4), com rodadas de 60 s e
filas de 1, 2, 3 e 20 pacotes. Os dados estão em
`resultados/p2/complemento-20261219/`. Para repetir, a partir de
`trabalho-redes-ig/ig_starter/` (exige Mininet e `sudo`):

```bash
saida=$(mktemp -d)
for q in 3 2 20 1; do
  pasta="$saida/q$q"
  mkdir -p "$pasta"
  vmstat -w 1 > "$pasta/cpu.txt" &
  monitor=$!
  sudo python3 dumbbell.py --n 1 --cc reno --rtt-ms 20 --bw 1.5 \
    --buffer "$q" --duration 60 --qmon --ping --out "$pasta"
  kill "$monitor"
done
```

### Parte 4 — decomposição e fluxos Reno

O gráfico da janela de congestionamento usa a primeira repetição:

```bash
python3 trabalho-redes-ig/ig_starter/plot_cwnd.py \
  resultados/p4/reno-n2-B100/rep1 \
  -o resultados/p4/p4-cwnd-reno-n2-B100.png
```

O gráfico de decomposição e o resumo estatístico usam as três repetições:

```bash
python3 trabalho-redes-ig/ig_starter/analisa_p4.py \
  resultados/p4/reno-n2-B100/rep1 \
  resultados/p4/reno-n2-B100/rep2 \
  resultados/p4/reno-n2-B100/rep3 \
  -o resultados/p4/p4-decomp-reno-n2-B100.png
```

Para gerar também a ampliação da primeira repetição (19 a 32 s), acrescente
`--detail resultados/p4/p4-detalhe.png` ao comando acima. Para a análise de
sensibilidade com agrupamento de 160 ms, acrescente
`--group-ms 160 --after-ms 160`.

### Parte 5 — escala janela × perda

O script lê automaticamente as quatro taxas de perda e suas três repetições:

```bash
python3 trabalho-redes-ig/ig_starter/analisa_p5.py resultados/p5 \
  -o resultados/p5/p5-scaling.png
```

Para gerar novos dados em vez de reutilizar os versionados, execute as
simulações Mininet descritas no README de `ig_starter`; em seguida, passe os
diretórios gerados aos scripts de análise correspondentes.

## Licenças

- Código original do projeto: [MIT](LICENSE).
- Dados e gráficos produzidos neste projeto: [Creative Commons Atribuição 4.0
  Internacional (CC BY 4.0)](resultados/LICENSE).

Essas licenças não substituem nem alteram as condições de materiais de terceiros
incluídos ou referenciados no repositório, como o enunciado da disciplina e
dependências externas. Ao reutilizar dados ou gráficos, mantenha a atribuição ao
trabalho e indique alterações, conforme a CC BY 4.0.
