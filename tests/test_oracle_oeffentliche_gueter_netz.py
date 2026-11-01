"""Orakel-Tests des Kerns gegen unabhängige Rechenwege (DEMO-PLAYBOOK §12, ORACLE-PLAYBOOK §2).

Orakel: (1) Aufzählung aller Teilmengen mit dem Nutzen und der Einzelabweichung aller Beteiligten (itertools, ohne Maskenlogik des Kerns), (2) networkx (maximale Cliquen
des Komplements), (3) Stützmengen-Aufzählung und scipy-QP für die kontinuierliche Fassung, (4) Aufzählung des Beste-Antwort-Graphen aller kleinen Graphen auf Zyklen. Alle < 10 s."""

import itertools
from pathlib import Path

import numpy as np
import pytest

import ogn_algorithm as A
import ogn_constants as C
import ogn_scenario as S
from conftest import from_edges


def _utility(a, s, i, cost):
    """u_i = (hat i das Gut: selbst oder über einen bereitstellenden Nachbarn) - Kosten, wenn i bereitstellt."""
    has = s[i] or any(s[j] for j in range(len(a)) if a[i, j] > 0)
    return (1.0 if has else 0.0) - (cost if s[i] else 0.0)


def _is_nash_by_deviation(a, s, cost):
    n = len(a)
    for i in range(n):
        flipped = list(s)
        flipped[i] = not s[i]
        if _utility(a, flipped, i, cost) > _utility(a, s, i, cost) + 1e-12:
            return False
    return True


def _nash_masks_by_itertools(a, cost):
    n = len(a)
    out = []
    for bits in itertools.product([False, True], repeat=n):
        if _is_nash_by_deviation(a, list(bits), cost):
            out.append(sum(1 << i for i, b in enumerate(bits) if b))
    return sorted(out)


def _graphs(n=8, count=8):
    for kind in C.KINDS:
        for seed in range(count):
            yield kind, S.make_network(kind, n, 700 + seed).adj


def test_equilibria_are_the_maximal_independent_sets_by_single_deviation_for_every_cost():
    """Gleichgewicht nach der Definition des Nutzens (Einzelabweichung aller Betriebe) gleich der MIS-Liste, für jedes c < 1."""
    for kind, a in _graphs():
        mis = A.maximal_independent_sets(a)
        for cost in (0.1, 0.5, 0.9):
            assert _nash_masks_by_itertools(a, cost) == mis, (kind, cost)


def test_mis_match_networkx_cliques_of_the_complement():
    nx = pytest.importorskip("networkx")
    for kind, a in _graphs(n=12, count=6):
        g = nx.complement(nx.from_numpy_array(a))
        expected = sorted(sum(1 << v for v in c) for c in nx.find_cliques(g))
        assert A.maximal_independent_sets(a) == expected, kind


def test_enumeration_of_all_two_to_the_n_sets_matches_for_n_up_to_14():
    for kind, a in _graphs(n=14, count=3):
        assert A.equilibria_by_enumeration(a) == A.maximal_independent_sets(a), kind


def test_checker_agrees_with_the_utility_definition_on_random_profiles():
    rng = np.random.default_rng(4)
    for kind, a in _graphs(n=9, count=4):
        for _ in range(60):
            s = rng.random(len(a)) < 0.4
            assert A.check_equilibrium(a, s) == _is_nash_by_deviation(a, list(s), 0.5), kind


def test_best_and_worst_equilibria_by_brute_force_over_all_independent_dominating_sets():
    for kind, a in _graphs(n=10, count=4):
        n = len(a)
        sizes = []
        for bits in itertools.product([False, True], repeat=n):
            s = np.array(bits)
            if A.is_independent(a, s) and A.is_dominating(a, s):
                sizes.append(int(s.sum()))
        assert A.best_and_worst(A.maximal_independent_sets(a)) == (min(sizes), max(sizes)), kind


def test_substitute_coordinate_ascent_matches_the_support_enumeration_and_the_qp_below_the_threshold():
    sp = pytest.importorskip("scipy.optimize")
    for kind, a in _graphs(n=8, count=4):
        delta = A.delta_for_q(a, 0.8)
        x, _ = A.substitute_coordinate_ascent(a, delta)
        eq, _ = A.substitute_equilibria(a, delta)
        assert len(eq) == 1 and np.allclose(x, eq[0], atol=1e-8), kind
        res = sp.minimize(lambda t: -A.potential(a, delta, t), np.zeros(len(a)), bounds=[(0, None)] * len(a), method="L-BFGS-B", options={"ftol": 1e-15, "gtol": 1e-12})
        assert np.allclose(x, res.x, atol=1e-5), kind


def test_substitute_coordinate_ascent_lands_on_an_enumerated_equilibrium_above_the_threshold():
    for kind, a in _graphs(n=8, count=5):
        for q in (1.5, 3.0):
            delta = A.delta_for_q(a, q)
            x, _ = A.substitute_coordinate_ascent(a, delta)
            eq, _ = A.substitute_equilibria(a, delta)
            assert A.is_substitute_equilibrium(a, delta, x), (kind, q)
            assert any(np.allclose(x, e, atol=1e-7) for e in eq), (kind, q)


def test_uniqueness_below_the_threshold_by_positive_definiteness_and_enumeration():
    for kind, a in _graphs(n=8, count=6):
        for q in (0.5, 0.95):
            delta = A.delta_for_q(a, q)
            assert np.linalg.eigvalsh(np.eye(len(a)) + delta * a).min() > 0
            assert len(A.substitute_equilibria(a, delta)[0]) == 1, (kind, q)


def test_best_reply_graph_has_no_cycles_for_all_graphs_up_to_six_nodes():
    """Endliche Verbesserungseigenschaft: jeder Einzelwechsel zur besten Antwort führt am Ende in ein Gleichgewicht (Beste-Antwort-Graph azyklisch)."""
    nx = pytest.importorskip("networkx")
    from networkx.generators.atlas import graph_atlas_g
    checked = 0
    for g in graph_atlas_g():
        n = g.number_of_nodes()
        if n < 2 or n > 6:
            continue
        nb = [sum(1 << j for j in g[i]) for i in range(n)]
        succ = {}
        for state in range(1 << n):
            succ[state] = [state ^ (1 << i) for i in range(n) if (state >> i & 1) != (0 if state & nb[i] else 1)]
        order = []
        indeg = {s: 0 for s in succ}
        for s, nxt in succ.items():
            for t in nxt:
                indeg[t] += 1
        stack = [s for s, d in indeg.items() if d == 0]
        while stack:                                                # Kahn: azyklisch genau dann, wenn alle Zustände abgebaut werden
            s = stack.pop()
            order.append(s)
            for t in succ[s]:
                indeg[t] -= 1
                if indeg[t] == 0:
                    stack.append(t)
        assert len(order) == len(succ), f"Zyklus im Graphen mit {n} Knoten und Kanten {sorted(g.edges)}"
        checked += 1
    assert checked == 207                                           # alle Graphen der Atlas-Liste mit 2 bis 6 Knoten (2 + 4 + 11 + 34 + 156)


def test_the_generators_are_the_same_as_in_netzwerkspiel_demo_when_that_repo_is_present():
    other = Path(__file__).resolve().parent.parent.parent / "netzwerkspiel-demo"
    if not (other / "nws_scenario.py").exists():
        pytest.skip("netzwerkspiel-demo nicht vorhanden")
    src = (other / "nws_scenario.py").read_text(encoding="utf-8").replace("import nws_constants as C", "import ogn_constants as C")
    ns: dict = {}
    exec(compile(src, "nws_scenario_copy", "exec"), ns)
    for kind in C.KINDS:
        for seed in (1, 7, 35):
            assert np.array_equal(ns["make_network"](kind, 14, seed).adj, S.make_network(kind, 14, seed).adj), (kind, seed)
