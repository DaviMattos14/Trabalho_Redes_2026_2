#!/usr/bin/env bash
# Dois fluxos Reno. Use sudo REPS=3 ./run_p4.sh para o desenho original.
set -euo pipefail
cd -- "$(dirname -- "$0")"
source trabalho-redes-ig/ig_starter/rodadas.sh
reps=${REPS:-5}
[[ $reps =~ ^[345]$ ]] || { echo 'Use REPS=3, 4 ou 5.' >&2; exit 2; }
preparar p4 "$@"
for ((rep=1; rep<=reps; rep++)); do
    medir "reno-n2-B100/rep$rep" "$rep" --n 2 --rtt-ms 40 --bw 10 \
        --buffer 100 --stagger 15 --duration 120 --qmon
done
