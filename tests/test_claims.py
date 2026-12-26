"""Jede Zahl der README steht hier und wird über dieselben Funktionen wie in der App nachgerechnet (DEMO-PLAYBOOK §4, §11a).

Die Tabellen der README werden Zeile für Zeile gegen `tools/readme_rows.py` geprüft (dieselbe Rundung wie die App); die einzelnen Sätze der README
haben je einen Test unter der Bedingung, die in der README daneben steht."""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import ogn_algorithm as A  # noqa: E402
import ogn_constants as C  # noqa: E402
import ogn_evaluation as ev  # noqa: E402
import ogn_scenario as S  # noqa: E402
import readme_rows as R  # noqa: E402

README = (ROOT / "README.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def selection():
    return {kind: ev.sweep_selection(kind) for kind in C.KINDS}


def test_the_tables_in_the_readme_are_the_computed_rows():
    for name, rows in (("Tabelle 1", R.selection_rows()), ("Tabelle 2", R.dynamics_rows()), ("Tabelle 3", R.substitute_rows())):
        for row in rows:
            assert row in README, (name, row)


def test_standard_setting_numbers():
    s = ev.Settings()
    a = ev.analyse(s)
    assert (len(a.masks), a.best, a.worst) == (17, 3, 5)
    assert A.welfare(s.n, s.cost, a.best) == pytest.approx(10.80) and A.welfare(s.n, s.cost, a.worst) == pytest.approx(10.00)
    assert f"{100 * (10.8 - 10.0) / 10.8:.1f}" == "7.4"
    asy = ev.analyse(ev.Settings(pick="async"))
    assert int(asy.chosen.sum()) == 3 and asy.rounds == 2 and int(ev.analyse(ev.Settings(pick="hubs")).chosen.sum()) == 4
    for part in ("17 Gleichgewichte mit 3 bis 5 Bereitstellern", "10,80", "10,00", "7,4 % darunter", "nach 2 Runden ein Gleichgewicht mit 3 Bereitstellern", "eines mit 4"):
        assert part in README, part


def test_enumeration_equals_the_maximal_independent_sets_in_240_of_240_nets():
    same = total = 0
    for kind in C.KINDS:
        for seed in C.SWEEP_SEEDS[:2]:
            for a in S.sweep_networks(kind, 14, seed, 40):
                total += 1
                same += A.equilibria_by_enumeration(a) == A.maximal_independent_sets(a)
    assert (same, total) == (240, 240) and "In 240 von 240 Netzen" in README


def test_selection_claims_of_the_readme(selection):
    medians = [r["median"] for rows in selection.values() for r in rows]
    assert (round(min(medians), 2), round(max(medians), 2)) == (1.33, 2.0)
    assert max(r["harm"] for rows in selection.values() for r in rows) == 2.5
    for kind, rows in selection.items():
        for r in rows:
            if r["n"] >= 12:
                assert r["gt1"] == 100.0, (kind, r["n"])
    sf = selection["skalenfrei"]
    assert all(r["median"] == 2.0 for r in sf)
    for n_idx in range(len(C.SWEEP_N)):
        assert sf[n_idx]["median"] >= max(selection["zufall"][n_idx]["median"], selection["kleinwelt"][n_idx]["median"])
    for kind in ("zufall", "kleinwelt"):
        med = [r["median"] for r in selection[kind] if r["n"] >= 12]
        assert med == sorted(med), kind
    for part in ("zwischen 1,33 und 2,00", "höchstens 2,5 %", "Ab n = 12 hatte in allen 200 untersuchten Netzen je Zeile das schlechteste Gleichgewicht mehr Bereitsteller als das beste", "bei jeder Größe am höchsten (2,00)"):
        assert part in README, part


def test_dynamics_claims_of_the_readme():
    for kind in C.KINDS:
        res = ev.sweep_dynamics(kind)
        rows = {r["rule"]: r for r in res["rows"]}
        assert res["cycle"] == 100.0
        assert rows["hubs"]["pos"] < rows["async_leer"]["pos"] < rows["klein"]["pos"] and rows["hubs"]["hit"] > rows["async_leer"]["hit"] > rows["klein"]["hit"]
    assert "100,0 %" in README and "alle 207 Graphen mit 2 bis 6 Knoten" in README


def test_the_asynchronous_reply_ended_in_an_equilibrium_in_every_sweep_net():
    for kind in C.KINDS:
        for seed in C.SWEEP_SEEDS:
            rng = np.random.default_rng(seed)
            for a in S.sweep_networks(kind, C.DYN_N, seed, C.SWEEP_NETS):
                assert A.check_equilibrium(a, A.async_best_reply(a, rng, np.zeros(C.DYN_N, dtype=bool))[0])
    assert "Die asynchrone Antwort endet in jedem endlichen Netz in einem Gleichgewicht" in README


def test_substitute_claims_of_the_readme():
    for kind in C.KINDS:
        rows = {r["q"]: r["unique"] for r in ev.sweep_substitute(kind)}
        assert rows[0.5] == rows[0.9] == 100.0 and rows[3.0] == 0.0
        assert rows[1.1] > rows[1.5] > rows[3.0]
    spec_ok, max_ok, total = R.delta_one_check()
    assert (spec_ok, max_ok, total) == (60, 60, 60) and "60 von 60 Netzen" in README
    assert "bei q = 3,0 hatte in allen untersuchten Netzen mit mindestens einer Kante jedes mehrere Gleichgewichte" in README


def test_the_atlas_count_named_in_the_readme():
    nx = pytest.importorskip("networkx")
    from networkx.generators.atlas import graph_atlas_g
    assert sum(1 for g in graph_atlas_g() if 2 <= g.number_of_nodes() <= 6) == 207
