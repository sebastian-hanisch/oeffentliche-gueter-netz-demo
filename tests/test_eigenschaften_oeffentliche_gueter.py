"""Eigenschaftstests (ORACLE-PLAYBOOK §5): Aussagen, die für jedes Netz gelten müssen, unabhängig von einem Vergleichswert."""

import numpy as np
import pytest

import ogn_algorithm as A
import ogn_constants as C
import ogn_evaluation as ev
import ogn_scenario as S
from conftest import from_edges


def _nets(n=11, count=5):
    for kind in C.KINDS:
        for seed in range(count):
            yield kind, S.make_network(kind, n, 900 + seed).adj


def test_relabelling_the_nodes_keeps_the_multiset_of_equilibrium_sizes():
    rng = np.random.default_rng(1)
    for kind, a in _nets():
        perm = rng.permutation(len(a))
        b = a[np.ix_(perm, perm)]
        assert sorted(A.size(m) for m in A.maximal_independent_sets(a)) == sorted(A.size(m) for m in A.maximal_independent_sets(b)), kind


def test_every_equilibrium_is_independent_dominating_and_stable_against_single_deviations():
    for kind, a in _nets():
        for m in A.maximal_independent_sets(a):
            s = A.mask_to_bool(m, len(a))
            assert A.is_independent(a, s) and A.is_dominating(a, s) and A.check_equilibrium(a, s), kind


def test_no_equilibrium_contains_another():
    for kind, a in _nets():
        masks = A.maximal_independent_sets(a)
        assert not any(m != k and m & k == m for m in masks for k in masks), kind


def test_best_is_at_most_worst_and_at_least_one():
    for kind, a in _nets():
        best, worst = A.best_and_worst(A.maximal_independent_sets(a))
        assert 1 <= best <= worst <= len(a)


def test_an_isolated_node_joins_every_equilibrium():
    for kind, a in _nets(count=3):
        n = len(a)
        big = np.zeros((n + 1, n + 1))
        big[:n, :n] = a
        old = A.maximal_independent_sets(a)
        new = A.maximal_independent_sets(big)
        assert new == sorted(m | 1 << n for m in old)


def test_every_single_switch_to_the_best_reply_raises_psi_by_at_least_one_half():
    """Beweis der README und des 📐-Expanders: Ψ = |S|/2 − e(S) wächst bei jedem Wechsel, also endet die asynchrone Antwort in jedem endlichen Netz."""
    rng = np.random.default_rng(5)

    def psi(a, s):
        return s.sum() / 2 - (s @ a @ s) / 2

    switches = 0
    for kind, a in _nets(n=11, count=5):
        s = rng.random(len(a)) < 0.5
        for _ in range(20 * len(a)):
            i = int(rng.integers(len(a)))
            want = A.best_reply(a, s, i)
            if want != s[i]:
                before = psi(a, s.astype(float))
                s[i] = want
                assert psi(a, s.astype(float)) - before >= 0.5, kind
                switches += 1
        assert A.check_equilibrium(a, s), kind
    assert switches > 50


def test_the_simultaneous_reply_from_the_empty_net_cycles_with_length_two_as_soon_as_there_is_an_edge():
    """README: in jedem Netz mit mindestens einer Kante stellen abwechselnd alle und nur die Betriebe ohne Nachbarn bereit."""
    nets = [a for _, a in _nets()] + [from_edges(5, [(0, 1)]), np.zeros((4, 4))]
    for a in nets:
        path, how, length = A.simultaneous_best_reply(a, np.zeros(len(a), dtype=bool))
        if a.sum() == 0:
            assert how == "gleichgewicht"
            continue
        assert (how, length) == ("zyklus", 2)
        assert path[1].all() and (path[2] == (a.sum(axis=1) == 0)).all()


def test_special_networks():
    n = 7
    complete = from_edges(n, [(i, j) for i in range(n) for j in range(i + 1, n)])
    assert sorted(A.size(m) for m in A.maximal_independent_sets(complete)) == [1] * n
    assert A.maximal_independent_sets(np.zeros((n, n))) == [(1 << n) - 1]
    star = from_edges(n, [(0, j) for j in range(1, n)])
    assert A.best_and_worst(A.maximal_independent_sets(star)) == (1, n - 1)


def test_dynamics_end_in_equilibria_and_greedy_is_always_a_mis():
    for kind, a in _nets():
        for seed in range(5):
            s, _ = A.async_best_reply(a, np.random.default_rng(seed), np.random.default_rng(seed + 100).random(len(a)) < 0.5)
            assert A.check_equilibrium(a, s), kind
        for descending in (True, False):
            assert A.check_equilibrium(a, A.greedy_by_degree(a, descending)), kind


def test_hubs_first_never_does_worse_than_smallest_degree_first_on_a_star_of_stars():
    """Ein Hub mit drei Zweigen: der Hub zuerst trägt allein bei, die Blätter zuerst brauchen mehr."""
    a = from_edges(7, [(0, 1), (0, 2), (0, 3), (1, 4), (2, 5), (3, 6)])
    assert A.greedy_by_degree(a, True).sum() <= A.greedy_by_degree(a, False).sum()


def test_welfare_falls_in_the_cost_and_in_the_number_of_providers():
    assert A.welfare(10, 0.2, 3) > A.welfare(10, 0.4, 3) > A.welfare(10, 0.4, 4)
    assert A.welfare(10, 0.0, 4) == 10.0


def test_equilibria_do_not_depend_on_the_cost():
    for kind, a in _nets(count=2):
        a1 = ev.analyse(ev.Settings(kind, 11, 0.2, "beste", 0.8, 5))
        a2 = ev.analyse(ev.Settings(kind, 11, 0.8, "beste", 0.8, 5))
        assert a1.masks == a2.masks


def test_substitute_tends_to_one_for_small_delta_and_the_response_fixed_point_holds():
    for kind, a in _nets(n=9, count=3):
        x, _ = A.substitute_coordinate_ascent(a, 1e-9)
        assert x == pytest.approx(np.ones(len(a)), abs=1e-6)
        delta = A.delta_for_q(a, 1.4)
        x, _ = A.substitute_coordinate_ascent(a, delta)
        assert A.substitute_response(a, delta, x) == pytest.approx(x, abs=1e-8) and (x >= 0).all()


def test_substitute_ascent_raises_the_potential_and_is_deterministic():
    for kind, a in _nets(n=9, count=3):
        delta = A.delta_for_q(a, 2.0)
        x1, _ = A.substitute_coordinate_ascent(a, delta)
        x2, _ = A.substitute_coordinate_ascent(a, delta)
        assert np.array_equal(x1, x2)
        assert A.potential(a, delta, x1) >= A.potential(a, delta, np.zeros(len(a))) - 1e-12


def test_substitute_total_effort_at_delta_one_is_at_most_alpha_on_the_enumerated_equilibria():
    """README: der größte Gesamtaufwand ist gleich der Unabhängigkeitszahl, gemessen auf den isolierten Gleichgewichten (n = 8)."""
    for kind, a in _nets(n=8, count=4):
        eq, _ = A.substitute_equilibria(a, 1.0)
        alpha = A.best_and_worst(A.maximal_independent_sets(a))[1]
        assert max(float(x.sum()) for x in eq) == pytest.approx(alpha, abs=1e-7), kind
