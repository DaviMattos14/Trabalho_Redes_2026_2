#!/usr/bin/env python3
"""Gera a decomposicao e resume os eventos de perda da Parte 4."""

from __future__ import annotations

import argparse
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ig_metrics import aligned, decompose_series, detect_backoffs, load_run, unfairness

PACKET_BITS = 1500 * 8
# Quantis t(0,975) por número de rodadas independentes (n - 1 graus de liberdade).
T_CRIT_95 = {3: 4.3026527299, 4: 3.1824463053, 5: 2.7764451052}


def loss_events(run_dir: str, delta: float, rtt_s: float) -> tuple[list[dict], float, float]:
    flows, _ = load_run(run_dir)
    records = []
    first_losses = []
    for name, df in flows.items():
        reductions, _ = detect_backoffs(df["t_s"], df["cwnd_pkts"], df["ssthresh_pkts"])
        if reductions.size == 0:
            raise RuntimeError(f"nenhuma reducao de cwnd detectada em {run_dir}/{name}")
        first_losses.append(float(reductions[0]))
        records.extend((float(t), name) for t in reductions)

    records.sort()
    groups = []
    for record in records:
        if not groups or record[0] - groups[-1][0][0] > delta:
            groups.append([record])
        else:
            groups[-1].append(record)

    after_slow_start = max(first_losses)
    events = []
    for group in groups:
        start, end = group[0][0], group[-1][0]
        if start <= after_slow_start:
            continue
        affected = {name for _, name in group}
        before, after = [], []
        for df in flows.values():
            prior = df[df["t_s"] < start]
            later = df[df["t_s"] >= end + rtt_s]
            before.append(float(prior["cwnd_pkts"].iloc[-1]) if not prior.empty else np.nan)
            after.append(float(later["cwnd_pkts"].iloc[0]) if not later.empty else np.nan)
        if np.any(~np.isfinite(before)) or np.any(np.asarray(before) <= 0):
            continue
        unfairness_before = unfairness(before, np.ones(len(before)))
        mean_window = float(np.mean(before))
        noise_floor = (2.0 * mean_window) ** -2
        unfairness_after = np.nan
        if np.all(np.isfinite(after)) and np.all(np.asarray(after) > 0):
            unfairness_after = unfairness(after, np.ones(len(after)))
        events.append({
            "time": start,
            "affected": len(affected),
            "sum_cwnd": float(np.sum(before)),
            "u_before": unfairness_before,
            "u_after": unfairness_after,
            "noise_floor": noise_floor,
        })
    if not events:
        raise RuntimeError(f"nenhum evento valido depois do slow start em {run_dir}")
    return events, after_slow_start, float(np.mean([event["sum_cwnd"] for event in events]))


def plot_decomposition(run_dir: str, output: str) -> float:
    flows, meta = load_run(run_dir)
    args = meta["args"]
    rtt_ms = max(meta["rtt_prop_ms_por_fluxo"])
    bdp = rtt_ms / 1000.0 * args["bw"] * 1e6 / PACKET_BITS
    capacity = args["buffer"] + bdp
    t, x, _ = aligned(flows, dt=0.01)
    valid = np.all(np.isfinite(x), axis=1)
    metrics = decompose_series(x[valid], np.ones(x.shape[1]), capacity)
    identity_error = float(np.nanmax(np.abs(metrics["D"] - metrics["U"] - metrics["I"])))

    fig, ax = plt.subplots(figsize=(8, 3.25))
    for key, label in (("U", "Injustiça U"), ("I", "Ineficiência I"), ("D", "Distância D")):
        values = metrics[key].copy()
        values[values <= 0] = np.nan
        ax.plot(t[valid], values, lw=0.9, label=label)
    ax.set_yscale("log")
    ax.set_xlabel("Tempo (s)")
    ax.set_ylabel("Métrica (escala log)")
    ax.grid(alpha=0.3)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.22), frameon=False)
    fig.tight_layout()
    os.makedirs(os.path.dirname(os.path.abspath(output)), exist_ok=True)
    fig.savefig(output, dpi=220)
    plt.close(fig)
    return identity_error


def plot_window_detail(flows: dict, output: str) -> None:
    """Amplia o trecho da primeira repetição discutido na questão 4.1."""
    fig, ax = plt.subplots(figsize=(8, 2.8))
    for index, df in enumerate(flows.values(), start=1):
        section = df[df["t_s"].between(19, 32)]
        ax.plot(section["t_s"], section["cwnd_pkts"], label=f"Fluxo {index}")
        reductions, _ = detect_backoffs(df["t_s"], df["cwnd_pkts"], df["ssthresh_pkts"])
        for time in reductions[(reductions >= 19) & (reductions <= 32)]:
            row = df.loc[df["t_s"] == time, "cwnd_pkts"]
            ax.scatter(time, row.iloc[0], color=ax.lines[-1].get_color(),
                       edgecolor="white", s=38, zorder=3)
    ax.set(xlabel="Tempo (s)", ylabel="Janela (pacotes)", xlim=(19, 32))
    ax.grid(alpha=0.22)
    ax.legend(ncol=2, loc="upper right")
    fig.tight_layout()
    fig.savefig(output, dpi=200)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dirs", nargs="+", help="diretórios de 3 a 5 repetições da mesma configuração")
    parser.add_argument("-o", "--output", help="arquivo PNG da decomposição")
    parser.add_argument("--noise-multiplier", type=float, default=10.0,
                        help="fator acima do piso (2*w_bar)^-2 para filtrar U no ruido")
    parser.add_argument("--group-ms", type=float, help="intervalo de agrupamento em ms")
    parser.add_argument("--after-ms", type=float, help="espera apos o ultimo sinal em ms")
    parser.add_argument("--detail", help="salvar ampliação da primeira repetição (19 a 32 s)")
    args = parser.parse_args()

    n = len(args.run_dirs)
    if n not in T_CRIT_95 or len(set(map(os.path.realpath, args.run_dirs))) != n:
        parser.error("informe de 3 a 5 rodadas distintas")
    t_crit = T_CRIT_95[n]
    first_flows, first_meta = load_run(args.run_dirs[0])
    rtt_s = max(first_meta["rtt_prop_ms_por_fluxo"]) / 1000.0
    interval_s = first_meta["args"]["interval"]
    delta = rtt_s + interval_s if args.group_ms is None else args.group_ms / 1000
    delay = rtt_s if args.after_ms is None else args.after_ms / 1000
    if not all(math.isfinite(value) and value >= 0 for value in (delta, delay)):
        parser.error("os intervalos devem ser finitos e nao negativos")
    if args.output:
        error = plot_decomposition(args.run_dirs[0], args.output)
        print(f"grafico gravado em {args.output}; erro maximo |D-U-I|={error:.3e}")
    if args.detail:
        plot_window_detail(first_flows, args.detail)
    print(f"agrupamento de perdas: delta={delta:.3f}s; pos-perda: {delay:.3f}s")

    total_events = total_sync = total_cycles = 0
    run_log_means = []
    run_arithmetic_means = []
    for index, run_dir in enumerate(args.run_dirs, start=1):
        events, cutoff, mean_sum = loss_events(run_dir, delta, delay)
        synchronized = sum(event["affected"] == len(first_flows) for event in events)
        single = sum(event["affected"] == 1 for event in events)
        ratios = []
        for previous, current in zip(events, events[1:]):
            previous_clean = previous["u_before"] > args.noise_multiplier * previous["noise_floor"]
            current_clean = current["u_before"] > args.noise_multiplier * current["noise_floor"]
            if previous_clean and current_clean and previous["u_before"] > 0:
                ratios.append(current["u_before"] / previous["u_before"])
        if not ratios:
            raise RuntimeError(f"nenhum ciclo limpo em {run_dir}")
        total_events += len(events)
        total_sync += synchronized
        total_cycles += len(ratios)
        log_mean = float(np.mean(np.log(ratios)))
        run_log_means.append(log_mean)
        run_arithmetic_means.append(float(np.mean(ratios)))
        print(
            f"rep{index}: corte={cutoff:.3f}s; eventos={len(events)} "
            f"(1 fluxo={single}, todos={synchronized}); "
            f"cwnd total pre-perda medio={mean_sum:.2f}"
        )
        for affected_count in (1, len(first_flows)):
            subset = [
                event for event in events
                if event["affected"] == affected_count and np.isfinite(event["u_after"])
            ]
            if subset:
                decreased = sum(
                    event["u_after"] - event["u_before"] < -event["noise_floor"]
                    for event in subset
                )
                unchanged = sum(
                    abs(event["u_after"] - event["u_before"]) <= event["noise_floor"]
                    for event in subset
                )
                print(
                    f"  flows atingidos={affected_count}: U diminui={decreased}/{len(subset)}, "
                    f"inalterada dentro do piso={unchanged}/{len(subset)}"
                )
        print(
            f"  ciclos limpos={len(ratios)}; media aritmetica das razoes="
            f"{run_arithmetic_means[-1]:.4g}; media geometrica={math.exp(log_mean):.4g}"
        )

    print(f"{n} rodadas: ambos em {total_sync}/{total_events} eventos, "
          f"{total_cycles} ciclos limpos")
    log_mean = float(np.mean(run_log_means))
    log_se = float(np.std(run_log_means, ddof=1) / math.sqrt(n))
    ci = np.exp([
        log_mean - t_crit * log_se,
        log_mean + t_crit * log_se,
    ])
    arithmetic_mean = float(np.mean(run_arithmetic_means))
    arithmetic_se = float(np.std(run_arithmetic_means, ddof=1) / math.sqrt(n))
    arithmetic_ci = (
        arithmetic_mean - t_crit * arithmetic_se,
        arithmetic_mean + t_crit * arithmetic_se,
    )
    print(
        "razao geometrica entre repeticoes="
        f"{math.exp(log_mean):.4g}; IC95% t em escala log=[{ci[0]:.4g}, {ci[1]:.4g}]"
    )
    print(
        "media aritmetica das medias por repeticao="
        f"{arithmetic_mean:.4g}; IC95% t=[{arithmetic_ci[0]:.4g}, {arithmetic_ci[1]:.4g}]; "
        "referencia Reno beta^2=0.25"
    )


if __name__ == "__main__":
    main()
