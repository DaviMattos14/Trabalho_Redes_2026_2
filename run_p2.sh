#!/usr/bin/env bash
# Duas rodadas principais e três séries curtas para a questão 2.4.
set -euo pipefail
cd -- "$(dirname -- "$0")"
source trabalho-redes-ig/ig_starter/rodadas.sh
preparar p2 "$@"
for rep in 1 2; do
    for q in 100 20; do
        medir "rep$rep/q$q" "$rep" --n 1 --rtt-ms 20 --bw 1.5 \
            --buffer "$q" --duration 200 --qmon --ping
    done
done
for rep in 1 2 3; do
    for q in 3 2 20 1; do
        medir "complemento/rep$rep/q$q" "$rep" --n 1 --rtt-ms 20 --bw 1.5 \
            --buffer "$q" --duration 60 --qmon --ping
    done
done
