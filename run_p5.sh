#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
source trabalho-redes-ig/ig_starter/rodadas.sh
preparar p5 "$@"
# O nome da pasta indica a probabilidade. O netem recebe porcentagens.
for par in 2e-4:0.02 1e-3:0.1 5e-3:0.5 2e-2:2; do
    for rep in 1 2 3; do
        medir "reno-p${par%:*}/rep$rep" "$rep" --n 1 --rtt-ms 100 --bw 50 \
            --buffer 2000 --duration 200 --loss "${par#*:}"
    done
done
