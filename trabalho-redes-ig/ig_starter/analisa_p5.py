#!/usr/bin/env python3
"""Ajusta a lei janela-perda da Parte 5 a partir das repeticoes gravadas."""

from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ig_metrics import detect_backoffs

T_CRIT_95_DF10 = 2.228138852


def contadores(run_dir, meta):
    """Separa o contador acumulado da fila e as retransmissões por intervalo."""
    # HTB e netem contam o mesmo descarte. Leia apenas a fila filha.
    _, _, fila = meta["qdisc_gargalo"].partition("qdisc netem ")
    contador = re.search(r"dropped (\d+)", fila)
    if not contador:
        raise ValueError(f"contador de descartes ausente em {run_dir}")
    with open(os.path.join(run_dir, "iperf_flow1.json")) as arquivo:
        intervalos = json.load(arquivo)["intervals"]
    # iperf3 usa intervalos nominais de 1 s. Há pequenos desvios no relógio.
    retrans = [item["sum"]["retransmits"] for item in intervalos]
    return int(contador[1]), sum(retrans[:20]), sum(retrans[20:])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results_dir", help="diretorio raiz que contem reno-*/rep*/")
    parser.add_argument("-o", "--output", required=True, help="arquivo PNG do grafico")
    args = parser.parse_args()

    observations = []
    for metadata_path in sorted(glob.glob(os.path.join(args.results_dir, "reno-*", "rep*", "metadata.json"))):
        run_dir = os.path.dirname(metadata_path)
        with open(metadata_path) as f:
            meta = json.load(f)
        probability = float(meta["args"]["loss"]) / 100.0
        df = pd.read_csv(os.path.join(run_dir, "flow1.csv"))
        steady = df[(df["t_s"] >= 20.0) & df["cwnd_pkts"].notna()]
        if steady.empty:
            raise RuntimeError(f"sem amostras apos 20 s em {run_dir}")
        backoffs, timeouts = detect_backoffs(df["t_s"], df["cwnd_pkts"], df["ssthresh_pkts"])
        drops, inicio, resto = contadores(run_dir, meta)
        observations.append({
            "drops": drops, "inicio": inicio, "resto": resto,
            "aumentos": int(((df["ssthresh_pkts"].diff() > 0) & (df["t_s"] >= 20)).sum()),
            "p": probability,
            "wbar": float(steady["cwnd_pkts"].mean()),
            "events": int(np.count_nonzero(backoffs >= 20.0)),
            "events_total": int(backoffs.size),
            "timeouts": int(np.count_nonzero(timeouts >= 20.0)),
            "run_dir": run_dir,
        })

    probabilities = sorted({item["p"] for item in observations})
    if len(probabilities) != 4:
        raise RuntimeError(f"esperados quatro valores de p; encontrados {probabilities}")
    counts = [sum(item["p"] == p for item in observations) for p in probabilities]
    if any(count != 3 for count in counts):
        raise RuntimeError(f"sao necessarias tres repeticoes por p; contagens={counts}")

    p = np.asarray(probabilities)
    means = np.asarray([
        np.mean([item["wbar"] for item in observations if item["p"] == value])
        for value in p
    ])
    stds = np.asarray([
        np.std([item["wbar"] for item in observations if item["p"] == value], ddof=1)
        for value in p
    ])

    x = np.log([item["p"] for item in observations])
    y = np.log([item["wbar"] for item in observations])
    slope, intercept = np.polyfit(x, y, 1)
    residuals = y - (intercept + slope * x)
    dof = len(y) - 2
    slope_se = math.sqrt(float(np.sum(residuals**2) / dof / np.sum((x - x.mean()) ** 2)))
    slope_ci = (slope - T_CRIT_95_DF10 * slope_se, slope + T_CRIT_95_DF10 * slope_se)
    if slope >= 0 or slope_ci[1] >= 0:
        raise RuntimeError(f"inclinacao esperada negativa, estimada {slope:.4g} com IC {slope_ci}")
    alpha = -1.0 / slope
    alpha_ci = (-1.0 / slope_ci[0], -1.0 / slope_ci[1])

    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    ax.errorbar(p, means, yerr=stds, fmt="o", capsize=4, label="Linux Reno (média ± desvio padrão)")
    p_line = np.logspace(np.log10(p.min()), np.log10(p.max()), 200)
    ax.plot(p_line, 1.22 / np.sqrt(p_line), "--", label=r"Mathis: $1.22/\sqrt{p}$")
    ax.plot(p_line, np.exp(intercept) * p_line**slope, "-", label=fr"ajuste: $\hat{{\alpha}}={alpha:.2f}$")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Probabilidade de perda por pacote p")
    ax.set_ylabel("Janela média (pacotes)")
    ax.grid(which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    fig.savefig(args.output, dpi=220)
    plt.close(fig)

    print(f"grafico gravado em {args.output}")
    for probability in p:
        runs = [item for item in observations if item["p"] == probability]
        windows = [item["wbar"] for item in runs]
        events = [item["events"] for item in runs]
        events_total = [item["events_total"] for item in runs]
        timeouts = [item["timeouts"] for item in runs]
        print(
            f"p={probability:.4g} | somas nas três rodadas: "
            f"descartes netem (200 s)={sum(r['drops'] for r in runs)}, "
            f"retransmissões nos 20 primeiros intervalos={sum(r['inicio'] for r in runs)}, "
            f"nos demais={sum(r['resto'] for r in runs)}, "
            f"sinais após 20 s={sum(events)}, "
            f"dos quais ssthresh subiu em {sum(r['aumentos'] for r in runs)}"
        )
        print(
            f"p={probability:.4g}: cwnd media={np.mean(windows):.3f} "
            f"+/- {np.std(windows, ddof=1):.3f}; "
            f"eventos apos 20s/rodada={np.mean(events):.1f} +/- {np.std(events, ddof=1):.1f}; "
            f"eventos totais={np.mean(events_total):.1f}; "
            f"timeouts={sum(timeouts)}"
        )
    print(
        f"inclinacao={slope:.5f} (IC95% [{slope_ci[0]:.5f}, {slope_ci[1]:.5f}]); "
        f"alpha={alpha:.4f} (IC95% [{alpha_ci[0]:.4f}, {alpha_ci[1]:.4f}]); "
        f"Mathis alpha=2; equivalente a 2e5 RTT de 100 ms = {2e5 * 0.1 / 3600:.2f} h"
    )


if __name__ == "__main__":
    main()
