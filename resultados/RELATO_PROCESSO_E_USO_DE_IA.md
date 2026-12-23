# Como usamos inteligência artificial no trabalho de Redes

Usamos o Copilot no VS Code e o Codex em diferentes etapas do trabalho. No início, o Copilot nos ajudou a organizar as questões do enunciado, conferir os cálculos e implementar parte da análise em Python. Na revisão final, usamos o Codex para executar testes complementares no Mininet, conferir os resultados e revisar o texto e os gráficos.

## Código e experimentos

Partimos do [código fornecido pela disciplina](../trabalho-redes-ig/ig_starter/). Já tínhamos preparado a VM original com Ubuntu e Mininet quando começamos a usar o assistente para organizar e executar as rodadas.

Na Parte 2, usamos a IA para preparar os comandos de coleta e comparar as séries de RTT, fila e janela. Quando encontramos um ping de 266 ms com a fila de 20 pacotes, voltamos aos arquivos de 06/12. A comparação dos horários mostrou que os dois monitores tinham parado de registrar amostras quase ao mesmo tempo. Esse foi o motivo de tratarmos a interrupção da coleta como uma possível explicação para o pico.

Na Parte 3, conferimos com o [código de métricas](../trabalho-redes-ig/ig_starter/ig_metrics.py) as contas que fizemos para as janelas (8, 2) e (4, 1). Também usamos a IA para revisar a demonstração da invariância de escala e a aproximação da injustiça perto da divisão justa.

Nas Partes 4 e 5, o Copilot ajudou na implementação de `detect_backoffs`, dos testes do detector e dos programas de análise. No início de uma conexão, o Linux pode deixar o campo `ssthresh` vazio. Incluímos um teste para conferir como o detector reage quando o primeiro valor aparece.

## Revisão dos resultados

Com o Codex, executamos os testes de fila em outra VM Ubuntu e repetimos cinco vezes o experimento com dois fluxos. Durante uma das medições com três pacotes, o relógio da VM recuou. Guardamos os arquivos, repetimos a coleta e registramos a substituição no [histórico do trabalho](../status_trabalho_redes.md).

Também usamos o Codex para comparar dois intervalos de agrupamento na [análise da Parte 4](../trabalho-redes-ig/ig_starter/analisa_p4.py). Ao mudar de 50 para 160 ms, alguns sinais que antes contávamos separadamente passaram a fazer parte do mesmo evento. Isso mudou a razão entre ciclos nas duas séries. Por esse motivo, apresentamos os resultados dos dois agrupamentos no relatório.

Na [Parte 5](../trabalho-redes-ig/ig_starter/analisa_p5.py), a comparação entre as saídas do iperf3 e os registros do TCP nos ajudou a perceber que a contagem de sinais do detector incluía aumentos de `ssthresh`. Separamos esses sinais das retransmissões e dos descartes na discussão da questão 5.2.

## Redação e entrega

Usamos IA para organizar o [rascunho das respostas](p2/rascunho-respostas-parte2.md), redigir e revisar trechos do relatório e da documentação. Na etapa final, o Codex também gerou os gráficos a partir dos arquivos de coleta, automatizou os comandos de reprodução e conferiu os pacotes de entrega.

Os dados das [Partes 2](p2/), [4](p4/) e [5](p5/) estão no repositório. No [README](../README.md), explicamos como refazer os cálculos e os gráficos a partir desses arquivos.
