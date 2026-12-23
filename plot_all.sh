#!/usr/bin/env bash
# Gera os gráficos do relatório com os registros salvos, sem Mininet.
set -euo pipefail
cd -- "$(dirname -- "$0")"
dados=${1:-resultados}
saida=${2:-graficos}
python=${PYTHON:-python3}
codigo=trabalho-redes-ig/ig_starter
mkdir -p -- "$saida"
"$python" "$codigo/valida_rodada.py" "$dados" --csv "$saida/rodadas.csv"
"$python" "$codigo/analisa_p2.py" "$dados/p2" --csv "$saida/p2.csv"
p2="$dados/p2/repeticao-20261206"
if [[ ! -d "$p2" ]]; then p2="$dados/p2/rep2"; fi
for q in 20 100; do
    "$python" "$codigo/plot_cwnd.py" "$p2/q$q" -o "$saida/p2-q$q.png"
done
p4="$dados/p4/reno-n2-B100"
"$python" "$codigo/plot_cwnd.py" "$p4/rep1" -o "$saida/p4-cwnd-reno-n2-B100.png"
"$python" "$codigo/analisa_p4.py" "$p4"/rep* -o "$saida/p4-decomp-reno-n2-B100.png" \
    --detail "$saida/p4-detalhe.png"
"$python" "$codigo/analisa_p4.py" "$p4"/rep* --group-ms 160 --after-ms 160
extra="$dados/p4/complemento-20261222"
if [[ -d "$extra" ]]; then
    echo "Parte 4 — série complementar em outra VM"
    "$python" "$codigo/analisa_p4.py" "$extra"/rep*
    "$python" "$codigo/analisa_p4.py" "$extra"/rep* --group-ms 160 --after-ms 160
fi
"$python" "$codigo/analisa_p5.py" "$dados/p5" -o "$saida/p5-scaling.png"
