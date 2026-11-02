"""Kennzahlen, Verdikt-Logik und Sweeps (Komposition der Regeln aus `ogn_algorithm.py`; Verdikte sind reine Funktionen)."""

from dataclasses import dataclass

import numpy as np

import ogn_algorithm as A
import ogn_constants as C
from ogn_scenario import Network, make_network, sweep_networks


@dataclass(frozen=True)
class Settings:
    kind: str = C.DEFAULT_KIND
    n: int = C.DEFAULT_N
    cost: float = C.DEFAULT_COST
    pick: str = C.DEFAULT_PICK
    q: float = C.DEFAULT_Q
    seed: int = C.DEFAULT_SEED


@dataclass(frozen=True, eq=False)
class Analysis:
    net: Network
    masks: list              # alle Gleichgewichte (= maximale unabhängige Mengen) als Bitmasken
    sizes: np.ndarray        # Größe je Gleichgewicht
    best: int                # kleinste Größe i
    worst: int               # größte Größe alpha
    chosen: np.ndarray       # das angezeigte Gleichgewicht (bool je Betrieb)
    chosen_ok: bool          # Prüfer: ist es ein Gleichgewicht?
    enumeration_ok: bool | None   # Aufzählung aller 2^n Mengen gleich der MIS-Liste? None, wenn n zu groß
    rounds: int | None       # Runden der asynchronen Antwort (nur bei pick == "async")


def pick_state(net: Network, masks: list, settings: Settings):
    """Das angezeigte Gleichgewicht: bestes, schlechtestes oder das, auf das die gewählte Dynamik zuläuft."""
    a, n = net.adj, net.n
    rounds = None
    if settings.pick in ("beste", "schlechteste"):
        s = A.mask_to_bool(A.pick_equilibrium(masks, settings.pick), n)
    elif settings.pick == "async":
        s, rounds = A.async_best_reply(a, np.random.default_rng(settings.seed + 1), np.zeros(n, dtype=bool))
    elif settings.pick == "hubs":
        s = A.greedy_by_degree(a, descending=True)
    else:
        raise ValueError(f"unbekannte Wahl {settings.pick!r}")
    return s, rounds


def analyse(settings: Settings) -> Analysis:
    net = make_network(settings.kind, settings.n, settings.seed)
    masks = A.maximal_independent_sets(net.adj)
    sizes = np.array([A.size(m) for m in masks])
    s, rounds = pick_state(net, masks, settings)
    enum_ok = None
    if net.n <= C.ENUM_MAX_N:
        enum_ok = sorted(A.equilibria_by_enumeration(net.adj)) == masks
    return Analysis(net, masks, sizes, int(sizes.min()), int(sizes.max()), s, A.check_equilibrium(net.adj, s), enum_ok, rounds)


@dataclass(frozen=True, eq=False)
class SubstituteAnalysis:
    net: Network
    delta: float
    x: np.ndarray                # Gleichgewicht der Koordinaten-Antwort (bei q < 1 das einzige)
    sweeps: int
    ok: bool                     # Prüfer: beste Antwort auf die übrigen
    equilibria: list | None      # alle isolierten Gleichgewichte (nur n <= SUBST_MAX_N), sonst None
    singular: int | None
    q: float


def analyse_substitute(settings: Settings) -> SubstituteAnalysis:
    net = make_network(settings.kind, settings.n, settings.seed)
    delta = A.delta_for_q(net.adj, settings.q)
    x, sweeps = A.substitute_coordinate_ascent(net.adj, delta)
    eq = singular = None
    if net.n <= C.SUBST_MAX_N:
        eq, singular = A.substitute_equilibria(net.adj, delta)
    return SubstituteAnalysis(net, delta, x, sweeps, A.is_substitute_equilibrium(net.adj, delta, x), eq, singular, settings.q)


# --- Verdikte als reine Funktionen -------------------------------------------------------------------------------------------------------

def _num(v: float, d: int = 2) -> str:
    return f"{v:.{d}f}".replace(".", ",")


def _pct(v: float) -> str:
    return _num(v, 1)


def verdict_selection(n_eq: int, best: int, worst: int, n: int, cost: float) -> tuple[str, str]:
    """Kernfrage: Wie sehr hängt das Ergebnis davon ab, welches Gleichgewicht eintritt?"""
    w_best, w_worst = A.welfare(n, cost, best), A.welfare(n, cost, worst)
    if worst == best:
        return "success", (f"Es gibt {n_eq} Gleichgewicht{'e' if n_eq != 1 else ''}, alle mit {best} Bereitstellern: Hier hängt nichts davon ab, welches eintritt (Wohlfahrt {_num(w_best)}).")
    ratio = worst / best
    drop = 100.0 * (w_best - w_worst) / w_best
    kind = "warning" if ratio >= 2.0 else "info"
    return kind, (f"Es gibt {n_eq} Gleichgewichte. Im besten stellen **{best}** Betriebe bereit (Wohlfahrt {_num(w_best)}), im schlechtesten **{worst}** (Wohlfahrt {_num(w_worst)}): "
                  f"das {_num(ratio)}-Fache an Bereitstellern; die Wohlfahrt liegt {_pct(drop)} % unter der des besten, bei gleichen Regeln und gleichem Netz.")


def verdict_pick(a: Analysis) -> tuple[str, str]:
    """Wo liegt das angezeigte Gleichgewicht zwischen dem besten und dem schlechtesten?"""
    k = int(a.chosen.sum())
    if a.worst == a.best:
        return "info", f"Alle Gleichgewichte haben {a.best} Bereitsteller; das angezeigte ist eines davon."
    pos = A.position(k, a.best, a.worst)
    label = "das beste" if k == a.best else "das schlechteste" if k == a.worst else "ein mittleres"
    return ("success" if k == a.best else "warning" if k == a.worst else "info"), (
        f"Das angezeigte Gleichgewicht hat **{k}** Bereitsteller und ist {label} (Lage {_num(pos)} zwischen bestem {a.best} und schlechtestem {a.worst}).")


def verdict_substitute(s: SubstituteAnalysis) -> tuple[str, str]:
    """Kontinuierliche Fassung: unter der Schwelle q < 1 gibt es genau ein Gleichgewicht, darüber nicht mehr zwingend."""
    providers = int((s.x > 1e-9).sum())
    if s.q < 1.0:
        return "success", (f"Bei q = {_num(s.q)} < 1 gibt es genau ein Gleichgewicht: {providers} von {s.net.n} Betrieben tragen bei, der Gesamtaufwand ist {_num(float(s.x.sum()))}.")
    count = "" if s.equilibria is None else f" Aufzählung (n ≤ {C.SUBST_MAX_N}): {len(s.equilibria)} Gleichgewicht{'e' if len(s.equilibria) != 1 else ''}."
    return "info", (f"Bei q = {_num(s.q)} ≥ 1 ist das Gleichgewicht nicht mehr in jedem Netz eindeutig; die Koordinaten-Antwort erreicht eines davon "
                    f"({providers} von {s.net.n} tragen bei, Gesamtaufwand {_num(float(s.x.sum()))}).{count}")


# --- Sweeps über feste Netze ------------------------------------------------------------------------------------------------------------

def _band(per_seed: list[float]) -> tuple[float, float, float]:
    return float(np.mean(per_seed)), float(min(per_seed)), float(max(per_seed))


def sweep_selection(kind: str, sizes=C.SWEEP_N, seeds=C.SWEEP_SEEDS, nets: int = C.SWEEP_NETS) -> list[dict]:
    """Je Netzgröße: Verhältnis alpha / i (größte gegen kleinste Gleichgewichtsmenge) über alle Netze: Median, 90-%-Quantil, Anteil mit alpha > i;
    dazu der Anteil der Netze, in denen eine zusätzliche zufällige Kante das beste oder das schlechteste Gleichgewicht verschlechtert."""
    rows = []
    for n in sizes:
        ratios: list[float] = []
        harm = tests = 0
        for seed in seeds:
            rng = np.random.default_rng(seed + n)
            for a in sweep_networks(kind, n, seed, nets):
                szs = [A.size(m) for m in A.maximal_independent_sets(a)]
                lo, hi = min(szs), max(szs)
                ratios.append(hi / lo)
                non = [(i, j) for i in range(n) for j in range(i + 1, n) if a[i, j] == 0]
                if non:
                    i, j = non[int(rng.integers(len(non)))]
                    b = a.copy()
                    b[i, j] = b[j, i] = 1.0
                    szb = [A.size(m) for m in A.maximal_independent_sets(b)]
                    tests += 1
                    harm += int(min(szb) > lo or max(szb) > hi)
        r = np.array(ratios)
        rows.append({"n": n, "median": float(np.median(r)), "p90": float(np.quantile(r, 0.9)), "gt1": float(100 * np.mean(r > 1)), "harm": float(100 * harm / max(tests, 1))})
    return rows


DYNAMIC_RULES = (("async_leer", "asynchrone Antwort, Start leer"), ("async_zufall", "asynchrone Antwort, Zufallsstart"),
                 ("hubs", "Hubs zuerst"), ("klein", "kleinster Grad zuerst"))


def sweep_dynamics(kind: str, n: int = C.DYN_N, seeds=C.SWEEP_SEEDS, nets: int = C.SWEEP_NETS) -> dict:
    """Welches Gleichgewicht erreicht welche Regel? Lage (|S| - i)/(alpha - i) im Mittel über die Netze mit alpha > i und Anteil der Netze, in denen die Regel das beste
    Gleichgewicht trifft; dazu der Anteil der Netze, in denen die simultane beste Antwort ab dem leeren Netz in einen Zyklus läuft."""
    pos = {k: [] for k, _ in DYNAMIC_RULES}
    hit = {k: 0 for k, _ in DYNAMIC_RULES}
    cyc = total = 0
    for seed in seeds:
        rng = np.random.default_rng(seed)
        for a in sweep_networks(kind, n, seed, nets):
            total += 1
            szs = [A.size(m) for m in A.maximal_independent_sets(a)]
            lo, hi = min(szs), max(szs)
            got = {"async_leer": int(A.async_best_reply(a, rng, np.zeros(n, dtype=bool))[0].sum()),
                   "async_zufall": int(A.async_best_reply(a, rng, rng.random(n) < 0.5)[0].sum()),
                   "hubs": int(A.greedy_by_degree(a, True).sum()), "klein": int(A.greedy_by_degree(a, False).sum())}
            cyc += A.simultaneous_best_reply(a, np.zeros(n, dtype=bool))[1] == "zyklus"
            for k, v in got.items():
                hit[k] += v == lo
                if hi > lo:
                    pos[k].append(A.position(v, lo, hi))
    rows = [{"rule": k, "label": label, "pos": float(np.mean(pos[k])) if pos[k] else 0.0, "hit": 100.0 * hit[k] / total} for k, label in DYNAMIC_RULES]
    return {"rows": rows, "cycle": 100.0 * cyc / total, "n": n}


def sweep_substitute(kind: str, qs=C.Q_SWEEP, seeds=C.SWEEP_SEEDS, nets: int = C.SUBST_NETS, n: int = C.SUBST_SWEEP_N) -> list[dict]:
    """Je q = delta * |lambda_min|: Anteil der Netze (in %) mit genau einem Gleichgewicht (Stützmengen-Aufzählung), Mittel über die Seeds mit Band."""
    rows = []
    for q in qs:
        per_seed = []
        for seed in seeds:
            uniq = used = 0
            for a in sweep_networks(kind, n, seed, nets):
                if abs(A.smallest_eigenvalue(a)) < 1e-9:
                    continue
                used += 1
                uniq += len(A.substitute_equilibria(a, A.delta_for_q(a, q))[0]) == 1
            per_seed.append(100.0 * uniq / max(used, 1))
        mean, low, high = _band(per_seed)
        rows.append({"q": q, "unique": mean, "low": low, "high": high})
    return rows


def verdict_sweep_selection(rows: list[dict]) -> tuple[str, str]:
    """Gleichgewichtsauswahl über die Netzgröße: Median-Verhältnis bei kleinster und größter Größe und der Anteil der Netze mit zusätzlicher schädlicher Kante."""
    lo, hi = rows[0], rows[-1]
    worst_harm = max(r["harm"] for r in rows)
    return "info", (f"Das schlechteste Gleichgewicht hat im Median das {_num(lo['median'])}-Fache der Bereitsteller des besten bei n = {lo['n']} und das {_num(hi['median'])}-Fache bei n = {hi['n']} "
                    f"(90-%-Quantil {_num(hi['p90'])}); in {_pct(hi['gt1'])} % der Netze mit n = {hi['n']} gibt es überhaupt ein Auswahlproblem. "
                    f"Dass eine zufällig hinzugefügte Kante das Ergebnis verschlechtert, kommt selten vor (höchstens {_pct(worst_harm)} % der Netze je Größe).")


def verdict_sweep_dynamics(res: dict) -> tuple[str, str]:
    """Dynamik: Lage und Trefferquote der Regeln und Anteil der Zyklen der simultanen Antwort."""
    r = {row["rule"]: row for row in res["rows"]}
    return "info", (f"Die asynchrone Antwort landet im Mittel bei Lage {_num(r['async_leer']['pos'])} (0 = bestes, 1 = schlechtestes Gleichgewicht) und trifft das beste in {_pct(r['async_leer']['hit'])} % der Netze. "
                    f"„Hubs zuerst“ erreicht Lage {_num(r['hubs']['pos'])} und trifft das beste in {_pct(r['hubs']['hit'])} %, „kleinster Grad zuerst“ Lage {_num(r['klein']['pos'])} und {_pct(r['klein']['hit'])} %. "
                    f"Antworten alle gleichzeitig, läuft die Dynamik in {_pct(res['cycle'])} % der Netze in einen Zyklus.")


def verdict_sweep_substitute(rows: list[dict]) -> tuple[str, str]:
    """Eindeutigkeit über q: Anteil eindeutiger Netze bei kleinstem und größtem q."""
    lo, hi = rows[0], rows[-1]
    below = [r for r in rows if r["q"] < 1.0]
    above = [r for r in rows if r["q"] >= 1.0]
    all_below = min(r["unique"] for r in below) if below else 100.0
    return "info", (f"Unter der Schwelle (q = {_num(lo['q'], 1)}" + (f" bis {_num(below[-1]['q'], 1)}" if len(below) > 1 else "") + f") sind {_pct(all_below)} % der Netze eindeutig, "
                    f"direkt darüber (q = {_num(above[0]['q'], 1)}) {_pct(above[0]['unique'])} %, bei q = {_num(hi['q'], 1)} nur noch {_pct(hi['unique'])} %.")
