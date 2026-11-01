"""Randfälle, an denen Kernroutinen erfahrungsgemäß brechen (DEMO-PLAYBOOK §12)."""

import numpy as np
import pytest

import ogn_algorithm as A
import ogn_constants as C
import ogn_evaluation as ev
from conftest import from_edges


def test_exactly_two_nodes():
    """n = 2: mit Kante zwei Gleichgewichte der Größe 1, ohne Kante genau eines der Größe 2."""
    assert A.maximal_independent_sets(from_edges(2, [(0, 1)])) == [1, 2]
    assert A.maximal_independent_sets(np.zeros((2, 2))) == [3]


def test_single_node_and_empty_network():
    assert A.maximal_independent_sets(np.zeros((1, 1))) == [1]
    assert A.maximal_independent_sets(np.zeros((0, 0))) == []
    assert A.best_and_worst([1]) == (1, 1)


def test_ties_in_the_pick_follow_the_documented_rule():
    """Gleichstand in der Größe: die kleinste Maske gewinnt, bei „beste“ wie bei „schlechteste“; das Ergebnis hängt nicht von der Eingabereihenfolge ab."""
    masks = [5, 3, 6]                                                                    # drei Gleichgewichte der Größe 2
    assert A.pick_equilibrium(masks, "beste") == 3 and A.pick_equilibrium(masks, "schlechteste") == 3
    assert A.pick_equilibrium(masks[::-1], "beste") == 3


def test_bounds_are_inclusive():
    """Reglergrenzen gelten inklusive: n, Kosten und q an Minimum und Maximum für jede Netzart und jedes angezeigte Gleichgewicht."""
    for kind in C.KINDS:
        for pick in C.PICKS:
            for n, cost, q in ((C.N_MIN, C.COST_MIN, C.Q_MIN), (C.N_MAX, C.COST_MAX, C.Q_MAX)):
                a = ev.analyse(ev.Settings(kind, n, cost, pick, q, 3))
                assert a.chosen_ok and a.chosen.sum() >= 1
                sub = ev.analyse_substitute(ev.Settings(kind, n, cost, pick, q, 3))
                assert sub.ok


def test_enumeration_limits_raise_and_the_analysis_skips_them():
    big = np.zeros((C.ENUM_MAX_N + 1, C.ENUM_MAX_N + 1))
    with pytest.raises(ValueError):
        A.equilibria_by_enumeration(big)
    with pytest.raises(ValueError):
        A.substitute_equilibria(np.zeros((C.SUBST_MAX_N + 1, C.SUBST_MAX_N + 1)), 1.0)
    assert ev.analyse(ev.Settings(n=C.ENUM_MAX_N + 1)).enumeration_ok is None
    assert ev.analyse(ev.Settings(n=C.ENUM_MAX_N)).enumeration_ok is True
    assert ev.analyse_substitute(ev.Settings(n=C.SUBST_MAX_N + 1)).equilibria is None
    assert ev.analyse_substitute(ev.Settings(n=C.SUBST_MAX_N)).equilibria is not None


def test_unknown_pick_raises():
    with pytest.raises(ValueError):
        ev.analyse(ev.Settings(pick="zufall"))


def test_async_pick_reports_the_rounds_and_the_others_do_not():
    assert ev.analyse(ev.Settings(pick="async")).rounds >= 1
    assert ev.analyse(ev.Settings(pick="beste")).rounds is None and ev.analyse(ev.Settings(pick="hubs")).rounds is None


def test_worst_case_at_the_slider_maximum_finishes():
    """n = 30 in jeder Netzart: Aufzählung aller Gleichgewichte, Dynamik und der Sweep zur Gleichgewichtsauswahl bei der größten Sweep-Größe laufen durch (kein Zeit-Assert)."""
    for kind in C.KINDS:
        a = ev.analyse(ev.Settings(kind, C.N_MAX, 0.5, "async", 1.0, 999999))
        assert len(a.masks) >= 1 and a.chosen_ok
    rows = ev.sweep_selection("kleinwelt", sizes=(C.SWEEP_N[-1],), seeds=C.SWEEP_SEEDS[:1], nets=5)
    assert rows[0]["n"] == C.SWEEP_N[-1] and rows[0]["median"] >= 1.0
