#!/usr/bin/env python3
"""Confere fluxos, vazão e CPU de uma rodada do Mininet, sem alterar a coleta."""

import argparse
import csv
import json
from pathlib import Path


def cpu_ociosa(arquivo):
    """Ignora o primeiro valor do vmstat, que resume o período desde o boot."""
    linhas = arquivo.read_text().splitlines()
    coluna = linhas[1].split().index("id")
    valores = [int(c[coluna]) for c in map(str.split, linhas[3:])
               if len(c) > coluna and c[0].isdigit()]
    if not valores:
        raise ValueError(f"sem amostras de CPU por segundo em {arquivo}")
    return valores


def resumo(pasta):
    meta = json.loads((pasta / "metadata.json").read_text(encoding="utf8"))
    args = meta["args"]
    duracao = args["duration"] + (args["n"] - 1) * args["stagger"]
    recebidos = []
    recuos = 0
    for i in range(1, args["n"] + 1):
        log = json.loads((pasta / f"iperf_flow{i}.json").read_text())
        if log.get("error"):
            raise ValueError(f"{pasta}: {log['error']}")
        recebidos.append(log["end"]["sum_received"])
        with (pasta / f"flow{i}.csv").open() as arquivo:
            tempos = [float(l["t_s"]) for l in csv.DictReader(arquivo) if l["cwnd_pkts"]]
            if not tempos:
                raise ValueError(f"sem amostras de janela em {pasta}/flow{i}.csv")
            recuos += sum(b < a for a, b in zip(tempos, tempos[1:]))
    if args["n"] == 1:
        mbps = recebidos[0]["bits_per_second"] / 1e6
    else:
        mbps = sum(fluxo["bytes"] for fluxo in recebidos) * 8e-6 / duracao
    if mbps <= 0:
        raise ValueError(f"sem tráfego recebido em {pasta}")
    ociosa = cpu_ociosa(pasta / "cpu.txt") if (pasta / "cpu.txt").exists() else []
    return {
        "pasta": pasta.as_posix(), "kernel": meta["kernel"],
        "capacidade_Mbps": args["bw"], "vazao_Mbps": mbps,
        "carga_1min": round(meta["loadavg_fim"][0], 3),
        "recuos_relogio_fluxos": recuos, "amostras_cpu": len(ociosa),
        "cpu_ociosa_min_pct": min(ociosa) if ociosa else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diretorio", type=Path, help="rodada ou árvore de resultados")
    parser.add_argument("--csv", type=Path)
    op = parser.parse_args()
    linhas = [resumo(m.parent) for m in sorted(op.diretorio.rglob("metadata.json"))]
    if not linhas:
        parser.error("nenhuma rodada encontrada")
    if op.csv:
        with op.csv.open("w", newline="", encoding="utf8") as saida:
            writer = csv.DictWriter(saida, fieldnames=linhas[0])
            writer.writeheader()
            writer.writerows(linhas)
    for linha in linhas:
        minimo = linha["cpu_ociosa_min_pct"]
        cpu = f"mínimo de CPU ociosa {minimo}%" if minimo is not None else "sem vmstat"
        print(f"{linha['pasta']} — {linha['vazao_Mbps']:.3f} de "
              f"{linha['capacidade_Mbps']:g} Mb/s, {cpu}, carga de 1 min {linha['carga_1min']}")
        if linha["recuos_relogio_fluxos"]:
            print("Atenção: o relógio recuou durante a coleta. Confira os tempos antes da análise.")
        if linha["vazao_Mbps"] > linha["capacidade_Mbps"]:
            print("Atenção: vazão estimada acima da capacidade. Confira a duração e os logs.")
        if minimo == 0:
            print("Atenção: houve intervalo sem CPU ociosa. Confira cpu.txt.")
