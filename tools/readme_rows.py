"""Zeilen der README-Tabellen, gerechnet über dieselben Funktionen wie in der App (ogn_evaluation) und in der Rundung der App.

`tests/test_claims.py` prüft jede dieser Zeilen gegen die README; `python tools/readme_rows.py` druckt sie zum Einfügen.
Alle Zahlen sind deterministisch (feste Seeds SWEEP_SEEDS, je SWEEP_NETS Netze; Substitute-Experiment je SUBST_NETS)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402

import ogn_algorithm as A  # noqa: E402
import ogn_constants as C  # noqa: E402
import ogn_evaluation as ev  # noqa: E402
from ogn_scenario import sweep_networks  # noqa: E402


def c(v: float, d: int = 2) -> str:
    return f"{round(v, d) + 0.0:.{d}f}".replace(".", ",")


def p(v: float, d: int = 1) -> str:
    return c(v, d) + " %"


def selection_rows() -> list[str]:
    rows = []
    for kind in C.KINDS:
        for r in ev.sweep_selection(kind):
            rows.append(f"| {C.KIND_LABEL[kind]} | {r['n']} | {c(r['median'])} | {c(r['p90'])} | {p(r['gt1'])} | {p(r['harm'])} |")
    return rows


def dynamics_rows() -> list[str]:
    rows = []
    for kind in C.KINDS:
        res = ev.sweep_dynamics(kind)
        for r in res["rows"]:
            rows.append(f"| {C.KIND_LABEL[kind]} | {r['label']} | {c(r['pos'])} | {p(r['hit'])} |")
        rows.append(f"| {C.KIND_LABEL[kind]} | simultane beste Antwort: Zyklus | – | {p(res['cycle'])} |")
    return rows


def substitute_rows() -> list[str]:
    rows = []
    for kind in C.KINDS:
        by_q = {r["q"]: r for r in ev.sweep_substitute(kind)}
        rows.append(f"| {C.KIND_LABEL[kind]} | " + " | ".join(p(by_q[q]["unique"]) for q in C.Q_SWEEP) + " |")
    return rows


def delta_one_check() -> tuple[int, int, int]:
    """δ = 1, n = 8, je Netzart 2 Seeds x 10 Netze: (Netze mit spezialisierten Gleichgewichten = MIS, Netze mit größtem Gesamtaufwand = alpha, Netze insgesamt)."""
    spec_ok = max_ok = total = 0
    for kind in C.KINDS:
        for seed in C.SWEEP_SEEDS[:2]:
            for a in sweep_networks(kind, C.SUBST_SWEEP_N, seed, 10):
                eq, _ = A.substitute_equilibria(a, 1.0)
                mis = A.maximal_independent_sets(a)
                spec = sorted(A.bool_to_mask(x > 0.5) for x in eq if all(min(abs(v), abs(v - 1)) < 1e-9 for v in x))
                total += 1
                spec_ok += spec == mis
                max_ok += abs(max(float(x.sum()) for x in eq) - A.best_and_worst(mis)[1]) < 1e-7
    return spec_ok, max_ok, total


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for title, rows in (("SELECTION", selection_rows()), ("DYNAMICS", dynamics_rows()), ("SUBSTITUTE", substitute_rows())):
        print(f"--- {title}")
        print("\n".join(rows))
    print("--- DELTA=1", delta_one_check())
