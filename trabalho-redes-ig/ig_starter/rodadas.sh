# Funções compartilhadas pelos scripts de coleta. Execute em uma VM dedicada.
preparar() {
    codigo=trabalho-redes-ig/ig_starter
    pasta="${2:-execucoes}/$1"
    simular=0
    if [[ ${2:-} == --dry-run && $# -eq 2 ]]; then
        simular=1
        pasta="execucoes/$1"
        return 0
    fi
    if (( EUID != 0 )); then
        echo "Execute com sudo em uma VM com Mininet." >&2
        return 1
    fi
    if (( $# > 2 )); then
        echo "Uso: $0 [diretorio-base]" >&2
        return 2
    fi
    for programa in python3 vmstat iperf3 ovs-vsctl ethtool tc ss mn ping; do
        command -v "$programa" >/dev/null || { echo "Falta $programa" >&2; return 1; }
    done
    python3 -c 'import mininet'
    ovs-vsctl --timeout=5 show >/dev/null
    mkdir -p -- "$(dirname -- "$pasta")"
    # Evita misturar rodadas de duas execuções ou substituir os originais.
    mkdir -- "$pasta" || { echo "Escolha outra pasta de saída." >&2; return 1; }
    echo "Gravando em $pasta"
}

medir() (
    local destino="$pasta/$1" rep="$2" monitor
    shift 2
    local comando=(python3 "$codigo/dumbbell.py" --cc reno --out "$destino" --repeticao "$rep" "$@")
    if (( simular )); then
        printf '%q ' "${comando[@]}"
        printf '\n'
        return 0
    fi
    mkdir -p -- "$destino"
    echo "Início de $destino"
    LC_ALL=C vmstat -w 1 > "$destino/cpu.txt" &
    monitor=$!
    trap 'kill "$monitor" 2>/dev/null || true; wait "$monitor" 2>/dev/null || true' EXIT
    "${comando[@]}"
    python3 "$codigo/valida_rodada.py" "$destino"
)
