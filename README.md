# Trabalho de Redes 2026/2 · Grupo C · IC/UFRJ

O grupo estudou o atraso causado pela fila do gargalo, a divisão de banda entre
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
Para usar três repetições na Parte 4 como na primeira série do grupo, rode
`sudo REPS=3 ./run_p4.sh`. O arquivo `ig_starter/run_p4.sh` é o exemplo
original da disciplina. O script da raiz usa a configuração do relatório.

Cada script cria sua pasta em `execucoes/` e recusa uma pasta de parte já
existente para preservar as coletas. Para outra série, passe um novo diretório
como primeiro argumento aos três scripts e ao `plot_all.sh`.
A cada rodada, `valida_rodada.py` confere se o iperf3 recebeu dados e se houve
amostras de janela. Também mostra a vazão útil e a menor porcentagem de CPU
ociosa por segundo. A leitura inicial do `vmstat` resume o período desde o
boot e fica fora dessa conta. Nas rodadas antigas sem `cpu.txt`, o CSV deixa a
ociosidade em branco e preserva a carga do último minuto.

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

A primeira rodada está diretamente em `resultados/p2/q20` e `resultados/p2/q100`.
Para a questão 2.3, o programa conta as amostras de fila cheia após 20 s,
identifica o total de bytes mais frequente e busca a janela mais próxima em
até 10 ms. Para a questão 2.4, usa a coleta de 19/12 e as duas séries de 22/12.
Cada rodada válida tem o mesmo peso na média. Houve um recuo de 2,48 s no relógio
durante a coleta de `complemento-20261222/rep1/q3`. O programa conserva a linha
da tentativa no inventário `rodadas.csv` e usa `complemento-20261222/substituicao/q3`
na análise do buffer mínimo.

### Parte 4

```bash
python3 "$codigo/plot_cwnd.py" "$p4/rep1" -o graficos/p4-cwnd-reno-n2-B100.png
python3 "$codigo/analisa_p4.py" "$p4"/rep* \
    -o graficos/p4-decomp-reno-n2-B100.png --detail graficos/p4-detalhe.png
python3 "$codigo/analisa_p4.py" "$p4"/rep* --group-ms 160 --after-ms 160
```

O primeiro ajuste agrupa os sinais em 50 ms e espera mais 40 ms após o último
sinal de cada evento. O segundo usa 160 ms para os dois parâmetros.
As cinco repetições de `resultados/p4/complemento-20261222/` foram feitas em
outra VM. Para obter os intervalos dessa série, execute os dois comandos a seguir.

```bash
python3 "$codigo/analisa_p4.py" resultados/p4/complemento-20261222/rep*
python3 "$codigo/analisa_p4.py" resultados/p4/complemento-20261222/rep* --group-ms 160 --after-ms 160
```

### Parte 5

```bash
python3 "$codigo/analisa_p5.py" resultados/p5 -o graficos/p5-scaling.png
```

O ajuste usa as médias após 20 s. O script também mostra os descartes acumulados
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
