"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Zahl im Text und jede Schwelle der Art steht hier."""

from types import SimpleNamespace

import numpy as np

import ogn_evaluation as ev


def test_selection_verdict_when_all_equilibria_are_equal():
    kind, text = ev.verdict_selection(3, 1, 1, 10, 0.4)
    assert kind == "success" and "3 Gleichgewichte" in text and "alle mit 1 Bereitstellern" in text and "9,60" in text
    assert "1 Gleichgewicht," in ev.verdict_selection(1, 2, 2, 10, 0.4)[1]


def test_selection_verdict_threshold_is_inclusive_at_a_factor_of_two():
    assert ev.verdict_selection(5, 2, 4, 12, 0.4)[0] == "warning"                       # genau das Zweifache
    kind, text = ev.verdict_selection(5, 3, 5, 12, 0.5)
    assert kind == "info" and "**3**" in text and "**5**" in text and "1,67-Fache" in text


def test_selection_verdict_names_welfare_and_drop():
    kind, text = ev.verdict_selection(17, 3, 5, 12, 0.4)
    assert "Wohlfahrt 10,80" in text and "Wohlfahrt 10,00" in text and "7,4 % unter" in text and "17 Gleichgewichte" in text


def _analysis(chosen, best, worst):
    return SimpleNamespace(chosen=np.array(chosen, bool), best=best, worst=worst)


def test_pick_verdict_branches():
    kind, text = ev.verdict_pick(_analysis([1, 0, 0, 0, 0], 1, 4))
    assert kind == "success" and "das beste" in text and "Lage 0,00" in text
    kind, text = ev.verdict_pick(_analysis([1, 1, 1, 1, 0], 1, 4))
    assert kind == "warning" and "das schlechteste" in text and "Lage 1,00" in text
    kind, text = ev.verdict_pick(_analysis([1, 1, 0, 0, 0], 1, 4))
    assert kind == "info" and "ein mittleres" in text and "**2**" in text and "Lage 0,33" in text
    kind, text = ev.verdict_pick(_analysis([1, 1, 0, 0, 0], 2, 2))
    assert kind == "info" and "Alle Gleichgewichte haben 2" in text


def _sub(q, x, equilibria=None, n=None):
    return SimpleNamespace(q=q, x=np.array(x, float), equilibria=equilibria, net=SimpleNamespace(n=n or len(x)))


def test_substitute_verdict_below_and_above_the_threshold():
    kind, text = ev.verdict_substitute(_sub(0.8, [1.0, 0.5, 0.0]))
    assert kind == "success" and "q = 0,80 < 1" in text and "2 von 3" in text and "1,50" in text
    kind, text = ev.verdict_substitute(_sub(1.0, [1.0, 0.0]))                           # genau auf der Schwelle gehört zum Bereich darüber
    assert kind == "info" and "q = 1,00 ≥ 1" in text and "Aufzählung" not in text
    kind, text = ev.verdict_substitute(_sub(1.5, [1.0, 0.0], equilibria=[1, 2, 3]))
    assert "3 Gleichgewichte" in text
    assert "1 Gleichgewicht." in ev.verdict_substitute(_sub(1.5, [1.0, 0.0], equilibria=[1]))[1]


def test_selection_sweep_verdict_names_every_number():
    rows = [{"n": 8, "median": 1.33, "p90": 2.0, "gt1": 83.0, "harm": 1.5}, {"n": 24, "median": 1.8, "p90": 2.25, "gt1": 100.0, "harm": 2.0}]
    kind, text = ev.verdict_sweep_selection(rows)
    assert kind == "info"
    for part in ("1,33-Fache", "n = 8", "1,80-Fache", "n = 24", "90-%-Quantil 2,25", "100,0 % der Netze", "höchstens 2,0 %"):
        assert part in text, part


def test_dynamics_sweep_verdict_names_every_number():
    res = {"cycle": 100.0, "n": 14, "rows": [{"rule": "async_leer", "pos": 0.68, "hit": 10.0}, {"rule": "async_zufall", "pos": 0.66, "hit": 12.5},
                                              {"rule": "hubs", "pos": 0.29, "hit": 45.5}, {"rule": "klein", "pos": 0.91, "hit": 2.0}]}
    kind, text = ev.verdict_sweep_dynamics(res)
    assert kind == "info"
    for part in ("Lage 0,68", "in 10,0 % der Netze", "Lage 0,29", "45,5 %", "Lage 0,91", "2,0 %", "in 100,0 % der Netze in einen Zyklus"):
        assert part in text, part


def test_substitute_sweep_verdict_separates_below_and_above():
    rows = [{"q": 0.5, "unique": 100.0}, {"q": 0.9, "unique": 100.0}, {"q": 1.1, "unique": 72.8}, {"q": 1.5, "unique": 26.2}, {"q": 3.0, "unique": 0.0}]
    kind, text = ev.verdict_sweep_substitute(rows)
    assert kind == "info"
    for part in ("q = 0,5 bis 0,9", "100,0 % der Netze eindeutig", "q = 1,1) 72,8 %", "q = 3,0 nur noch 0,0 %"):
        assert part in text, part
