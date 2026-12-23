# Trabalho de Redes 2026/2 · Grupo C · IC/UFRJ

Estudamos o atraso causado pela fila do gargalo, a divisão de banda entre
dois fluxos TCP Reno e a relação entre perda aleatória e janela de congestionamento.
O [repositório](https://github.com/DaviMattos14/Trabalho_Redes_2026_2) reúne o
[enunciado](trabalho-redes-ig/enunciado/enunciado.pdf), o
[código](trabalho-redes-ig/ig_starter/), os [dados brutos](resultados/) e o
[registro das medições](status_trabalho_redes.md).

## Gerar os gráficos com os dados salvos

Na raiz do projeto, use Bash e Python 3 com NumPy, pandas e Matplotlib. Em Ubuntu
24.04, instale as dependências com `sudo apt install python3-numpy python3-pandas python3-matplotlib`.
Para usar outro interpretador, defina a variável `PYTHON` com o caminho do executável.
Se o programa de extração do ZIP remover as permissões de execução, rode
`chmod +x run_p2.sh run_p4.sh run_p5.sh plot_all.sh` uma vez.

```bash
./plot_all.sh
```

Esse comando dispensa Mininet e gera os seis gráficos do relatório em
`graficos/`. O terminal mostra as estimativas e os intervalos de confiança.
O arquivo `graficos/rodadas.csv` resume vazão, capacidade e indicadores de CPU.
O arquivo `graficos/p2.csv` reúne as medidas de fila, janela e RTT.

| Saída | Dados usados |
|---|---|
| `p2-q20.png` e `p2-q100.png` | Rodadas de 06/12 em `resultados/p2/repeticao-20261206/` |
| `p4-cwnd-reno-n2-B100.png` | Janelas e fila da primeira rodada original da Parte 4 |
| `p4-decomp-reno-n2-B100.png` | Injustiça, ineficiência e distância na mesma rodada |
| `p4-detalhe.png` | Ampliação de 19 a 32 s com os sinais do detector |
| `p5-scaling.png` | Quatro probabilidades de perda e três rodadas por probabilidade |

## Coletar novas medições

Use uma VM Linux dedicada ao experimento. O Mininet limpa a topologia anterior
antes de criar a próxima. Execute uma parte por vez. No Ubuntu 24.04, além das
bibliotecas acima, prepare o ambiente com os comandos abaixo.

```bash
sudo apt install mininet openvswitch-switch iperf3 ethtool git iputils-ping procps
sudo systemctl start openvswitch-switch
sudo modprobe sch_netem
```

Se o módulo não estiver instalado, consulte o [guia do Mininet no projeto](trabalho-redes-ig/ig_starter/README.md).
Para conferir a lista de comandos sem iniciar a coleta, use por exemplo
`./run_p4.sh --dry-run`. Execute os scripts da raiz do projeto.

```bash
sudo ./run_p2.sh
sudo ./run_p4.sh
sudo ./run_p5.sh
./plot_all.sh execucoes novos-graficos
```

| Parte | Configuração | Tempo de tráfego |
|---|---|---|
| 2 | Duas rodadas de 200 s com cada fila de 100 e 20 pacotes. Três séries de 60 s por fila de 3, 2, 20 e 1 pacote | 25 min 20 s |
| 4 | Cinco rodadas com dois fluxos Reno, intervalo inicial de 15 s e 120 s com os dois ativos | 11 min 15 s |
| 5 | Três rodadas de 200 s por probabilidade. A opção `--loss` recebe 0,02%, 0,1%, 0,5% e 2% | 40 min |

A montagem e a limpeza da rede acrescentam alguns segundos por rodada.
Para repetir a configuração das nossas três primeiras rodadas da Parte 4, rode
`sudo REPS=3 ./run_p4.sh`. O arquivo `ig_starter/run_p4.sh` é o exemplo
original da disciplina. O script da raiz usa a configuração do relatório.

Cada script cria sua pasta em `execucoes/` e recusa uma pasta de parte já
existente para preservar as coletas. Para outra série, passe um novo diretório
como primeiro argumento aos três scripts e ao `plot_all.sh`.
O script `valida_rodada.py` confere se o iperf3 recebeu dados e se o monitor
registrou a janela TCP. Em `graficos/rodadas.csv`, reunimos a vazão útil e a
menor ociosidade da CPU por rodada. Nas coletas antigas, em que registramos
apenas a carga do último minuto, a coluna de ociosidade fica em branco.

## Conferir as análises separadamente

A partir da raiz, defina os caminhos e execute os comandos da parte desejada.

```bash
codigo=trabalho-redes-ig/ig_starter
p4=resultados/p4/reno-n2-B100
mkdir -p graficos
```

### Parte 2

```bash
python3 "$codigo/analisa_p2.py" resultados/p2 --csv graficos/p2.csv
for q in 20 100; do
    python3 "$codigo/plot_cwnd.py" "resultados/p2/repeticao-20261206/q$q" -o "graficos/p2-q$q.png"
done
```

Guardamos os dados de 05/12 em `resultados/p2/q20` e `resultados/p2/q100`.
Na questão 2.3, comparamos o volume em bytes mais frequente na fila cheia
com a janela TCP registrada no mesmo instante ou até 10 ms antes ou depois.

Na questão 2.4, usamos uma rodada de 19/12 e duas de 22/12 por tamanho de
fila. Repetimos um teste de três pacotes porque o relógio da VM recuou 2,48 s.
A tentativa original continua em `complemento-20261222/rep1/q3` e aparece
em `rodadas.csv`. Para a média, usamos `complemento-20261222/substituicao/q3`.

### Parte 4

```bash
python3 "$codigo/plot_cwnd.py" "$p4/rep1" -o graficos/p4-cwnd-reno-n2-B100.png
python3 "$codigo/analisa_p4.py" "$p4"/rep* \
    -o graficos/p4-decomp-reno-n2-B100.png --detail graficos/p4-detalhe.png
python3 "$codigo/analisa_p4.py" "$p4"/rep* --group-ms 160 --after-ms 160
```

O primeiro ajuste agrupa os sinais em 50 ms e espera mais 40 ms após o último
sinal de cada evento. O segundo usa 160 ms para os dois parâmetros.
Fizemos as cinco repetições de `resultados/p4/complemento-20261222/` em
outra VM. Para obter os intervalos dessa série, execute os dois comandos a seguir.

```bash
python3 "$codigo/analisa_p4.py" resultados/p4/complemento-20261222/rep*
python3 "$codigo/analisa_p4.py" resultados/p4/complemento-20261222/rep* --group-ms 160 --after-ms 160
```

### Parte 5

```bash
python3 "$codigo/analisa_p5.py" resultados/p5 -o graficos/p5-scaling.png
```

Ajustamos a reta às médias de janela dos últimos 180 s de cada rodada. O script também mostra os descartes acumulados
na fila filha do `netem`, as retransmissões do iperf3 no início e no restante da
rodada e os sinais do detector após 20 s. A contagem de descartes cobre a rodada
inteira. Os metadados preservam apenas o contador final.

## Testes

```bash
(cd trabalho-redes-ig/ig_starter && python3 -m unittest discover -s tests -v)
```

## Licenças

- Código original do projeto: [MIT](LICENSE).
- Dados e gráficos produzidos neste projeto: [Creative Commons Atribuição 4.0
  Internacional (CC BY 4.0)](resultados/LICENSE).

Essas licenças não substituem nem alteram as condições de materiais de terceiros
incluídos ou referenciados no repositório, como o enunciado da disciplina e
dependências externas. Ao reutilizar dados ou gráficos, mantenha a atribuição ao
trabalho e indique alterações, conforme a CC BY 4.0.
