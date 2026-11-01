"""Kern der Demo (nur numpy/Standardbibliothek): Best-Shot-Spiel auf einem Netz, maximale unabhängige Mengen, Dynamik, Substitute.

Best Shot: Betrieb i stellt ein Gemeinschaftsgut bereit (Kosten c < 1, Nutzen 1) oder fährt bei einem bereitstellenden Nachbarn mit.
Gleichgewicht: kein Bereitsteller hat einen bereitstellenden Nachbarn, jeder Nichtbereitsteller hat einen. Das sind genau die maximalen unabhängigen
Mengen (MIS) des Netzes. Wohlfahrt n - c * |S|, weil in jedem Gleichgewicht alle das Gut haben.

Kontinuierliche Fassung (Bramoullé, Kranton): x_i = max(0, 1 - delta * sum_j a_ij x_j) (Substitute), ein Potentialspiel.

Jede Regel ist eine eigene Funktion mit expliziten Ein- und Ausgaben (DEMO-PLAYBOOK §1b); die Komposition steht in `ogn_evaluation.py`."""

import numpy as np

import ogn_constants as C


# --- Mengen als Bitmasken und Prüfer -----------------------------------------------------------------------------------------------------

def size(mask: int) -> int:
    return bin(int(mask)).count("1")


def mask_to_bool(mask: int, n: int) -> np.ndarray:
    return np.array([(int(mask) >> i) & 1 for i in range(n)], dtype=bool)


def bool_to_mask(s: np.ndarray) -> int:
    return sum(1 << i for i, v in enumerate(s) if v)


def check_equilibrium(a: np.ndarray, s: np.ndarray) -> bool:
    """Unabhängiger Prüfer des Best-Shot-Gleichgewichts: Bereitsteller ohne bereitstellenden Nachbarn, Nichtbereitsteller mit mindestens einem."""
    s = np.asarray(s, dtype=bool)
    covered = (a @ s.astype(float)) > 0
    return bool(np.all(np.where(s, ~covered, covered)))


def is_independent(a: np.ndarray, s: np.ndarray) -> bool:
    s = np.asarray(s, dtype=bool)
    return not bool((a[np.ix_(s, s)] > 0).any())


def is_dominating(a: np.ndarray, s: np.ndarray) -> bool:
    """Hat jeder Betrieb außerhalb von S einen Nachbarn in S?"""
    s = np.asarray(s, dtype=bool)
    return bool(np.all(s | ((a @ s.astype(float)) > 0)))


def welfare(n: int, cost: float, k: int) -> float:
    """Wohlfahrt n - cost * k bei k Bereitstellern (alle n Betriebe haben das Gut)."""
    return n - cost * k


def position(k: int, best: int, worst: int) -> float:
    """Lage von |S| = k zwischen dem besten (0) und dem schlechtesten Gleichgewicht (1); 0, wenn beide gleich groß sind."""
    return 0.0 if worst == best else (k - best) / (worst - best)


# --- Gleichgewichte ----------------------------------------------------------------------------------------------------------------------

def maximal_independent_sets(a: np.ndarray) -> list[int]:
    """Alle maximalen unabhängigen Mengen als Bitmasken, aufsteigend sortiert: Bron-Kerbosch mit Pivot auf dem Komplementnetz (dort Cliquen)."""
    n = len(a)
    nb = [sum(1 << j for j in range(n) if j != i and a[i, j] == 0) for i in range(n)]
    out: list[int] = []

    def extend(r: int, p: int, x: int) -> None:
        if p == 0 and x == 0:
            out.append(r)
            return
        px = p | x
        pivot = max((u for u in range(n) if px >> u & 1), key=lambda u: bin(p & nb[u]).count("1"))
        cand = p & ~nb[pivot]
        while cand:
            v = (cand & -cand).bit_length() - 1
            extend(r | 1 << v, p & nb[v], x & nb[v])
            p &= ~(1 << v)
            x |= 1 << v
            cand &= ~(1 << v)

    if n:
        extend(0, (1 << n) - 1, 0)
    return sorted(out)


def equilibria_by_enumeration(a: np.ndarray) -> list[int]:
    """Alle Gleichgewichte des Best-Shot-Spiels durch Aufzählung aller 2^n Mengen (vektorisiert); nur bis ENUM_MAX_N Betriebe."""
    n = len(a)
    if n > C.ENUM_MAX_N:
        raise ValueError(f"Aufzählung nur bis n = {C.ENUM_MAX_N}")
    masks = np.arange(1 << n)
    s = ((masks[:, None] >> np.arange(n)) & 1).astype(bool)
    covered = (s.astype(float) @ a) > 0
    ok = np.where(s, ~covered, covered).all(axis=1)
    return [int(m) for m in masks[ok]]


def best_and_worst(masks: list[int]) -> tuple[int, int]:
    """Kleinste und größte Gleichgewichtsmenge (Größen)."""
    sizes = [size(m) for m in masks]
    return min(sizes), max(sizes)


def pick_equilibrium(masks: list[int], which: str) -> int:
    """Bitmaske des besten (kleinste Größe, bei Gleichstand die kleinste Maske) oder schlechtesten (größte Größe, bei Gleichstand die kleinste Maske) Gleichgewichts."""
    if which == "beste":
        return min(masks, key=lambda m: (size(m), m))
    if which == "schlechteste":
        return min(masks, key=lambda m: (-size(m), m))
    raise ValueError(f"unbekannte Wahl {which!r}")


# --- Dynamik -----------------------------------------------------------------------------------------------------------------------------

def best_reply(a: np.ndarray, s: np.ndarray, i: int) -> bool:
    """Beste Antwort von Betrieb i auf die Menge s der übrigen: bereitstellen genau dann, wenn kein Nachbar bereitstellt."""
    return not bool((a[i] * s).sum() > 0)


def async_best_reply(a: np.ndarray, rng: np.random.Generator, start: np.ndarray, max_rounds: int = 10000) -> tuple[np.ndarray, int]:
    """Betriebe antworten nacheinander in zufälliger Reihenfolge, bis keiner mehr wechselt. Gibt (Gleichgewicht, Zahl der Runden) zurück."""
    n = len(a)
    s = np.asarray(start, dtype=bool).copy()
    for rounds in range(1, max_rounds + 1):
        changed = False
        for i in rng.permutation(n):
            want = best_reply(a, s, int(i))
            if s[i] != want:
                s[i] = want
                changed = True
        if not changed:
            return s, rounds
    raise RuntimeError("asynchrone beste Antwort ohne Abbruch")


def simultaneous_best_reply(a: np.ndarray, start: np.ndarray, max_steps: int = 200):
    """Alle antworten gleichzeitig. Gibt (Zustandsfolge, Art, Länge) zurück: Art "gleichgewicht" (Länge 0) oder "zyklus" (Länge des Zyklus)."""
    s = np.asarray(start, dtype=bool).copy()
    path = [s.copy()]
    seen = {s.tobytes(): 0}
    for step in range(1, max_steps + 1):
        new = ~((a @ s.astype(float)) > 0)
        if (new == s).all():
            return path, "gleichgewicht", 0
        s = new
        path.append(s.copy())
        key = s.tobytes()
        if key in seen:
            return path, "zyklus", step - seen[key]
        seen[key] = step
    return path, "zyklus", -1


def greedy_by_degree(a: np.ndarray, descending: bool) -> np.ndarray:
    """Knoten nach Grad geordnet (Gleichstand: kleinerer Index), jeder, den noch kein Nachbar blockiert, stellt bereit. Ergebnis ist immer eine MIS."""
    deg = a.sum(axis=1)
    order = np.argsort(-deg if descending else deg, kind="stable")
    n = len(a)
    s = np.zeros(n, dtype=bool)
    blocked = np.zeros(n, dtype=bool)
    for i in order:
        if not blocked[i]:
            s[i] = True
            blocked |= a[i] > 0
            blocked[i] = True
    return s


# --- Kontinuierliche Fassung mit Substituten --------------------------------------------------------------------------------------------

def smallest_eigenvalue(a: np.ndarray) -> float:
    return float(np.linalg.eigvalsh((a + a.T) / 2).min()) if len(a) else 0.0


def delta_for_q(a: np.ndarray, q: float) -> float:
    """delta = q / |lambda_min|; ein Netz ohne Kanten hat lambda_min = 0, die Kopplung wirkt dann nicht (delta = q)."""
    lam = abs(smallest_eigenvalue(a))
    return float(q) if lam < 1e-12 else q / lam


def substitute_response(a: np.ndarray, delta: float, x: np.ndarray) -> np.ndarray:
    return np.maximum(0.0, 1.0 - delta * (a @ x))


def is_substitute_equilibrium(a: np.ndarray, delta: float, x: np.ndarray, tol: float = 1e-7) -> bool:
    """Unabhängiger Prüfer: jede Aktion ist die beste Antwort auf die übrigen (x_i = max(0, 1 - delta (A x)_i))."""
    return bool(np.abs(np.asarray(x) - substitute_response(a, delta, np.asarray(x))).max() < tol) if len(a) else True


def potential(a: np.ndarray, delta: float, x: np.ndarray) -> float:
    """Potential des Spiels: sum x - |x|^2/2 - delta x'Ax / 2; Gleichgewichte sind die Stellen mit der Bedingung erster Ordnung unter x >= 0."""
    return float(x.sum() - 0.5 * x @ x - 0.5 * delta * (x @ (a @ x)))


def substitute_coordinate_ascent(a: np.ndarray, delta: float, tol: float = 1e-13, max_sweeps: int = 100000) -> tuple[np.ndarray, int]:
    """Beste Antworten nacheinander in fester Reihenfolge (Gauss-Seidel), Start bei 0. Konvergiert für jedes Potentialspiel dieser Art gegen
    ein Gleichgewicht; für delta*|lambda_min| < 1 (streng konkav) gegen das einzige."""
    n = len(a)
    x = np.zeros(n)
    for sweep in range(1, max_sweeps + 1):
        change = 0.0
        for i in range(n):
            new = max(0.0, 1.0 - delta * float(a[i] @ x))
            change = max(change, abs(new - x[i]))
            x[i] = new
        if change < tol:
            return x, sweep
    return x, max_sweeps


def substitute_equilibria(a: np.ndarray, delta: float, tol: float = 1e-9) -> tuple[list[np.ndarray], int]:
    """Alle Gleichgewichte mit isolierter Lösung durch Aufzählung der Stützmengen (n <= SUBST_MAX_N): auf der Stützmenge S gilt (I + delta A_SS) x_S = 1,
    x_S > 0, und außerhalb delta (A x)_j >= 1. Singuläre Stützmengen (dort ein Kontinuum) werden gezählt, nicht gelöst. Gibt (Gleichgewichte, Zahl singulärer Stützmengen)."""
    n = len(a)
    if n > C.SUBST_MAX_N:
        raise ValueError(f"Aufzählung nur bis n = {C.SUBST_MAX_N}")
    out: list[np.ndarray] = []
    singular = 0
    for mask in range(1, 1 << n):
        sup = [i for i in range(n) if mask >> i & 1]
        m = np.eye(len(sup)) + delta * a[np.ix_(sup, sup)]
        if abs(np.linalg.det(m)) < 1e-12:
            singular += 1
            continue
        xs = np.linalg.solve(m, np.ones(len(sup)))
        if (xs <= tol).any():
            continue
        x = np.zeros(n)
        x[sup] = xs
        rest = [j for j in range(n) if not mask >> j & 1]
        if all(delta * float(a[j] @ x) >= 1.0 - tol for j in rest):
            out.append(x)
    return out, singular
