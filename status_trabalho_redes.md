# Trabalho de Redes 2026/2 · Grupo C

Atualizado em 22/12/2026

Concluímos as Partes 1 a 5 e reunimos as respostas no [relatório](relatório/relatorio.pdf). Na [apresentação preliminar](apresentacao/), mostramos os resultados que tínhamos até então. Não recebemos observações dos professores. Depois da apresentação, voltamos a dois pontos que queríamos entender melhor. Testamos filas menores e repetimos o experimento com dois fluxos para ver quanto a escolha do intervalo de agrupamento afetava a análise.

Os comandos para repetir as medições e gerar os gráficos estão no [README](README.md). Aqui registramos o que fizemos em cada etapa e os problemas que encontramos.

## Preparação da VM

Montamos a primeira VM no VirtualBox 7.2.22, em um computador com Windows 10, Ryzen 7 5700G e 16 GB de RAM. Reservamos quatro CPUs virtuais, 4 GB de RAM e 40 GB de disco para o Ubuntu 24.04.5 LTS. Nas rodadas originais, usamos o kernel 7.0.0-44-generic, Mininet 2.3.0, iperf3 3.16 e Python 3.12.3.

Tivemos dois problemas na instalação. Primeiro, a instalação automática travou depois de rejeitar o usuário `admin`. Depois, percebemos que a imagem era do Ubuntu 26.04. Refizemos a VM com a versão 24.04 e concluímos a instalação manualmente. Para evitar que o VirtualBox cortasse comandos colados no terminal, passamos a acessar a VM por SSH pela porta 2222 do Windows e a transferir os arquivos pelo Git.

O teste `sudo mn --test pingall` terminou sem perdas. Conferimos se o Reno estava disponível e usamos os comandos abaixo para carregar o módulo de rede e evitar que o TCP reaproveitasse métricas das conexões anteriores.

```bash
sudo modprobe sch_netem
sudo sysctl -w net.ipv4.tcp_no_metrics_save=1
```

## Rodadas de 5 e 6 de dezembro

### Fila, atraso e vazão

Rodamos um fluxo Reno por 200 s com cada limite de fila. Repetimos os dois testes no dia seguinte e guardamos os novos dados em [repeticao-20261206](resultados/p2/repeticao-20261206/). Usamos essa segunda rodada nos gráficos do relatório.

| Data | Fila | RTT médio ± desvio padrão | Respostas ao ping | Fila média | Vazão útil |
|---|---:|---:|---:|---:|---:|
| 05/12 | 20 pacotes | 135,4 ± 33,3 ms | 1959 | 14,60 | 1,388 Mb/s |
| 05/12 | 100 pacotes | 607,5 ± 133,9 ms | 1958 | 76,73 | 1,387 Mb/s |
| 06/12 | 20 pacotes | 133,3 ± 28,7 ms | 1969 | 14,60 | 1,415 Mb/s |
| 06/12 | 100 pacotes | 593,2 ± 128,4 ms | 1998 | 76,33 | 1,416 Mb/s |

Calculamos a fila média em pacotes entre 10 e 190 s. Para o RTT, usamos todas as respostas do ping. Nos dois dias, a fila maior acrescentou mais de 450 ms ao tempo de ida e volta, com uma diferença de apenas 0,001 Mb/s na vazão.

Encontramos uma coleta anterior dentro de `resultados/p2/q100/q100`. Removemos a pasta duplicada no commit `6814bc2`. A coleta continua disponível em `3490fbc` e ficou fora das médias.

### Modelo AIMD e divisão da banda

Conferimos os cálculos da Parte 3 com o exemplo das janelas (8, 2) e (4, 1). Ao cortar as duas pela metade, mantivemos a proporção de quatro para um. A previsão de 0,25 se refere à mudança da injustiça entre dois ciclos consecutivos, perto da divisão justa.

Na Parte 4, rodamos dois fluxos Reno três vezes. Quando agrupamos os sinais em 50 ms, só 11 dos 134 eventos envolveram os dois fluxos. A diferença entre o que medimos e a previsão teórica nos levou a testar um agrupamento mais amplo.

### Perda aleatória

Fizemos três rodadas para cada uma das quatro probabilidades de perda. Ajustamos a reta às 12 médias de janela depois de retirar os primeiros 20 s de cada rodada. Obtivemos um expoente de 1,907, com intervalo de confiança de 95% de 1,817 a 2,006. O valor 2 previsto para o Reno está dentro desse intervalo.

## Verificações de 19 e 22 de dezembro

### Picos de RTT e tamanho dos pacotes

Voltamos aos registros de 06/12 porque, com a fila de 20 pacotes, 22 das 1969 respostas passaram dos 180 ms que estimamos para a fila cheia. Os pings 670 e 671 levaram 266 e 257 ms. Nesse trecho, os monitores da fila e da janela ficaram cerca de 125 ms sem registrar amostras.

Em 05/12, o primeiro ping com fila de 100 pacotes levou 1880 ms. Também encontramos um intervalo sem amostras nessa rodada. O Mininet já usava ARP estático e havia enviado dez pings de aquecimento. Faltam registros desses intervalos para identificar a causa dos dois picos.

Para entender a diferença entre os picos de janela previstos e os observados, comparamos o número de pacotes e o total de bytes na fila. Nas amostras de fila cheia de 06/12, os valores mais frequentes foram 27.448 bytes com 20 pacotes e 140.072 bytes com 100. A questão 2.3 mostra como estimamos a contribuição dos pings a partir desses valores.

### Teste do buffer mínimo

A conta do produto banda–atraso dava 2,5 pacotes. Para testar o que acontecia perto desse limite, comparamos filas de 1, 2 e 3 pacotes com uma de 20 na mesma VM. Fizemos uma rodada por configuração em 19/12 e outras duas em 22/12, todas de 60 s.

| Fila | Vazão média | RTT médio |
|---:|---:|---:|
| 1 pacote | 1,2695 Mb/s | 23,0 ms |
| 2 pacotes | 1,3841 Mb/s | 27,5 ms |
| 3 pacotes | 1,4146 Mb/s | 33,1 ms |
| 20 pacotes | 1,4127 Mb/s | 130,1 ms |

Com três pacotes, a vazão ficou a 0,13% da referência e o RTT caiu para cerca de um quarto. Foi a menor fila que atendeu ao critério que usamos, uma diferença de vazão inferior a 1%.

Repetimos [uma das medições com três pacotes](resultados/p2/complemento-20261222/rep1/q3/) porque o relógio da VM recuou 2,48 s nos arquivos da fila e da janela. Guardamos a tentativa original e usamos a [nova medição](resultados/p2/complemento-20261222/substituicao/q3/) no cálculo das médias.

### Cinco novas rodadas com dois fluxos

Mantivemos os parâmetros de rede da Parte 4. Como usamos outra VM nas cinco rodadas de 22/12, calculamos os intervalos de confiança separadamente para cada série. Demos o mesmo peso a cada rodada.

| Série | Agrupamento | Eventos com dois fluxos | Ciclos válidos | Razão geométrica | IC de 95% |
|---|---:|---:|---:|---:|---:|
| 06/12 | 50 ms | 11 de 134 | 100 | 0,893 | 0,588 a 1,357 |
| 06/12 | 160 ms | 50 de 91 | 64 | 0,577 | 0,184 a 1,814 |
| 22/12 | 50 ms | 13 de 136 | 87 | 0,705 | 0,535 a 0,928 |
| 22/12 | 160 ms | 53 de 93 | 55 | 0,440 | 0,312 a 0,620 |

Nas duas séries, ao ampliar o intervalo, passamos a contar mais eventos com reação dos dois fluxos e obtivemos razões menores. Mesmo quando dois sinais caem no mesmo intervalo, as janelas podem ter diminuído em proporções diferentes. Essa distinção é importante para interpretar a previsão de 0,25.

### Contagem de perdas

Ao revisar a Parte 5, comparamos os descartes do `netem`, as retransmissões do iperf3 e os sinais do detector. A maior diferença apareceu na menor probabilidade de perda. Nas três rodadas, o iperf3 registrou 3257 retransmissões nos primeiros 20 intervalos e 96 nos demais. Depois dos 20 s iniciais, contamos 123 sinais, dos quais 37 foram aumentos do limiar `ssthresh`. Mantivemos as 12 rodadas no ajuste.

## Ambiente dos testes complementares

Usamos QEMU com aceleração WHPX, quatro CPUs virtuais, 3 GiB de RAM e Ubuntu 24.04.5 com kernel 6.8.0-155-generic. Com o `vmstat`, acompanhamos a ociosidade da CPU por segundo. O menor valor foi 75% nos testes de fila e 70% nas cinco rodadas com dois fluxos. Nessas cinco rodadas, medimos de 9,577 a 9,585 Mb/s no enlace de 10 Mb/s.

Para localizar as coletas, usamos a data de Brasília nos nomes das pastas. A VM de 22/12 gravou os horários em UTC.

- Em [19/12](resultados/p2/complemento-20261219/), copiamos os scripts da revisão `726ecca` para uma pasta fora do Git. Por isso a revisão aparece como desconhecida nos metadados.
- Em 22/12, usamos a revisão `7557af0` nas [duas séries de fila](resultados/p2/complemento-20261222/) e nas [cinco rodadas da Parte 4](resultados/p4/complemento-20261222/). Registramos a revisão e a repetição ao exportar os dados. Para repetir o teste com problema de relógio, usamos a versão atualizada do script de coleta.

Também fizemos dois testes rápidos, de 7 e 6 s, para conferir a gravação dos arquivos das Partes 4 e 5. No primeiro, a estimativa de 11,085 Mb/s ultrapassou a capacidade do enlace de 10 Mb/s. Reservamos esses testes para conferir o funcionamento dos scripts. As análises usam as rodadas completas de 135 e 200 s.

## Entrega

- [x] Reunimos as respostas, as contribuições e a declaração de uso de IA no relatório.
- [x] Conferimos os gráficos e os comandos de reprodução.
- [x] Preparamos o PDF, os gráficos avulsos, o ZIP de código e dados e o [pacote de fontes do relatório](relatório/relatorio-fonte.zip).
- [ ] Enviar o PDF, o ZIP do código e as imagens separadas pelo Classroom, com o link do repositório, até 23/12.
