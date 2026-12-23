#!/usr/bin/env python3
"""Confere os números das questões 2.2 a 2.4 a partir das rodadas gravadas."""

import argparse
import json
import math
from pathlib import Path

import pandas as pd

from plot_cwnd import load_ping
from valida_rodada import resumo


def medidas(pasta, fim):
    meta = json.loads((pasta / "metadata.json").read_text(encoding="utf8"))
    ping = load_ping(pasta / "ping.txt", meta["inicio_epoch"])
    fila = pd.read_csv(pasta / "queue.csv")
    trecho = fila.loc[fila.t_s.between(10, fim), "backlog_pkts"]
    b = meta["args"]["buffer"]
    if ping.empty or trecho.empty:
        raise ValueError(f"registro incompleto em {pasta}")
    cheias = fila[(fila.t_s > 20) & (fila.backlog_pkts == b)]
    frequencias = cheias.backlog_bytes.value_counts()
    moda = int(frequencias.index[0]) if len(cheias) else None
    janela = None
    if moda is not None:
        fluxo = pd.read_csv(pasta / "flow1.csv")
        if not fila.t_s.is_monotonic_increasing or not fluxo.t_s.is_monotonic_increasing:
            raise ValueError(f"relógio recuou em {pasta}, confira a coleta antes de alinhar")
        perto = pd.merge_asof(cheias[cheias.backlog_bytes == moda], fluxo, on="t_s",
                              direction="nearest", tolerance=0.010)
        janela = perto.cwnd_pkts.median()
    return {
        "pasta": pasta.as_posix(),
        "B": b,
        "vazao_Mbps": resumo(pasta)["vazao_Mbps"],
        "RTT_ms": ping.rtt_ms.mean(), "desvio_ms": ping.rtt_ms.std(),
        "max_ms": ping.rtt_ms.max(), "respostas": len(ping),
        "acima_20_mais_8B": int((ping.rtt_ms > 20 + 8 * b).sum()),
        "fila_media": trecho.mean(), "ocupada_pct": 100 * (trecho > 0).mean(),
        "descartes": fila.dropped.max(), "cheias_apos_20s": len(cheias),
        "moda_bytes": moda, "cwnd_mediana_na_moda": janela,
        "frequencia_moda": int(frequencias.iloc[0]) if len(cheias) else 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", type=Path)
    parser.add_argument("--csv", type=Path, required=True)
    args = parser.parse_args()
    raiz = args.pasta
    if (raiz / "repeticao-20261206").exists():
        principais = [raiz, raiz / "repeticao-20261206"]
        curtas = [raiz / "complemento-20261219", *sorted(raiz.glob("complemento-20261222/rep*"))]
    else:
        principais = [raiz / "rep1", raiz / "rep2"]
        curtas = sorted(raiz.glob("complemento/rep*"))
    linhas = [medidas(p / f"q{b}", 190) for p in principais for b in (20, 100)]
    print(pd.DataFrame(linhas).round(3).to_string(index=False))
    extras = []
    for p in curtas:
        for b in (1, 2, 3, 20):
            pasta = p / f"q{b}"
            # O relógio recuou no primeiro q3 de 22/12. A tentativa foi preservada.
            if pasta == raiz / "complemento-20261222/rep1/q3":
                pasta = raiz / "complemento-20261222/substituicao/q3"
            extras.append(medidas(pasta, 55))
    pd.DataFrame(linhas + extras).to_csv(args.csv, index=False)
    if extras:
        print("Teste de 60 s por limite de fila. Médias entre rodadas e IC de 95% da vazão.")
        for b, grupo in pd.DataFrame(extras).groupby("B"):
            v = grupo.vazao_Mbps
            intervalo = ""
            if len(v) == 3:
                margem = 4.3026527299 * v.std() / math.sqrt(3)
                intervalo = f", IC [{v.mean()-margem:.4f}, {v.mean()+margem:.4f}]"
            print(f"B={b}, n={len(v)}, {v.mean():.4f} Mb/s{intervalo}, "
                  f"RTT {grupo.RTT_ms.mean():.2f} ms, ocupada {grupo.ocupada_pct.mean():.2f}%")


if __name__ == "__main__":
    main()
