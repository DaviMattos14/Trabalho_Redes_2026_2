"""Checagens dos dados entregues. Asserções numéricas só valem para estas rodadas."""
import unittest
from pathlib import Path

from analisa_p2 import medidas
from analisa_p4 import loss_events
from analisa_p5 import contadores
from ig_metrics import load_run
from valida_rodada import cpu_ociosa, resumo

RESULTADOS = Path(__file__).resolve().parents[3] / "resultados"


@unittest.skipUnless(RESULTADOS.is_dir(), "execute com os dados do grupo")
class MedicoesTests(unittest.TestCase):
    def test_fila_cheia_na_repeticao(self):
        for b, esperados in [(20, (588, 27448, 434, 21)), (100, (118, 140072, 80, 95))]:
            pasta = RESULTADOS / "p2" / "repeticao-20261206" / f"q{b}"
            dados = medidas(pasta, 190)
            self.assertEqual((dados["cheias_apos_20s"], dados["moda_bytes"],
                              dados["frequencia_moda"], dados["cwnd_mediana_na_moda"]),
                             esperados)

    def test_cpu_com_e_sem_vmstat(self):
        d = RESULTADOS / "p2"
        self.assertIsNone(resumo(d / "q20")["cpu_ociosa_min_pct"])
        self.assertEqual(min(cpu_ociosa(d / "complemento-20261219/q1/cpu.txt")), 75)

    def test_substituicao_tem_relogio_monotono(self):
        d = RESULTADOS / "p2/complemento-20261222"
        self.assertEqual(resumo(d / "rep1/q3")["recuos_relogio_fluxos"], 1)
        self.assertEqual(resumo(d / "substituicao/q3")["recuos_relogio_fluxos"], 0)

    def test_sensibilidade_do_agrupamento(self):
        pastas = sorted((RESULTADOS / "p4/reno-n2-B100").glob("rep*"))
        for delta, espera, total, ambos in [(0.05, 0.04, 134, 11), (0.16, 0.16, 91, 50)]:
            eventos = [e for p in pastas for e in loss_events(str(p), delta, espera)[0]]
            self.assertEqual(len(eventos), total)
            self.assertEqual(sum(e["affected"] == 2 for e in eventos), ambos)

    def test_retransmissoes_e_descartes_na_menor_probabilidade(self):
        pastas = sorted((RESULTADOS / "p5/reno-p2e-4").glob("rep*"))
        valores = [contadores(str(p), load_run(str(p))[1]) for p in pastas]
        self.assertEqual(valores, [(35, 6, 29), (647, 615, 32), (2672, 2636, 35)])
