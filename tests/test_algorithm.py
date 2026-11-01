"""Kern gegen Handrechnung und Randfälle (DEMO-PLAYBOOK §1b und §12)."""

import numpy as np
import pytest

import ogn_algorithm as A
import ogn_constants as C
from conftest import from_edges


def test_maximal_independent_sets_of_the_hand_instances(path3, star5, triangle, cycle5):
    assert A.maximal_independent_sets(path3) == [2, 5]                                  # {1} und {0, 2}
    assert A.maximal_independent_sets(star5) == [1, 30]                                 # {Mitte} und die vier Blätter
    assert A.maximal_independent_sets(triangle) == [1, 2, 4]
    assert A.maximal_independent_sets(cycle5) == [5, 9, 10, 18, 20]                     # die fünf nicht benachbarten Paare
    assert sorted(A.size(m) for m in A.maximal_independent_sets(cycle5)) == [2] * 5


def test_best_and_worst_and_picks(path3, star5):
    assert A.best_and_worst(A.maximal_independent_sets(path3)) == (1, 2)
    assert A.best_and_worst(A.maximal_independent_sets(star5)) == (1, 4)
    assert A.pick_equilibrium([2, 5], "beste") == 2 and A.pick_equilibrium([2, 5], "schlechteste") == 5
    with pytest.raises(ValueError):
        A.pick_equilibrium([2, 5], "mittlere")


def test_equilibrium_checker_accepts_exactly_the_hand_equilibria(path3):
    ok = [mask for mask in range(8) if A.check_equilibrium(path3, A.mask_to_bool(mask, 3))]
    assert ok == [2, 5]


def test_independent_and_dominating_checkers(path3):
    assert A.is_independent(path3, np.array([True, False, True])) and not A.is_independent(path3, np.array([True, True, False]))
    assert A.is_dominating(path3, np.array([False, True, False])) and not A.is_dominating(path3, np.array([True, False, False]))


def test_welfare_and_position():
    assert A.welfare(10, 0.4, 3) == pytest.approx(8.8)
    assert A.position(3, 3, 5) == 0.0 and A.position(5, 3, 5) == 1.0 and A.position(4, 3, 5) == pytest.approx(0.5)
    assert A.position(2, 2, 2) == 0.0                                                    # alle gleich groß


def test_mask_round_trip():
    s = np.array([True, False, True, True, False])
    assert A.bool_to_mask(s) == 13 and A.mask_to_bool(13, 5).tolist() == s.tolist() and A.size(13) == 3


def test_greedy_by_degree_on_the_star(star5):
    assert A.greedy_by_degree(star5, True).tolist() == [True, False, False, False, False]        # Hub trägt bei
    assert A.greedy_by_degree(star5, False).tolist() == [False, True, True, True, True]          # Blätter zuerst


def test_simultaneous_best_reply_cycles_on_the_path_and_stops_at_an_equilibrium(path3):
    path, kind, length = A.simultaneous_best_reply(path3, np.zeros(3, dtype=bool))
    assert kind == "zyklus" and length == 2
    assert [s.tolist() for s in path[:3]] == [[False] * 3, [True] * 3, [False] * 3]
    start = A.mask_to_bool(2, 3)
    assert A.simultaneous_best_reply(path3, start)[1:] == ("gleichgewicht", 0)


def test_async_best_reply_ends_in_an_equilibrium_with_a_reproducible_stream(path3, star5):
    for a in (path3, star5):
        for seed in range(20):
            s, rounds = A.async_best_reply(a, np.random.default_rng(seed), np.zeros(len(a), dtype=bool))
            assert A.check_equilibrium(a, s) and rounds >= 1
    s1 = A.async_best_reply(star5, np.random.default_rng(3), np.zeros(5, dtype=bool))[0]
    s2 = A.async_best_reply(star5, np.random.default_rng(3), np.zeros(5, dtype=bool))[0]
    assert s1.tolist() == s2.tolist()


def test_enumeration_matches_and_is_limited(path3):
    assert A.equilibria_by_enumeration(path3) == [2, 5]
    with pytest.raises(ValueError):
        A.equilibria_by_enumeration(np.zeros((C.ENUM_MAX_N + 1, C.ENUM_MAX_N + 1)))


def test_substitute_pair_by_hand(pair):
    """Paar: delta = 1/2: x = 1/(1 + delta) = 2/3 für beide, eindeutig. delta = 2: drei Gleichgewichte (1/3, 1/3), (1, 0), (0, 1)."""
    x, _ = A.substitute_coordinate_ascent(pair, 0.5)
    assert A.is_substitute_equilibrium(pair, 0.5, x) and x[0] == pytest.approx(2 / 3, abs=1e-9) and x[1] == pytest.approx(2 / 3, abs=1e-9)
    assert len(A.substitute_equilibria(pair, 0.5)[0]) == 1
    eq, singular = A.substitute_equilibria(pair, 2.0)
    assert singular == 0 and len(eq) == 3
    found = sorted(tuple(np.round(e, 9)) for e in eq)
    assert found == sorted([(1 / 3, 1 / 3), (1.0, 0.0), (0.0, 1.0)]) or all(
        any(np.allclose(f, t, atol=1e-8) for f in found) for t in [(1 / 3, 1 / 3), (1.0, 0.0), (0.0, 1.0)])


def test_substitute_threshold_q_is_one_at_the_pair(pair):
    assert A.smallest_eigenvalue(pair) == pytest.approx(-1.0)
    assert A.delta_for_q(pair, 0.7) == pytest.approx(0.7)
    eq, singular = A.substitute_equilibria(pair, 1.0)          # genau auf der Schwelle: Stützmenge {0, 1} ist singulär (Kontinuum x0 + x1 = 1)
    assert singular == 1 and len(eq) == 2


def test_delta_for_q_without_edges_is_q():
    assert A.delta_for_q(np.zeros((4, 4)), 1.3) == 1.3
    assert A.smallest_eigenvalue(np.zeros((0, 0))) == 0.0


def test_potential_rises_along_the_coordinate_ascent(pair):
    delta = 0.5
    x, _ = A.substitute_coordinate_ascent(pair, delta)
    assert A.potential(pair, delta, x) > A.potential(pair, delta, np.zeros(2))
    assert A.potential(pair, delta, x) >= A.potential(pair, delta, np.array([0.5, 0.5])) - 1e-12


def test_five_node_path_has_an_odd_equilibrium_structure():
    a = from_edges(5, [(0, 1), (1, 2), (2, 3), (3, 4)])
    sizes = sorted(A.size(m) for m in A.maximal_independent_sets(a))
    assert sizes == [2, 2, 2, 3]                                                         # {0,3}, {1,3}, {1,4} und {0,2,4}
